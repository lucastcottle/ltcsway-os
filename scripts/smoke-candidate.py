#!/usr/bin/env python3

import argparse
import json
import os
from pathlib import Path
import pwd
import re
import subprocess

CANDIDATE = "ghcr.io/lucastcottle/ltcsway-os-next"
DIGEST = r"sha256:[0-9a-f]{64}"
SIGNED_REF = re.compile(
    rf"ostree-image-signed:(?:docker://|registry:){re.escape(CANDIDATE)}"
    rf"(?::[\w][\w.-]*)?(?:@({DIGEST}))?",
    re.ASCII,
)

# Keep these lists in sync with recipes/recipe-next.yml and install-nuvio.service.
RPMS = {
    "sway", "sddm", "waybar", "foot", "zsh", "gammastep", "rpi-imager",
    "swayimg", "rofi", "grimshot", "distrobox", "stow", "steam-devices",
    "fzf", "zoxide", "bat",
}
APPS = {
    "com.discordapp.Discord",
    "com.github.johnfactotum.Foliate",
    "com.nuvio.media.desktop",
    "com.onepassword.OnePassword",
    "com.spotify.Client",
    "com.stremio.Stremio",
    "com.transmissionbt.Transmission",
    "io.github.radiolamp.mangojuice",
    "io.mpv.Mpv",
    "net.davidotek.pupgui2",
    "org.gimp.GIMP",
    "org.mozilla.firefox",
}
CODEC = "org.freedesktop.Platform.codecs-extra"


def require(condition, message):
    if not condition:
        raise SystemExit(f"FAIL: {message}")


def output(*command):
    return subprocess.run(command, check=True, stdout=subprocess.PIPE, text=True).stdout


def check_deployment(status, digest):
    deployments = status.get("deployments") if isinstance(status, dict) else None
    require(isinstance(deployments, list), "Cannot read the deployment list.")
    booted = [entry for entry in deployments if isinstance(entry, dict) and entry.get("booted") is True]
    require(len(booted) == 1, "Cannot identify one booted deployment.")
    deployment = booted[0]
    ref = deployment.get("container-image-reference")
    match = SIGNED_REF.fullmatch(ref) if isinstance(ref, str) else None
    require(match, f"The booted deployment does not use the signed candidate reference: {ref!r}.")
    actual = deployment.get("container-image-reference-digest")
    require(actual == digest, f"Expected booted image digest {digest}, got {actual!r}.")
    require(match[1] in (None, digest), "The digest in the booted reference does not match.")


def smoke(digest):
    virt = subprocess.run(["systemd-detect-virt", "--container"], stdout=subprocess.PIPE, text=True)
    require(virt.returncode == 1 and virt.stdout.strip() == "none",
            "Run this test on the booted host or VM, not in a container.")
    require(Path("/run/ostree-booted").exists(), "No booted OSTree system found.")
    uid = os.geteuid()
    require(uid != 0, "Run this test as the Sway desktop user, not as root.")
    check_deployment(json.loads(output("rpm-ostree", "status", "--json")), digest)

    rpms = set(output("rpm", "-qa", "--qf", "%{NAME}\\n").split())
    missing = RPMS - rpms
    require(not missing, "Missing RPMs: " + ", ".join(sorted(missing)))
    firefox = {name for name in rpms if name == "firefox" or name.startswith("firefox-")}
    require(not firefox, "Unexpected Firefox RPMs: " + ", ".join(sorted(firefox)))
    require(pwd.getpwuid(uid).pw_shell == "/usr/bin/zsh", "This account does not use Zsh as its login shell.")
    skel = Path("/etc/skel")
    repo = skel / "repos/dotfiles"
    require((repo / ".git").is_dir(), "The dotfiles clone is missing from /etc/skel.")
    for name in (".zshrc", ".config/sway/config.d/custom.conf", ".config/starship.toml"):
        link = skel / name
        require(
            link.is_symlink() and not link.readlink().is_absolute()
            and link.is_file() and link.resolve().is_relative_to(repo),
            f"Expected a relative link to the dotfiles checkout: {link}.",
        )
    require(os.access("/usr/bin/starship", os.X_OK), "The Starship executable is missing.")
    font = output("fc-match", "-f", "%{family}", "CommitMono Nerd Font")
    require("CommitMono Nerd Font" in font, f"CommitMono Nerd Font is missing. Fontconfig selected {font}.")
    require(output("systemctl", "is-active", "sddm.service").strip() == "active", "SDDM is not active.")
    output("swaymsg", "-t", "get_version")

    apps = set(output("flatpak", "list", "--user", "--app", "--columns=application").split())
    missing = APPS - apps
    require(not missing, "Missing user Flatpak applications: " + ", ".join(sorted(missing)))
    runtimes = output("flatpak", "list", "--user", "--runtime", "--all", "--columns=application")
    require(CODEC in runtimes.split(), f"Missing user Flatpak extension: {CODEC}.")


def main():
    parser = argparse.ArgumentParser(description="Check the booted candidate and this Sway user's setup.")
    parser.add_argument("digest", help="verified Linux AMD64 manifest digest, not the image index (sha256:…)")
    args = parser.parse_args()
    if not re.fullmatch(DIGEST, args.digest):
        parser.error("Use the Phase 2 image digest: sha256: followed by 64 lowercase hexadecimal digits.")
    try:
        smoke(args.digest)
    except (OSError, subprocess.CalledProcessError, ValueError, KeyError) as error:
        raise SystemExit(f"FAIL: {error}") from None
    print(f"PASS: Smoke checks passed for {CANDIDATE}@{args.digest}. Complete the manual checks in plan.md.")


if __name__ == "__main__":
    main()

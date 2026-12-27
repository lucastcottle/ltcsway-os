# ltcSway-os

ltcSway-os is my personal Atomic Linux desktop image for development and gaming.
It uses Sway and keeps most applications in Flatpak or Distrobox.

## Images

| Image | Base | Recipe |
| --- | --- | --- |
| `ghcr.io/lucastcottle/ltcsway-os-next:45` | Fedora Remix Sway 45 | [`recipes/recipe-next.yml`](recipes/recipe-next.yml) |
| `ghcr.io/lucastcottle/ltcsway-os:latest` | Wayblue Sway | [`recipes/recipe.yml`](recipes/recipe.yml) |

The Fedora Remix image is the current candidate. The production image still uses [Wayblue](https://github.com/wayblueorg/wayblue).
This README describes the Fedora Remix image. See [`readme.md.old`](readme.md.old) for the earlier README.

## What the Fedora Remix image contains

- **Desktop:** Sway, SDDM, Waybar, Rofi, Foot, Grimshot, and Gammastep.
- **Appearance:** Adwaita Dark, the Papirus icon theme, and CommitMono Nerd Font.
- **Shell:** Zsh, Starship, fzf, zoxide, bat, Git, and GNU Stow.
- **Host tools:** Distrobox, Raspberry Pi Imager, and swayimg. The image keeps Fedora's kernel and Mesa packages.
- **Game input:** The image includes `steam-devices` udev rules. Steam and MangoHud run in the gaming Distrobox, not in the host image.
- **Flathub applications:** Firefox, Discord, Spotify, Stremio, Transmission, mpv, Foliate, 1Password, Mango Juice, ProtonUp-Qt, and GIMP.
- **Video codecs:** The Flatpak setup installs the `25.08-extra` and `26.08-extra` branches of `org.freedesktop.Platform.codecs-extra`.
- **Nuvio:** A separate user service installs a pinned, checksum-verified Flatpak bundle on x86-64.

## Where to make changes

| Change | File or directory |
| --- | --- |
| Base image, host packages, fonts, and Flathub applications | [`recipes/recipe-next.yml`](recipes/recipe-next.yml) |
| Dark mode and icon theme defaults | [`files/gschema-overrides/90-ltcsway-desktop.gschema.override`](files/gschema-overrides/90-ltcsway-desktop.gschema.override) |
| Dotfile checkout and account template | [`files/scripts/clone-dotfiles.sh`](files/scripts/clone-dotfiles.sh), [`files/scripts/setup-candidate-home.sh`](files/scripts/setup-candidate-home.sh) |
| Starship version and checksum | [`files/scripts/install-starship.sh`](files/scripts/install-starship.sh) |
| Zsh for existing accounts and daily Flatpak updates | [`files/candidate/usr/lib/systemd/`](files/candidate/usr/lib/systemd/) |
| Automatic OS update policy | [`files/system/etc/rpm-ostreed.conf`](files/system/etc/rpm-ostreed.conf) |
| Nuvio version and checksum | [`files/nuvio/install-nuvio.service`](files/nuvio/install-nuvio.service) |
| Image builds and signing | [`.github/workflows/build.yml`](.github/workflows/build.yml), [`cosign.pub`](cosign.pub) |

## Accounts and dotfiles

The build clones my [dotfiles](https://github.com/lucastcottle/dotfiles) into `/etc/skel/repos/dotfiles`.
GNU Stow creates relative links in `/etc/skel`. Each new account gets its own copy in `~/repos/dotfiles`.
The template links the Sway, Waybar, Rofi, Foot, Zsh, Starship, PipeWire, and WirePlumber settings.

The first interactive Zsh session needs network access to download Zinit and its plugins.
The image does not include personal wallpapers or install dotfiles for development tools.
A rebase preserves existing home directories. It does not copy the account template to existing accounts.

To apply the desktop dotfiles to an existing account:

1. Preview the links:

   ```sh
   cd ~/repos/dotfiles
   stow -nv --no-folding -t "$HOME" sway waybar rofi foot
   ```

2. Resolve any conflicts before you remove `-n` and repeat the command.
3. Sign out and sign in again to load the settings.

## Development and gaming

I use a Fedora Toolbox image in the `dev` Distrobox for development tools.
I use the [Universal Blue Steambox image](https://github.com/orgs/ublue-os/packages/container/package/steambox) in the `steambox` Distrobox for gaming.

1. To create the containers, run:

   ```sh
   distrobox create -n dev --image registry.fedoraproject.org/fedora-toolbox:latest
   distrobox create -n steambox --image ghcr.io/ublue-os/steambox:latest
   ```

2. To open a container, run `distrobox enter dev` or `distrobox enter steambox`.

Distrobox shares your home directory with the host. Install development tools inside the container.
Select Proton versions and set game launch options in Steam.

## Builds and updates

[BlueBuild](https://blue-build.org/) builds the recipes. GitHub Actions schedules a build each day at 06:00 UTC.
The workflow publishes and signs images with Cosign. It uses separate tags for pull request builds.

A local build needs BlueBuild and Podman. Run these commands from the repository root:

```sh
bluebuild validate recipes/recipe-next.yml
bluebuild build recipes/recipe-next.yml
```

On the Fedora Remix image, `rpm-ostreed-automatic.timer` stages signed OS updates. Reboot to apply a staged update.
The image masks the bootc update timer. A separate user timer updates Flatpaks daily.
Nuvio uses a standalone bundle and does not receive updates from Flathub.

See [`plan.md`](plan.md) for signature checks, the smoke test, and recovery steps.

## License

This repository uses the [Apache License 2.0](LICENSE). Upstream projects retain their own licenses.

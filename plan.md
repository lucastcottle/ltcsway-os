# Migrate ltcsway-os from Wayblue to Fedora Remix Sway 45

**Status:** The unsigned Fedora 45 candidate builds locally. A signed release and boot tests are pending. Keep the Wayblue deployment available.

## Decision

Build directly from the Fedora Atomic Desktops SIG's [Fedora Remix Sway image](https://forge.fedoraproject.org/atomic-desktops/remix-preview).
Keep BlueBuild, GitHub Actions, Cosign, Flatpak and Distrobox.
Select Fedora 45 explicitly so daily builds get updates without an automatic major release change.

```yaml
# recipes/recipe-next.yml
name: ltcsway-os-next
base-image: quay.io/fedora-remix-atomic-desktops-preview/sway
image-version: 45
```

Fedora already supplies Sway, SDDM, Waybar, Foot, screen locking, desktop portals and Mesa.
The Remix image uses Fedora packages without Fedora branding.
The SIG maintains these preview images outside Fedora production infrastructure and uses separate signing keys.
Preview tags expire after four weeks without a refresh. Check the upstream build date before each release.

Do not fork Wayblue or build a desktop from bare bootc.
Start with the Fedora kernel, AMD firmware and Mesa.
Add third-party drivers, kernel modules or codec replacements only for a specific, reproducible problem.

## 1. Record the current system

- [x] Record the image reference, digests, deployment state, signature policy and rpm-ostree package changes.
- [x] Save the installed RPM list and the enabled system and user timer lists for comparison.
- [x] The Xbox controller connects through USB.
- [x] Record the current display modes and adaptive sync status.
- [x] Investigate the development unlock. The `/usr` overlay was intentional for an rpm-ostree regression check. The regression does not affect this host.
- [ ] Connect the Xbox controller and confirm which driver handles it.
- [ ] Test Steam Input inside the gaming Distrobox.
- [ ] Record performance in one familiar game. Note the game settings and adaptive sync state for the candidate test.
- [ ] Back up personal data and local changes in `/etc`. A deployment rollback does not restore home directories or shared application data.

### Host baseline (2026-12-25 UTC)

Read-only checks ran on the host through `distrobox-host-exec`. The private inventory contains 1,643 RPM entries, 10 enabled system timers and 5 enabled user timers.

**Deployments.** Fedora 44 x86-64. The running kernel is `7.3.8-200.fc44.x86_64`. All three deployments report version `44.20261210.0` and reference `ostree-image-signed:docker://ghcr.io/lucastcottle/ltcsway-os:latest`.

| Deployment | Image digest |
| --- | --- |
| Booted | `sha256:29c17c49794aa2d45e4bfb1855740a0ce50be378873f74c6ce915c3df5e377c1` |
| Staged | `sha256:04a758d0f1dc6d878e55e67c5348bec52e1724945b726f621dd90e2b0287f286` |
| Rollback | `sha256:d9f747219302162cb94ffca4fa10b3defaba53b0ef987ceb1735e5ea30cbc1a7` |

No deployment has a pin. rpm-ostree reports no package layers, replacements or removals. The booted deployment has a development unlock and an overlay on `/usr`. The RPM inventory describes the live host and may differ from the published image.

**Signature policy.** The host requires a Sigstore signature for the production repository. The policy uses `matchRepository` and a key that matches `cosign.pub`. The candidate has no matching repository rule and falls back to the `docker` transport's `insecureAcceptAnything` rule. Require signature verification for the candidate repository before the switch. This check did not verify image signatures.

**Updates and Flatpak scopes.** rpm-ostree `2026.3-2.fc44` reports `stage`. `rpm-ostreed-automatic.timer` is enabled and active. The bootc `1.17.1-1.fc44` update timer is disabled and inactive. Both Flatpak update timers are active. Flatpak `1.18.6-1.fc44` lists 11 Flathub apps and Nuvio `0.1.39-alpha` in user scope only. The user scope has `codecs-extra` branches `25.08-extra` and `26.08-extra`. The system scope has no apps or runtimes. Both Podman update timers are active. Decide whether the candidate needs both Podman timers separately from OS and Flatpak updates.

**Desktop.** Sway `1.11-3.fc44`, wlroots `0.19.3-1.fc44`, SDDM `0.21.0-13.fc44` and Waybar `0.15.0-2.fc44`. The primary display runs at 2560×1440, 300.001 Hz, with adaptive sync off. The secondary display runs at 2560×1440, 164.958 Hz, with a 90° rotation and adaptive sync on. Do not assume that the primary display already uses adaptive sync. The GNOME Keyring process is active. A CommitMono font file exists, but font selection in Rofi and Waybar remains untested.

**Drivers and host tools.** Both AMD GPUs use `amdgpu`. AMD GPU and CPU firmware RPMs are `20261124-1.fc44`. The kernel exposes CPU microcode revision `0xa60120a`. Mesa `26.2.8-1.fc44` supplies the Radeon Vulkan ICD and the `radeonsi` VA-API driver. Vulkan performance and hardware video decoding remain untested. The kernel provides `xpad`, and `steam-devices` supplies input rules. No USB joystick or Xbox driver binding was visible, so these checks did not identify the controller driver. The host has `git` from `git-core` and `chsh` from `util-linux`. The host has no `stow`, `firefox` or `firefox-langpacks` RPM.

## 2. Build a separate candidate

- [x] Create `recipes/recipe-next.yml` from `recipes/recipe.yml` with the name and base above.
- [x] Add `recipe-next.yml` to the recipe matrix in `.github/workflows/build.yml`.
- [x] Keep the existing recipe and its scheduled builds unchanged.
- [x] Build the candidate locally with BlueBuild and rootless Podman.
- [x] Check the RPMs, timer configuration, signature policy and public key in the local image.
- [ ] Build and sign `ghcr.io/lucastcottle/ltcsway-os-next` with the existing signing key.
- [ ] Verify the candidate signature with `cosign.pub` and record the digest.
- [ ] Confirm that the build did not publish the candidate to `ghcr.io/lucastcottle/ltcsway-os`.

### Local build results (2026-12-25 UTC)

BlueBuild 0.9.42 generated the Containerfile for `localhost/ltcsway-os-next:phase2-check` from Fedora Remix Sway `45.20261222.0`.
Podman built the image. `bootc container lint --fatal-warnings` passed 14 checks and skipped one.
The local image ID is not a signed release digest.

The image includes the requested RPMs, AMD firmware, Mesa Vulkan and the Radeon VA-API driver.
It uses oo7 instead of GNOME Keyring and has no Firefox RPMs.
The candidate policy requires a Sigstore signature for its repository. Its public key matches `cosign.pub`.
These checks do not verify a published signature, a running desktop or an update.

Two fresh accounts received all 14 relative links across the eight Stow packages.
Changing one account's `.zshrc` left the second account and `/etc/skel` unchanged.
Fontconfig matched CommitMono for Foot, Rofi and Waybar.
The shell helper changed a Bash account to Zsh and left a non-login account unchanged.
Check the service at boot and test keyring access with existing credentials before migration.

### Candidate release checks

1. Before the release, check the date of the upstream Fedora 45 preview build.
2. After review, let the existing BlueBuild workflow build and sign both recipes with the existing key.
3. Check the job logs for the publish destination of each recipe. The candidate job must publish only to `ghcr.io/lucastcottle/ltcsway-os-next`.
4. Get the candidate manifest digest from the published build.
5. In the command below, replace the placeholder with that digest.
6. From the repository root, run the command to verify the signature:

   ```sh
   digest='sha256:<64 lowercase hexadecimal digits>'
   cosign verify --key cosign.pub "ghcr.io/lucastcottle/ltcsway-os-next@$digest"
   ```

7. Record the verified digest and the GitHub Actions run.

If the published digest identifies an index, get the Linux AMD64 manifest digest from that verified index:

```sh
skopeo inspect --raw "docker://ghcr.io/lucastcottle/ltcsway-os-next@$digest" |
  jq -er '.manifests[] | select(.platform.os == "linux" and .platform.architecture == "amd64") | .digest'
```

Use the platform manifest digest for the smoke test. Do not use a moving tag.
Stop if verification fails. Do not disable any verification checks.

### Host checks before the switch

- [ ] Before switching, confirm that the booted deployment is locked and has no active `/usr` overlay.
- [ ] Add and verify the candidate signature policy on the current host. Do not switch while the candidate falls back to `insecureAcceptAnything`.

The candidate signing module cannot set policy on the host that must verify the first candidate image.
First compare `cosign.pub` with the trusted production key at `/etc/pki/containers/ltcsway-os.pub`.
If they differ, stop and investigate.
Install the verified public key as `/etc/pki/containers/ltcsway-os-next.pub` on the current host.
Use the candidate filename because the candidate image does not ship the production key path.

Add this entry under `transports.docker` in `/etc/containers/policy.json`.
Keep the production rule and all other policy entries unchanged.

```json
"ghcr.io/lucastcottle/ltcsway-os-next": [
  {
    "type": "sigstoreSigned",
    "keyPath": "/etc/pki/containers/ltcsway-os-next.pub",
    "signedIdentity": { "type": "matchRepository" }
  }
]
```

Use the same attachment configuration filename as the candidate to avoid duplicate entries after the switch.
Add this configuration to `/etc/containers/registries.d/lucastcottle-ltcsway-os-next.yaml`.
Keep the production attachment entry unchanged.

```yaml
docker:
  ghcr.io/lucastcottle/ltcsway-os-next:
    use-sigstore-attachments: true
```

After the first candidate boot, check the policy, public key and attachment entry again before testing updates.
The Cosign check does not replace these host checks.

### Host packages and configuration

Compare the [Fedora 45 Sway manifest](https://forge.fedoraproject.org/atomic-desktops/config/src/branch/f45/packages/sway-atomic.yaml) with the actual candidate RPM list.
Keep the recipe small. Do not copy Wayblue's full package list.

| Area | Candidate requirements |
| --- | --- |
| Personal packages | Keep `zsh`, `gammastep`, `rpi-imager` and `swayimg`. |
| Desktop | Include `rofi` and `grimshot`. Check the Sway launcher binding and the screenshot shortcuts. |
| Fonts | Install CommitMono Nerd Font for all users. Check the font in Foot, Rofi and Waybar. |
| Development | Include `distrobox` and `stow`. Include Git for the dotfiles clone and `shadow-utils` for the Zsh scripts. |
| AMD CPU and GPU | Check CPU microcode, AMD GPU firmware, Mesa Vulkan and hardware video decoding. |
| USB Xbox controller | Use the Fedora kernel driver and `steam-devices` udev rules. |
| Applications | Check that the candidate has no Firefox RPMs. Keep Firefox as a Flatpak. |

- [x] Match the host's 11 user Flathub applications in `recipes/recipe-next.yml`. Keep the existing codec extension.
- [x] Add a separate user service for the [Nuvio bundle](https://github.com/NuvioMedia/NuvioDesktop/releases/tag/0.1.39-alpha). Flathub does not list this application.
- [x] Disable Flatpak setup notifications so installation can start before the notification service.
- [ ] Verify all 12 applications with `flatpak list --user --app` on a fresh installation.
- [ ] Check that `install-nuvio.service` skips an existing installation. Flathub does not update this standalone bundle.

- [x] Run the DNF module before the scripts that need its packages.
- [ ] Check the Zsh service on both a new account and an existing account.
- [x] Use Stow to create relative links in `/etc/skel` at build time. Leave existing home directories unchanged.
- [ ] In a new VM account, check the desktop, Zsh prompt and audio settings without a manual Stow command.
- [ ] Check whether the session needs Wayblue's keyring integration. Do not run two keyring services or two color temperature tools.

The candidate installs `git-core` for the dotfiles clone and `shadow-utils` for `useradd` and `usermod`. It does not use `chsh`.
It sets Zsh in the account defaults at build time. The candidate service uses the same unit name and completion marker as production.
If the marker does not exist, the service changes the shell only for local, regular accounts that use Bash.
The service creates the marker only after all changes succeed. It does not change existing home directories.
On upgrade, use `systemctl cat set-zsh-default.service` to check that a local override does not replace the candidate unit.

### Updates

- [x] Include `rpm-ostree`, keep `AutomaticUpdatePolicy=stage`, and enable `rpm-ostreed-automatic.timer` in the candidate recipe.
- [x] Mask `bootc-fetch-apply-updates.timer` in the candidate recipe.
- [ ] Check that `rpm-ostreed-automatic.timer` schedules and stages an update. Check that the bootc update timer is inactive.
- [ ] If rpm-ostree staging does not work, decide how to use bootc before the hardware test.
- [x] Add daily user Flatpak updates and mask the Wayblue system Flatpak update timer in the candidate recipe.
- [ ] Check that one Flatpak update timer runs in user scope and that no Flatpak update timer runs in system scope.
- [x] Do not add Podman update timers. Leave the base image and local Podman settings unchanged.

The candidate uses the `flatpak-user-update.timer` name from Wayblue to avoid a second timer on upgrade.
The timer runs in the user's systemd session. It does not enable lingering.
BlueBuild's Flatpak setup and the Nuvio service still handle installation. The update service does not replace the standalone Nuvio bundle.

## 3. Test the candidate

First test a fresh installation in an x86-64 VM. Then test the upgrade path from the current image.
Use a new account in the VM. Do not add local RPM layers to the VM.

### Smoke test

1. Use the verified Linux AMD64 manifest digest. If Cosign verified an image index, select the Linux AMD64 manifest from that exact index.
2. After boot, log in to Sway through SDDM.
3. Wait for first-login Flatpak setup to finish.
4. In a Sway terminal, run this command from the repository root. Replace the placeholder with the verified digest.

   ```sh
   python3 scripts/smoke-candidate.py 'sha256:<64 hexadecimal digits>'
   ```

Run the test as the desktop user in the booted VM or on the candidate host. Do not use Distrobox.
The test needs Python 3 and read access to `rpm-ostree status --json`.
The test requires a booted deployment with the signed candidate reference and the expected digest. A staged deployment does not count.
The test then checks RPMs, SDDM, Sway, Zsh, the dotfiles template and user Flatpaks.
The test does not verify signatures or test application behavior. If a check fails or cannot run, do not record a pass.
If Flatpak setup fails, check `journalctl --user -b -u user-flatpak-setup.service -u install-nuvio.service`.

### Manual checks in the VM and on upgrade

- [ ] Check boot, SDDM login and Sway startup. Start a terminal and confirm that it uses Zsh.
- [ ] In a fresh VM account, confirm that `~/.zshrc` and `~/.config/sway/config.d/custom.conf` resolve under `~/repos/dotfiles`, not `/etc/skel`.
- [ ] In the VM, open the required Flatpak applications, including Nuvio.
- [ ] Confirm that `install-nuvio.service` skips an existing installation.
- [ ] Before switching, check that the current image's container signature policy trusts the candidate repository with `cosign.pub`.
- [ ] Pin the known-good Wayblue deployment before the first hardware test.
- [ ] Confirm that the boot menu can start the pinned deployment.
- [ ] Switch to the signed candidate without disabling signature verification.
- [ ] After boot, repeat the smoke test with the verified digest. Confirm that the existing account has its dotfiles and local settings.

### Daily-driver checks on the AMD machine

- [ ] Open Rofi with `Mod4+d`. Launch a terminal and a Flatpak application.
- [ ] Check Waybar icons, Gammastep controls and both `grimshot` shortcuts.
- [ ] Check both 2560×1440 displays: 300 Hz primary and 165 Hz rotated secondary.
- [ ] Check adaptive sync on the primary display during gameplay and after suspend.
- [ ] Compare Vulkan performance with the same game and settings as before.
- [ ] Connect the Xbox controller through USB. Check input on the host, in Steam Input and in a game inside Distrobox.
- [ ] Disconnect and reconnect the controller. If it fails, isolate the driver, device permissions and container access before changing packages.
- [ ] Test audio, microphone, Bluetooth, networking, screen locking and keyring access.
- [ ] Test Firefox and mpv video playback, hardware decoding and Discord screen sharing.
- [ ] Open the existing development Distrobox and run a normal development task.
- [ ] Check the next OS and Flatpak update times with `systemctl list-timers --all` and `systemctl --user list-timers --all`.
- [ ] Confirm that only one OS update mechanism is active. Wait for it to stage a newer signed candidate.
- [ ] Verify the new image signature. After reboot, repeat the smoke test with the new verified digest.
- [ ] Confirm that the Flatpak update runs for each scope in use. Test rollback to the pinned deployment in the boot menu.

**Stop condition:** If boot, signing, updates or a required daily task fails, return to the pinned deployment.
Keep the production recipe on Wayblue until the candidate passes.

## 4. Promote the candidate

- [ ] Use the candidate for at least one week after the initial checks pass.
- [ ] Move the tested configuration to `recipes/recipe.yml`. Keep the production image name `ltcsway-os`.
- [ ] Verify the first production build, signature and update path before switching back to the production repository.
- [ ] Update `README.md` with the base, update mechanism, dotfile behavior and recovery steps.
- [ ] Remove the temporary recipe and matrix entry after a successful production update.
- [ ] Keep the pinned deployment until the production image has completed a successful update and reboot.

For future Fedora releases, test the next major version under a separate image name before changing the production recipe.

## References

- [Fedora Remix Sway image tags](https://quay.io/repository/fedora-remix-atomic-desktops-preview/sway?tab=tags)
- [Wayblue Sway recipe](https://github.com/wayblueorg/wayblue/blob/live/recipes/recipe-sway.yml)
- [Wayblue shared modules](https://github.com/wayblueorg/wayblue/blob/live/recipes/common/common-modules.yml)
- [Wayblue update timers](https://github.com/wayblueorg/wayblue/blob/live/files/scripts/ensureautoupdates.sh)
- [Fedora Rofi package](https://packages.fedoraproject.org/pkgs/rofi/rofi/)
- [Fedora Steam device rules](https://packages.fedoraproject.org/pkgs/steam-devices/steam-devices/)

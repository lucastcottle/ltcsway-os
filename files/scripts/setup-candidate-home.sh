#!/usr/bin/env bash
set -euo pipefail

# Keep the other account defaults from the base image.
/usr/sbin/useradd -D --shell /usr/bin/zsh

# Replace only Fedora's Zsh template. Stow leaves other conflicts intact.
rm -f /etc/skel/.zshrc
stow --no-folding --dir=/etc/skel/repos/dotfiles --target=/etc/skel \
    sway waybar rofi foot zsh starship pipewire wireplumber

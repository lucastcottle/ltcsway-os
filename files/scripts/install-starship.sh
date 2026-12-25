#!/usr/bin/env bash
set -euo pipefail

# Fedora 45 does not package Starship. Pin the official x86-64 release.
version=1.28.1
sha256=e37c84a07c3ed34da273934c2474380ddac1f1c67a6593051e8a938b04e3e168
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
cd "$tmp"

curl -fsSL --retry 3 -o starship.tar.gz \
    "https://github.com/starship/starship/releases/download/v$version/starship-x86_64-unknown-linux-musl.tar.gz"
echo "$sha256  starship.tar.gz" | sha256sum --check
tar -xzf starship.tar.gz starship
install -m 0755 starship /usr/bin/starship

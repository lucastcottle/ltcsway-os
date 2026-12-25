#!/usr/bin/env bash
set -euo pipefail

# Keep the other account defaults from the base image.
/usr/sbin/useradd -D --shell /usr/bin/zsh

#!/usr/bin/env bash
# One-pass, repeat-safe installation of Foundry's redistributable headless toolchain.
# Commercial DCC applications are intentionally not downloaded or licensed here.
set -Eeuo pipefail

if [[ "$(id -u)" -ne 0 ]]; then
  echo "Run this installer as root (the Docker build already does)." >&2
  exit 1
fi
if ! command -v apt-get >/dev/null 2>&1; then
  echo "Unsupported host: this installer currently targets Debian/Ubuntu apt systems." >&2
  exit 2
fi

export DEBIAN_FRONTEND=noninteractive
apt-get update
apt-get install -y --no-install-recommends \
  blender \
  ffmpeg \
  openscad \
  freecad \
  meshlab \
  assimp-utils \
  imagemagick \
  povray \
  openimageio-tools

# Keep the image lean after the complete one-pass install.
rm -rf /var/lib/apt/lists/*

echo
echo "Foundry open-source headless toolchain installation complete."
echo "Detected commands:"
for command_name in blender ffmpeg openscad FreeCADCmd freecadcmd meshlabserver assimp convert oiiotool povray; do
  if command -v "$command_name" >/dev/null 2>&1; then
    printf '  [installed] %s -> %s\n' "$command_name" "$(command -v "$command_name")"
  else
    printf '  [not exposed by this package build] %s\n' "$command_name"
  fi
done
echo
echo "Free-software-only policy: paid and proprietary engines are excluded from Foundry."
echo "See trellis-backend/license_manifest.json for license and redistribution obligations."

#!/bin/sh
set -eu
ROOT=$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd)
cd "$ROOT"
mkdir -p releases build-artifacts
rm -f distro/live-build/nova-linux-*.iso

# Build a generic x86-64 llama.cpp server (no AVX2 requirement).
docker build -t nova-llama-builder:0.6.0 -f distro/llama-builder/Dockerfile distro/llama-builder
docker run --rm -v "$ROOT/build-artifacts:/host" nova-llama-builder:0.6.0 \
  bash -lc 'cp /out/llama-server /host/llama-server'
rm -f config/includes.chroot/usr/bin/llama-server
install -m 0755 build-artifacts/llama-server config/includes.chroot/usr/bin/llama-server

# Remove interpreter cache files created by development-time syntax checks.
find config/includes.chroot -type d -name __pycache__ -prune -exec rm -rf {} +

# Mirror all custom root filesystem files into live-build configuration.
rm -rf distro/live-build/config/includes.chroot
mkdir -p distro/live-build/config/includes.chroot
cp -a config/includes.chroot/. distro/live-build/config/includes.chroot/

# Build the operating-system image inside an isolated Debian container.
docker build -t nova-linux-builder:0.6.0 -f distro/builder/Dockerfile distro/builder
docker run --rm \
  --cap-add SYS_ADMIN \
  --cap-add SYS_CHROOT \
  --cap-add MKNOD \
  --security-opt seccomp=unconfined \
  --security-opt apparmor=unconfined \
  -v "$ROOT:/work" \
  -w /work/distro/live-build \
  nova-linux-builder:0.6.0 \
  bash -lc 'lb clean --purge && ./auto/config && lb build'

ISO_SOURCE=$(find distro/live-build -maxdepth 1 -type f -name 'nova-linux-0.6.0-*.iso' -print -quit)
[ -n "$ISO_SOURCE" ] && [ -f "$ISO_SOURCE" ] || {
  echo "ERROR: live-build did not produce the Nova 0.6.0 ISO" >&2
  exit 1
}

# Free the large temporary live-build tree before copying the release ISO.
docker run --rm -v "$ROOT/distro/live-build:/build" debian:trixie-slim \
  sh -lc 'rm -rf /build/chroot /build/binary /build/cache /build/.build'

cp -f "$ISO_SOURCE" "$ROOT/releases/"
for iso in "$ROOT"/releases/nova-linux-0.6.0-*.iso; do
  [ -f "$iso" ] || continue
  sha256sum "$iso" > "$iso.sha256"
  sha256sum -c "$iso.sha256"
  ls -lh "$iso" "$iso.sha256"
done
rm -f "$ISO_SOURCE"

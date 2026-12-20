#!/bin/sh
set -eu
ROOT=$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd)
cd "$ROOT"
VERSION=0.7.0
IMAGE_PREFIX="mahva-os-$VERSION"
MODEL="config/includes.chroot/usr/share/nova/models/Qwen3.5-0.8B-Q4_0.gguf"
LLAMA_BIN="build-artifacts/llama-server"

mkdir -p releases build-artifacts
[ -s "$MODEL" ] || {
  echo "ERROR: model weights are missing: $MODEL" >&2
  echo "Download Qwen3.5-0.8B-Q4_0.gguf from ggml-org/Qwen3.5-0.8B-GGUF before building." >&2
  exit 1
}
# Never package a development machine's API key in a public image.
rm -f config/includes.chroot/etc/nova/llm-api-key

if [ ! -x "$LLAMA_BIN" ]; then
  docker build -t "mahva-llama-builder:$VERSION" -f distro/llama-builder/Dockerfile distro/llama-builder
  docker run --rm -v "$ROOT/build-artifacts:/host" "mahva-llama-builder:$VERSION"     bash -lc 'cp /out/llama-server /host/llama-server'
fi
mkdir -p config/includes.chroot/usr/bin
install -m 0755 "$LLAMA_BIN" config/includes.chroot/usr/bin/llama-server
find config/includes.chroot -type d -name __pycache__ -prune -exec rm -rf {} +

# Mirror the tracked source payload into live-build.
rm -rf distro/live-build/config/includes.chroot
mkdir -p distro/live-build/config/includes.chroot
cp -a config/includes.chroot/. distro/live-build/config/includes.chroot/

docker build -t "mahva-os-builder:$VERSION" -f distro/builder/Dockerfile distro/builder
docker run --rm   --cap-add SYS_ADMIN --cap-add SYS_CHROOT --cap-add MKNOD   --security-opt seccomp=unconfined --security-opt apparmor=unconfined   -v "$ROOT:/work" -w /work/distro/live-build   "mahva-os-builder:$VERSION"   bash -lc 'lb clean --purge && ./auto/config && lb build'

ISO_SOURCE=$(find distro/live-build -maxdepth 1 -type f -name "$IMAGE_PREFIX-*.iso" -print -quit)
[ -n "$ISO_SOURCE" ] && [ -f "$ISO_SOURCE" ] || {
  echo "ERROR: live-build did not produce the MAHVA OS $VERSION ISO" >&2
  exit 1
}

docker run --rm -v "$ROOT/distro/live-build:/build" debian:trixie-slim   sh -lc 'rm -rf /build/chroot /build/binary /build/cache /build/.build /build/chroot.tmp'
cp -f "$ISO_SOURCE" "$ROOT/releases/"
for iso in "$ROOT"/releases/"$IMAGE_PREFIX"-*.iso; do
  [ -f "$iso" ] || continue
  (cd "$ROOT/releases" && sha256sum "$(basename "$iso")" > "$(basename "$iso").sha256")
  (cd "$ROOT/releases" && sha256sum -c "$(basename "$iso").sha256")
  ls -lh "$iso" "$iso.sha256"
done
rm -f "$ISO_SOURCE"

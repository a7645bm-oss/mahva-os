FROM debian:trixie-slim
ENV DEBIAN_FRONTEND=noninteractive
RUN apt-get update && apt-get install -y --no-install-recommends \
    live-build debootstrap ca-certificates xorriso squashfs-tools \
    dosfstools mtools syslinux-common syslinux isolinux \
    grub-pc-bin grub-efi-amd64-bin grub-efi-ia32-bin \
    rsync cpio file python3 && \
    apt-get clean && rm -rf /var/lib/apt/lists/*
WORKDIR /work

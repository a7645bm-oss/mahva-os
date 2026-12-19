# Nova Linux 0.1 build result

Date: 2026-12-19
Status: ISO build completed successfully; static inspection completed.

## Output
- File: releases/nova-linux-0.1-amd64-amd64.hybrid.iso
- Size: 1,173,258,240 bytes
- SHA-256: 3ec563c18eea78ad39afa4b60e049c3ac9a0e308c6264e3fbe050bef3f3a11ab
- Format: ISO 9660, isohybrid
- Boot catalogue: BIOS (ISOLINUX) and UEFI (GRUB EFI) entries present.

## Verified statically
- The ISO is recognized as bootable ISO 9660 media.
- The BIOS and UEFI El Torito entries are present.
- The SquashFS contains the Nova Assistant executable and desktop entry.
- The image contains the Nova wallpaper, Arc Dark, Papirus Dark, and Vazirmatn assets.
- Persian (fa_IR.UTF-8) and English (en_US.UTF-8) locales were generated in the image.
- The assistant source passed Python syntax compilation before image finalization.
- No final AI model or inference runtime is included; this is intentional for the OS/UI prototype.

## Not yet verified
- Actual boot and graphical-session testing in QEMU or on physical hardware was not possible on the build host because QEMU and /dev/kvm are unavailable.
- The ISO is a live preview only; the installer is disabled.
- Runtime RAM/CPU measurements have not been collected.
- Nova AI model, agent, privileged broker, and final offline network isolation have not yet been implemented.

## Build workspace
The source project is in /data/workspace/nova-linux.
Run ./scripts/build-iso-docker.sh from that directory to rebuild.

# Nova Linux 0.2 build result

Date: 2026-12-19
Status: Debian live ISO build completed; static verification passed.

## Release artifact

- File: releases/nova-linux-0.2-amd64-amd64.hybrid.iso
- Size: 1,716,240,384 bytes (approximately 1.60 GiB)
- SHA-256: 0de74b1b9fe754480b3b015a36ea6f1400bec0512c1773a27e8634b4769f5506
- Volume: NOVA_LINUX_02
- Format: ISO 9660 / isohybrid
- BIOS boot: ISOLINUX El Torito entry present
- UEFI boot: GRUB EFI El Torito entry present

## Local AI model

- Model: Qwen3.5-0.8B Q4_0
- File: /usr/share/nova/models/Qwen3.5-0.8B-Q4_0.gguf
- Size: 563,036,064 bytes
- SHA-256: 57d1997790d1744fba5b40a7317df71ea5e2acee28c47e78f0cce39c0703f8cf
- License: Apache-2.0
- Runtime: llama.cpp, pinned source commit 075e6c75d97b12089026c8cfa78256ae3ba183da
- CPU build: generic x86-64; AVX/AVX2/FMA disabled
- Context: 2,048 tokens
- Threads: 2
- Model service: systemd, starts in background, loopback-only API at 127.0.0.1:8088
- Agent API: 127.0.0.1:8765; inference API protected by local API key

## Desktop

- XFCE with a single bottom panel (position p=7, size 40)
- Light Arc theme, Papirus icons, Vazirmatn Persian font
- Pastel mint, pale blue and pale pink wallpaper/UI palette
- Top floating Nova launcher
- Notification bubble animates from a round shape into a message-sized rounded ellipse
- Click on launcher/notification opens the main assistant window
- GTK4 interface starts automatically in the XFCE session

## Agent security boundary

The prototype never executes a model-generated shell string.

Allowed read-only tools:
- get_system_info
- get_memory_status
- get_disk_status
- list_home (restricted to the live user's home directory)

Both services run as the unprivileged live user. No sudo/Polkit broker, no arbitrary command execution, no cloud AI endpoint, no package installation, deletion, permission changes, service management or partition tools are included.

## What was verified

- ISO is recognized as bootable ISO 9660 media.
- BIOS and UEFI El Torito entries are present.
- Model bytes and llama-server bytes inside SquashFS match the source build artifacts by SHA-256.
- Agent, UI, model, key file and systemd service files are present in SquashFS.
- Model/agent services are enabled in multi-user.target.wants.
- XFCE panel configuration contains a bottom panel at p=7 with size 40 and dark-mode false.
- Python source files passed syntax compilation before the build.
- The model was tested through the local inference API; Persian responses were coherent but slow on the four-vCPU test host.
- The read-only RAM tool was tested end-to-end through the agent API.
- SHA-256 verification of the final ISO passed.

## Not yet verified

- Actual boot of the graphical desktop in QEMU or on physical hardware was not possible on this build host because QEMU and /dev/kvm are unavailable.
- The notification animation, click targets and window positioning therefore still need visual testing on a real XFCE session.
- Idle RAM and CPU on the target device have not been measured.
- The Debian installer is intentionally disabled: this is a live preview, not a disk installer.

## Rebuild

From /data/workspace/nova-linux:

    ./scripts/build-iso-docker.sh

Generated live-build chroot/binary/cache directories are disposable and can be recreated by the build script.

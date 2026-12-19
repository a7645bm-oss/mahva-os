# MAHVA OS 0.6.0

**MAHVA OS** is a Persian-first, bilingual Debian 13 Live desktop with a small local AI assistant. It is designed to be tried from a USB stick without installing to the internal drive.

## Try, install, or recover

The boot menu is intentionally Live-first:

- **Try MAHVA OS (Persian)** — default option; boots a complete desktop without installing.
- **Try MAHVA OS (English)** — English system and desktop session.
- **Compatibility Mode** — fallback graphics path for machines with display-driver problems.
- **Installer** — a separate, explicit Debian Installer option.

The ISO is an **ISO-hybrid** image and supports BIOS and UEFI boot, including USB boot. It does not automatically partition or install to an internal disk. The installer only starts when the user explicitly selects it from the boot menu or the desktop installer shortcut.

See [USB boot instructions](docs/USB-BOOT.md) and [installation guide](docs/INSTALLATION.md).

## First-run setup

On the first desktop sign-in, Nova opens a four-step setup wizard. The same wizard can be reopened later from Settings.

1. **Language** — Persian or English.
2. **Keyboard and mouse** — US, Persian or bilingual keyboard; right/left-handed mouse; pointer speed.
3. **Local AI** — automatic model startup, concise/balanced/detailed responses, and automatic/Persian/English response language.
4. **Appearance** — automatic/light/dark theme, Nova Orbital or Pastel wallpaper, and reduced-motion preference.

Preferences are saved in `~/.config/nova/settings.json`. Language and keyboard environment changes are completed at the next graphical sign-in; pointer, wallpaper, theme, model and motion preferences are applied during the session.

The Settings application provides the same controls after setup.

## Desktop

- Debian 13 (Trixie), amd64, XFCE.
- Full-width XFCE taskbar at the bottom, using the native tasklist.
- Computer shortcut on the desktop and taskbar.
- Light/dark/automatic appearance, two wallpaper styles and reduced-motion controls.
- Papirus icons and Vazirmatn Persian font.
- English and Persian Nova UI with right-to-left / left-to-right layout.
- Network, Wi-Fi, Bluetooth, sound, display, power, mouse and keyboard settings.

## Local AI

The local model can start automatically after desktop sign-in, or be kept stopped to save memory.

- Model: Qwen3.5-0.8B Q4_0.
- Runtime: llama.cpp, generic x86-64 CPU build (no AVX/AVX2 requirement).
- Local inference only; no cloud model API.
- Configurable response language and response length.
- Model service resource limits: 2 CPU threads, 80% CPU quota, 1280 MiB memory cap, 1536-token context and up to 128 generated tokens.
- Agent service: 60% CPU quota, 192 MiB memory cap.

The assistant only offers read-only tools for system information, RAM/swap, root filesystem usage and listing files inside the live user's home directory. It does not provide arbitrary shell execution, sudo/Polkit automation, file deletion, permissions changes, package installation, service administration or partitioning.

## USB requirements and hardware

- 64-bit x86 computer.
- 4 GB RAM minimum recommended; more is better when the local AI model is enabled.
- USB drive of at least 8 GB.
- BIOS or UEFI boot support.

The USB writer erases the selected USB drive. Back up its files and double-check the target device before writing the image. See the [USB guide](docs/USB-BOOT.md).

## Build from source

Requirements: Docker Engine, internet access for package downloads, and sufficient free storage for the Live build.

```sh
./scripts/build-iso-docker.sh
```

The build uses isolated containers for the generic x86-64 llama.cpp runtime and the Debian Live image. It does not install project packages onto the host operating system.

## Project map

- `distro/live-build/` — Debian Live and bootloader configuration.
- `distro/llama-builder/` — reproducible llama.cpp CPU builder.
- `config/includes.chroot/` — files installed into the Live filesystem.
- `docs/ai/` — model card and agent security design.
- `docs/build/` — build and verification reports.
- `tests/` — test checklist and visual captures.

## Release status

MAHVA OS 0.6.0 is the current final preview for this development cycle. It is a Live + Debian Installer hybrid. BIOS, UEFI and virtual USB boot are checked during release validation; real hardware coverage is still limited to the devices available for testing.

## Downloadable assets

The published legacy ISO is MAHVA OS 0.5.1; it is not the 0.6.0 image. The Qwen3.5-0.8B Q4_0 model is published as a separate release asset.

## Preparing a public GitHub release

The model weights are a large binary asset. Keep them out of ordinary Git history; publish them using Git LFS or as a separately versioned release asset. Before making the repository public, choose a project license and review the bundled third-party notices. The model and runtime have their own upstream license terms.

## Source repository and licensing

This repository contains the project source, build configuration, documentation and text-based test notes. Generated disk images, extracted Debian build trees, captured VM screenshots, compiled runtime binaries and model weights are intentionally excluded from Git to keep the source repository manageable. Release images and model assets should be published separately after their redistribution terms and checksums are verified.

The project currently has no selected project-wide open-source license. See [LICENSE-STATUS.md](LICENSE-STATUS.md) and the [third-party notices](docs/ai/third-party-notices.md) before reusing or redistributing any part of the project.

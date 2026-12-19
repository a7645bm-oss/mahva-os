# Nova Linux 0.6.0 — build and validation

## Release artifact

- File: `releases/nova-linux-0.6.0-amd64-amd64.hybrid.iso`
- Volume ID: `NOVA_LINUX_060`
- Format: ISO-hybrid (BIOS + UEFI + USB)
- SHA-256: to be recorded after the build completes.

## Boot and installation

- Live-first Persian, English and compatibility entries.
- 10-second menu timeout; Live is the default.
- Debian Installer live integration and graphical installer launcher.
- USB hybrid support; no internal-disk write occurs from the default Live entry.

## First-run and personalization

- Four-step bilingual wizard: language, keyboard/mouse, local AI, appearance.
- Settings saved to `~/.config/nova/settings.json`.
- Language, keyboard, pointer speed and handedness are configurable.
- AI startup, response style and response language are configurable.
- Theme, wallpaper style and motion preferences are configurable.
- The wizard is available as a system-wide XFCE autostart and can be reopened later.

## Validation checklist

- [ ] All Python files compile.
- [ ] Shell hooks and build scripts pass `sh -n`.
- [ ] All XML configuration files parse.
- [ ] GTK first-run and Settings smoke tests pass.
- [ ] SHA-256 checksum passes.
- [ ] BIOS boot reaches the Live menu and desktop.
- [ ] UEFI boot reaches the Live menu and desktop.
- [ ] Hybrid ISO boots as a virtual USB device in QEMU.
- [ ] Boot menu contains the Live Persian, Live English, compatibility and installer entries.
- [ ] First-run wizard changes language direction and persists preferences.
- [ ] Graphical installer opens without proceeding to disk modification during validation.

## Resource and security notes

- Local Qwen3.5-0.8B model, llama.cpp CPU runtime.
- 2 model threads, 80% CPU quota, 1280 MiB memory cap, 1536-token context.
- Model can be disabled at first-run to conserve memory.
- Agent tools remain read-only and local.
- Installer is user-invoked; there is no automated partition or install path.

## Limitations

- USB validation is performed with a virtual USB mass-storage device in QEMU; physical USB hardware is not available in the test environment.
- Wi-Fi, Bluetooth, pointer and audio controls depend on the target machine's actual devices.
- The Live session is non-persistent by default; use the installer or a separately configured persistent Live USB to retain changes.
- A public GitHub release still requires a project license decision and a hosting plan for the large GGUF model.

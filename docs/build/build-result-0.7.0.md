# MAHVA OS 0.7.0 — build and validation report

Build date: 2026-12-19; final validation: 2026-12-20  
Base: Debian 13 (Trixie), amd64, XFCE.

## Release artifact

- File: `MAHVA-OS-0.7.0-amd64.iso`
- Build output: `releases/mahva-os-0.7.0-amd64-amd64.hybrid.iso`
- Size: 1,793,409,024 bytes (about 1.67 GiB)
- Format: ISO-hybrid with BIOS El Torito, UEFI EFI boot image, and hybrid MBR/GPT metadata.
- Volume ID: `MAHVA_OS_070`
- SHA-256: `e32a96052ece1322f0b2bae7435594b954abc998cb680c577f459a5c5c193a76`

The Qwen3.5-0.8B Q4_0 model is included in the Live filesystem and is also available as a separate GitHub Release asset. Model file SHA-256: `57d1997790d1744fba5b40a7317df71ea5e2acee28c47e78f0cce39c0703f8cf`.

## Changes

- Short Live-first boot menu with Persian as the default, English, and a safe-graphics option.
- Separate installer entry; selecting the Live option does not start installation.
- ISO-hybrid image intended for USB trial without installing to the internal disk.
- First-sign-in setup wizard for language, keyboard, mouse, local AI preferences and appearance; suppressed in Live USB sessions.
- Local AI model automatic startup is off by default and requires explicit user opt-in.
- A per-system local API key is generated at boot; no shared development API key is embedded in the ISO.
- Local assistant listens on loopback and retains its read-only tool set.

## Validation performed

Final ISO SHA-256: `e32a96052ece1322f0b2bae7435594b954abc998cb680c577f459a5c5c193a76`  
Model asset SHA-256: `57d1997790d1744fba5b40a7317df71ea5e2acee28c47e78f0cce39c0703f8cf`



- [x] Debian Live build completed successfully.
- [x] Python sources compile.
- [x] Shell scripts and Live hooks pass syntax checks.
- [x] XML configuration files parse.
- [x] Desktop files pass `desktop-file-validate`; the validator emitted only category hints, not syntax errors.
- [x] Generated GRUB configuration passes `grub-script-check`.
- [x] ISO SHA-256 matches the sidecar checksum.
- [x] ISO inspection confirms BIOS El Torito, UEFI boot image, and hybrid MBR/GPT metadata.
- [x] QEMU BIOS El Torito test reached LightDM and the `mahva-os` login prompt.
- [x] QEMU UEFI USB-only test, with no internal disk attached, reached LightDM and the `mahva-os` login prompt.
- [x] The Live boot completed `live-config`, generated the local API key, and started the MAHVA assistant API.
- [x] The static API-key file is absent from SquashFS.
- [x] The model runtime's dynamic dependencies resolve in Debian 13; `llama-server --version` runs there.
- [x] The MAHVA agent's exact Qwen JSON-schema payload returned a valid Persian `type=message` response, with `tool=""` and empty arguments, using the final 128-token balanced-response budget.
- [x] The local model remained stopped during the default Live boot.

## Not yet verified

- [ ] BIOS boot from a USB mass-storage device on a physical computer. The BIOS El Torito path passed in QEMU, but this is not the same test.
- [ ] UEFI USB boot on physical hardware. UEFI USB-only boot passed in QEMU.
- [ ] Interactive use of the first-run wizard after a full installation. The wizard source and installed-session guard are present, but its screens were not visually exercised in this test session.
- [ ] Enabling the model through the installed wizard and checking actual inference performance on target hardware.
- [ ] Wi-Fi, Bluetooth, audio, touchpad and graphics behavior across physical devices.

QEMU TCG is slower than physical hardware. The VM tests reached LightDM and the login prompt over serial; they do not replace a real USB test on the target computer.

## USB precautions

Writing the ISO to a USB drive erases that drive. The Live boot option is separate from the installer; users should select the installer only when they intentionally want to install to a chosen disk.

## Licensing

The model card records the model's Apache-2.0 terms. The project still has no selected project-wide license; see `LICENSE-STATUS.md` and `docs/ai/third-party-notices.md` before reusing or redistributing project source.

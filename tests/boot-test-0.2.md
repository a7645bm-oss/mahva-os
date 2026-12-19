# Nova Linux 0.2 — Boot test

Date: 2026-12-19

## Environment
- QEMU 10.0.13 on the Debian 13 test host.
- BIOS boot using software emulation (TCG); `/dev/kvm` was unavailable.
- Guest allocation: 4 GiB RAM, 2 virtual CPUs.
- ISO attached read-only. No virtual hard disk was attached; no installation or host-disk writes were possible.

## Result
- QEMU displayed the ISO boot menu and the `Live system (amd64)` entry.
- After selecting Live system, the Debian 13 live environment booted and reached the XFCE desktop.
- A centered password/unlock-style dialog was visible on the desktop. Its cause was not diagnosed in this run.
- Nova's floating launcher, wallpaper, notification animation, local model service, and chat interaction were not visually or functionally verified in this boot test.
- UEFI boot was not exercised; only BIOS boot was tested.

## Captures
- `nova-0.2-bios-screen.png` — boot menu.
- `nova-0.2-bios-current.png` — kernel and systemd startup.
- `nova-0.2-bios-final.png` — XFCE desktop with centered authentication dialog.

## Conclusion
The ISO boots in BIOS mode through to the XFCE live desktop in QEMU. This confirms a successful live desktop boot, not full acceptance of all Nova 0.2 UI and AI features. The temporary QEMU container was removed after testing; screenshots and this report remain in the project.

# Nova Linux 0.4.2 — build and test result

## Release artifact

- File: `releases/nova-linux-0.4.2-amd64-amd64.hybrid.iso`
- Size: **1,335,623,680 bytes** (about 1.24 GiB)
- SHA-256: `01eeff26ec79d1a9c74f61062d30e6410620518d74172cab296d53572496017e`
- Checksum sidecar: `releases/nova-linux-0.4.2-amd64-amd64.hybrid.iso.sha256`
- Volume ID: `NOVA_LINUX_042`

## Main desktop changes

- Corrected the XFCE panel position to `p=12;x=0;y=0`, verified as the bottom edge in a running 0.4.1 guest and persisted in 0.4.2 user, system-default, and first-session configuration.
- Full-width 52 px panel uses the native XFCE `tasklist` plugin, with flat task buttons and a restrained active indicator.
- Computer shortcut is included on the desktop and as a taskbar launcher. Existing Papirus icon assets were not changed.
- Desktop Settings shortcut runs `/usr/lib/nova/shell.py --settings`; the Settings app uses a distinct GTK application ID so it can be opened even when the assistant shell is active.
- The Settings hub is divided into Network/Wi-Fi, Bluetooth, Sound, Personalization/Motion, Display, Power, Input Devices, and About.
- Top Nova orb and notice animation retained; notice animation was changed to a cancellable eased timer rather than spawning many external window-manager commands.

## Resource and image-size work

- XFCE and Xorg meta packages are included to provide the complete desktop session and standard graphics/input driver set.
- Firmware selection remains explicit and limited to common Wi-Fi, Bluetooth, and graphics firmware packages.
- Package archives, APT lists, Python bytecode caches, and unneeded locale directories are removed during image construction.
- AI limits retained: llama-server 2 threads, 80% CPU quota, 1280 MiB memory cap, 1536-token context and 128 generated-token cap; agent 60% CPU quota and 192 MiB memory cap.
- Compared with 0.3.4 (1,729,495,040 bytes), the 0.4.2 ISO is approximately **22.8% smaller**.

## Validation

- Build: `P: Build completed successfully`.
- SHA-256: verified with `sha256sum -c`.
- ISO type: bootable ISO 9660 / hybrid MBR.
- El Torito: BIOS entry at `/isolinux/isolinux.bin`; UEFI entry at `/boot/grub/efi.img`.
- Live boot: QEMU/Instabox booted through systemd and LightDM to the XFCE desktop.
- Panel location: visible along the bottom edge in the 0.4.2 guest screenshot.
- Computer shortcut: visible on desktop and configured in taskbar launcher list.
- Settings launch path: Python compilation and GTK launch smoke test succeeded; a complete click-by-click visual verification of every settings control remains outstanding.
- The actual model chat loop was not repeated for this UI-only release; the previously validated local model/runtime and read-only agent remain unchanged.

## Limitations

- This image is a Live preview; disk installation is disabled.
- A full interactive settings pass (Wi-Fi adapter availability, Bluetooth hardware, audio device switching, appearance switching) needs physical hardware or a more complete VM device profile.
- Some settings actions are environment-dependent and can show unavailable status in a virtual machine without the corresponding device.

# Nova Linux 0.5.0 — build and validation

## Release scope

A desktop-focused update based on Nova Linux 0.4.2, keeping the local AI runtime and its read-only tool boundary unchanged.

## Visual and interaction changes

- New soft 3D orbital/ring wallpaper in sky blue, cyan, lavender and a subtle pink gradient.
- Dedicated night wallpaper with a deep navy and indigo palette.
- Appearance modes: Light, Dark and Automatic. Automatic schedule is 19:00–07:00 local time. Selection persists in the user's Nova config directory.
- Appearance controller updates XFCE desktop wallpaper, GTK theme, panel palette and Papirus icon variant together.
- Bottom XFCE panel remains on verified position p=12;x=0;y=0, 48 px high, with native tasklist and translucent glass CSS transitions.
- Notification history plugin added to the panel.
- Nova Quick Settings popup contains clock/date, GTK calendar, Wi-Fi switch (NetworkManager), Bluetooth switch (BlueZ), Do Not Disturb, volume slider, night-mode cycle and direct links to Settings / notification configuration.
- Nova Settings remains category-based with direct Settings shortcut.

## Applications

- Firefox ESR
- Ristretto
- Audacious
- Parole
- GNOME Calendar
- Galculator
- Catfish
- Mousepad and Thunar

## Resource profile

- Firmware packages remain explicitly limited to common wireless, Bluetooth and graphics families.
- APT lists/cache, unneeded locale directories and Python bytecode caches are removed before image creation.
- The local model remains limited to two CPU threads, 80% CPU quota, 1280 MiB memory and 1536-token context; agent cap remains 192 MiB.

## Validation before ISO build

- shell.py, appearance.py and quick-settings.py pass Python compilation.
- Panel XML parses and retains the bottom-edge position.
- Day and night SVGs parse as valid XML/SVG.
- Nova Settings page rendered in an isolated GTK/Xvfb smoke test.
- Quick Settings rendered in light and dark modes in isolated GTK/Xvfb tests.
- Debian Trixie package simulation resolved the everyday applications and XFCE notification plugin.

## Post-build validation

The following will be recorded after the 0.5.0 ISO is built and booted in Instabox:
- SHA-256 and exact ISO size.
- El Torito BIOS and UEFI boot entries.
- Live boot through XFCE login.
- Final desktop wallpaper and taskbar position.
- Notification plugin and Quick Settings launcher in the actual Live session.
- Wi-Fi/Bluetooth controls are hardware-dependent; Xvfb does not emulate wireless or Bluetooth adapters.

This remains a Live preview. Disk installation remains disabled.

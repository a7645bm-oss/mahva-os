# Nova Linux 0.5.1 — corrective release

## Scope

This is a corrective rebuild of 0.5.0. It keeps the 3D orbital day/night wallpapers, glass taskbar, notification-history plugin, Quick Settings panel, system applications and the existing local AI runtime.

## Fix

- Removed the delayed xfce4-panel --restart call from the first-session setup script. On some XFCE sessions the restart IPC timed out and displayed a "Failed to restart the panel" dialog even though the panel was already running.
- The setup script now checks for an existing xfce4-panel process and launches it only when it is absent.
- The initial XFCE session loads the full-width panel from its system/user configuration; no restart is needed to apply the layout.

## Retained desktop features

- Light / Dark / Automatic modes, with automatic switching from 19:00 to 07:00 local time.
- Day and night orbital SVG wallpapers; the desktop background itself changes with the theme.
- Translucent bottom taskbar, smooth task hover/active transitions, notification history and Nova Quick Settings.
- Quick Settings includes date/calendar, Wi-Fi, Bluetooth, Do Not Disturb, sound and night mode.
- Apps: Firefox ESR, Ristretto, Audacious, Parole, GNOME Calendar, Galculator and Catfish.
- Papirus icon theme retained, with Papirus-Dark in night mode.

## AI and system

- Qwen3.5-0.8B remains local and CPU-based, through llama.cpp.
- The local Persian agent remains loopback-only and offers only its existing read-only tools.
- Live preview only; disk installer remains disabled.

## Validation

- The 0.5.0 guest reached XFCE and showed the new wallpaper, taskbar, notification icon and Quick Settings launcher.
- Quick Settings and the Settings hub passed isolated GTK tests in light and dark modes.
- This release specifically removes the only first-session panel-restart timeout dialog observed in the 0.5.0 VM.
- ISO hash, BIOS/UEFI entries and the post-fix VM screenshot are added after the 0.5.1 build.

# Boot Nova Linux from USB

Nova Linux 0.6.0 is built as an ISO-hybrid image. It can be written to a USB drive and booted directly; installation to an internal disk is not required for trying the system.

## Write the image

1. Download `nova-linux-0.6.0-amd64-amd64.hybrid.iso` and its `.sha256` file.
2. Verify the SHA-256 checksum before writing.
3. Use an image-writing utility that supports hybrid ISO images (for example, Rufus in DD mode when prompted, balenaEtcher, or GNOME Disks).
4. Select the USB drive as the destination and write the image.
5. Safely eject the USB drive after the write finishes.

**Important:** writing an image erases the selected USB drive. Back up its files first and double-check the destination so that the internal disk is not selected.

Do not copy the ISO as a regular file onto a FAT/NTFS USB volume. Use the utility's image-writing mode.

## Boot the USB

1. Insert the USB drive.
2. Open the computer's one-time boot-device menu during startup.
3. Choose the USB device. On UEFI systems, choose its UEFI entry when available.
4. The Nova boot menu appears. The default option is **Try Nova Linux (Persian)**.
5. Select **Try Nova Linux (English)** for an English session or **Compatibility Mode** if the regular graphics option does not work.

Nova starts as a Live desktop from the USB. The default menu option does not install, repartition or format the internal disk.

## Install later (optional)

When ready to install, choose the installer entry from the boot menu or use **Install Nova Linux** on the Live desktop. The Debian Installer will ask for the target disk and installation choices. Selecting a disk and confirming partition changes can overwrite data on that disk; back up important files first.

The first-run setup wizard starts on the installed desktop and lets each user choose language, keyboard, mouse, local AI behavior and visual preferences.

## Persistence

The standard Live session is temporary. Preferences and files created during a non-persistent Live session may be lost at shutdown. Install Nova Linux to keep them on the internal target disk, or use a separately configured persistent Live USB when that feature is provided in a future release.

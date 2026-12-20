# Try MAHVA OS from a USB drive

MAHVA OS 0.7.0 is a Live-first, ISO-hybrid image. You can try the complete desktop directly from a USB drive; installing to the computer's internal disk is optional.

## 1. Create the USB

1. Download the MAHVA OS ISO and SHA-256 checksum from https://github.com/a7645bm-oss/mahva-os/releases/latest.
2. Verify the checksum before writing the image.
3. Open Rufus on Windows, balenaEtcher, or GNOME Disks on Linux.
4. Select the ISO file and USB drive. If Rufus asks how to write the image, choose DD mode.
5. Check the selected destination carefully, then start writing.

**Important:** creating the bootable USB erases the selected USB drive. Back up its files first. Do not select the computer's internal disk.

Do not copy the ISO as a regular file onto a FAT/NTFS USB volume. Use the image-writing function.

## 2. Start from the USB

1. Leave the USB inserted and restart the computer.
2. Open the computer's one-time boot menu. The key varies by manufacturer and is often shown briefly during startup (for example F12, F11, F9 or Esc).
3. Choose the USB device. On a UEFI computer, choose the entry marked UEFI when available.
4. In the MAHVA OS menu, select **Try MAHVA OS without installing**. Persian is the default; choose English for an English session.
5. The desktop runs from the USB. The default Live option does not start the installer or intentionally write to the internal disk.

If the regular graphics option does not display correctly, restart and choose **Try MAHVA OS - safe graphics**.

## 3. Install only when you choose

To install, select the separate installer entry from the boot menu or open **Install MAHVA OS** from the desktop. The installer asks you to choose the target disk and confirm the installation steps. Installing can change or erase data on the selected disk, so back up important files before proceeding.

The Live option and installer are separate choices. Simply trying MAHVA OS from USB does not start installation.

## 4. First sign-in setup

After installation, the first desktop sign-in opens the setup wizard. It lets you choose Persian or English, keyboard layout, mouse handedness and pointer speed, local AI startup and response preferences, theme, wallpaper and animation preferences. The same wizard can be reopened later from MAHVA OS Settings.

The wizard is not launched during a temporary Live USB session.

## Live session storage

The standard Live session is temporary. Files and preferences created during a non-persistent Live session may be lost after shutdown. Install MAHVA OS to keep your data and preferences.

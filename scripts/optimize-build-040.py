from pathlib import Path
import re

ROOT = Path("/data/workspace/nova-linux")
lists = ROOT / "distro/live-build/config/package-lists"

base = """live-boot
live-config
live-config-systemd
systemd-sysv
user-setup
locales
keyboard-configuration
console-setup
ca-certificates
dbus
dbus-x11
polkitd
udisks2
network-manager
network-manager-gnome
lightdm
lightdm-gtk-greeter
xserver-xorg-core
xserver-xorg-input-libinput
xserver-xorg-video-vesa
xserver-xorg-video-fbdev
xserver-xorg-video-vmware
xserver-xorg-video-amdgpu
xserver-xorg-video-intel
xserver-xorg-video-nouveau
xserver-xorg-video-radeon
sudo
curl
less
"""
(lists / "nova-base.list.chroot").write_text(base, encoding="utf-8")

desktop = """xfce4-panel
xfce4-session
xfwm4
xfdesktop4
xfce4-settings
xfce4-appfinder
xfce4-terminal
xfce4-taskmanager
xfce4-power-manager
thunar
thunar-volman
gvfs
gvfs-backends
mousepad
pavucontrol
pipewire-audio
wireplumber
arc-theme
papirus-icon-theme
fonts-dejavu-core
fonts-noto-core
fonts-noto-color-emoji
fonts-vazirmatn
mate-polkit
adwaita-icon-theme
xfce4-whiskermenu-plugin
xfce4-pulseaudio-plugin
xfce4-indicator-plugin
blueman
bluez
rfkill
"""
(lists / "nova-desktop.list.chroot").write_text(desktop, encoding="utf-8")

firmware = """wireless-regdb
firmware-iwlwifi
firmware-realtek
firmware-atheros
firmware-brcm80211
firmware-mediatek
firmware-libertas
firmware-sof-signed
firmware-intel-graphics
firmware-amd-graphics
bluez-firmware
intel-microcode
amd64-microcode
"""
(lists / "nova-firmware.list.chroot").write_text(firmware, encoding="utf-8")

auto = ROOT / "distro/live-build/auto/config"
a = auto.read_text(encoding="utf-8")
a = re.sub(r"--apt-indices\s+\w+", "--apt-indices false", a)
a = re.sub(r"--firmware-binary\s+\w+", "--firmware-binary false", a)
a = re.sub(r"--firmware-chroot\s+\w+", "--firmware-chroot false", a)
a = re.sub(r"--debian-installer\s+\w+", "--debian-installer none", a)
a = a.replace("0.3.4", "0.4.0").replace("NOVA_LINUX_034", "NOVA_LINUX_040")
auto.write_text(a, encoding="utf-8")

build = ROOT / "scripts/build-iso-docker.sh"
b = build.read_text(encoding="utf-8").replace("0.3.4", "0.4.0")
build.write_text(b, encoding="utf-8")
build.chmod(0o755)

hook = ROOT / "distro/live-build/config/hooks/live/0110-nova-services-and-panel.hook.chroot"
h = hook.read_text(encoding="utf-8")
marker = "chmod 0644 /etc/xdg/xfce4/xfconf/xfce-perchannel-xml/xfce4-panel.xml"
assert marker in h, "panel hook destination missing"
h = h.replace(
    marker,
    """mkdir -p /etc/nova
cp /etc/skel/.config/xfce4/xfconf/xfce-perchannel-xml/xfce4-panel.xml /etc/nova/xfce4-panel.xml
chmod 0644 /etc/xdg/xfce4/xfconf/xfce-perchannel-xml/xfce4-panel.xml /etc/nova/xfce4-panel.xml"""
)
hook.write_text(h, encoding="utf-8")
hook.chmod(0o755)

cleanup = ROOT / "distro/live-build/config/hooks/live/0120-nova-optimizations.hook.chroot"
cleanup.write_text(r"""#!/bin/sh
set -eu
apt-get clean >/dev/null 2>&1 || true
rm -rf /var/lib/apt/lists/*
rm -f /var/cache/apt/archives/*.deb
rm -rf /var/cache/apt/archives/partial/*
find /usr -type d -name __pycache__ -prune -exec rm -rf {} +
if [ -d /usr/share/locale ]; then
  for path in /usr/share/locale/*; do
    [ -e "$path" ] || continue
    name=$(basename "$path")
    case "$name" in
      fa|fa_IR|en|en_GB|en_US|C|locale.alias) ;;
      *) rm -rf "$path" ;;
    esac
  done
fi
rm -rf /tmp/* /var/tmp/*
""", encoding="utf-8")
cleanup.chmod(0o755)

print("Nova 0.4.0 build profile prepared.")
print("Base packages:", len(base.splitlines()), "Desktop packages:", len(desktop.splitlines()),
      "Explicit firmware packages:", len(firmware.splitlines()))

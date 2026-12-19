from pathlib import Path
import re
root=Path("/data/workspace/nova-linux")
lists=root/"distro/live-build/config/package-lists"
base="""live-boot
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
xserver-xorg
xserver-xorg-input-all
xserver-xorg-video-all
sudo
curl
less
"""
(lists/"nova-base.list.chroot").write_text(base,encoding="utf-8")
desktop=lists/"nova-desktop.list.chroot"
d=desktop.read_text(encoding="utf-8")
if "xfce4\n" not in d.splitlines():
    d="xfce4\n"+d
desktop.write_text(d,encoding="utf-8")
auto=root/"distro/live-build/auto/config"
a=auto.read_text(encoding="utf-8")
a=a.replace("0.4.0","0.4.1").replace("NOVA_LINUX_040","NOVA_LINUX_041")
for j, line in enumerate(a.splitlines()):
    if "--bootappend-live" in line:
        lines2 = a.splitlines()
        lines2[j] = line.replace("keyboard-layouts=us,ir", "keyboard-layouts=us,ir console=tty0 console=ttyS0,115200")
        a = "\n".join(lines2) + "\n"
auto.write_text(a,encoding="utf-8")
build=root/"scripts/build-iso-docker.sh"
build.write_text(build.read_text(encoding="utf-8").replace("0.4.0","0.4.1"),encoding="utf-8")
shell=root/"config/includes.chroot/usr/lib/nova/shell.py"
s=shell.read_text(encoding="utf-8").replace("Nova Linux 0.4.0","Nova Linux 0.4.1")
shell.write_text(s,encoding="utf-8")
doc=root/"docs/build/build-result-0.4.1.md"
doc.parent.mkdir(parents=True,exist_ok=True)
doc.write_text("""# Nova Linux 0.4.1

Compatibility rebuild after the 0.4.0 graphical-session test.

- Restores Debian XFCE and Xorg meta packages so all expected session services, input modules and display drivers are included.
- Retains the standard XFCE tasklist panel layout at the bottom of the display.
- Keeps the Computer shortcut, categorized Settings UI, softer task-button/context-menu CSS and reduced-cost notice animation.
- Keeps the existing Papirus icon theme and locally bundled Qwen3.5 model.
- Narrows firmware packages and retains apt cache/locale cleanup for image-size reduction.
- Adds VGA and serial kernel consoles for boot diagnostics.

The ISO is still a Live preview and does not install to disk.
""",encoding="utf-8")
print("Prepared compatibility-focused 0.4.1 rebuild.")

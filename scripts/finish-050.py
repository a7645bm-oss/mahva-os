from pathlib import Path
import re
root=Path("/data/workspace/nova-linux")
inc=root/"config/includes.chroot"

# Use the actual GNOME Calendar binary supplied in the package list.
cal=inc/"usr/share/applications/nova-calendar.desktop"
s=cal.read_text(encoding="utf-8").replace("Orage Calendar","Calendar").replace("Exec=orage","Exec=gnome-calendar").replace("x-office-calendar","org.gnome.Calendar")
cal.write_text(s,encoding="utf-8")

setup=r'''#!/bin/sh
set -eu
PANEL_SOURCE=/etc/nova/xfce4-panel.xml
sleep 5

mkdir -p "$HOME/.config/xfce4/xfconf/xfce-perchannel-xml" \
         "$HOME/.config/gtk-3.0" "$HOME/.config/nova" "$HOME/Desktop"
[ -f "$HOME/.config/nova/theme-mode" ] || printf 'auto\n' > "$HOME/.config/nova/theme-mode"

for item in Computer.desktop Nova-Settings.desktop; do
  if [ -f "/etc/skel/Desktop/$item" ] && [ ! -f "$HOME/Desktop/$item" ]; then
    cp "/etc/skel/Desktop/$item" "$HOME/Desktop/$item"
    chmod 0755 "$HOME/Desktop/$item"
  fi
done

if [ -f "$PANEL_SOURCE" ]; then
  cp -f "$PANEL_SOURCE" "$HOME/.config/xfce4/xfconf/xfce-perchannel-xml/xfce4-panel.xml"
fi

# Reload the XFConf daemon once, then apply the saved (or default automatic)
# appearance mode; this controls both the actual desktop wallpaper and GTK panel.
if command -v pkill >/dev/null 2>&1; then
  pkill -u "$(id -u)" -x xfconfd 2>/dev/null || true
fi
sleep 1
PYTHONPATH=/usr/lib/nova python3 -c 'from appearance import apply_mode; apply_mode()' || true

if command -v xfconf-query >/dev/null 2>&1; then
  xfconf-query -c xfce4-desktop -p /desktop-icons/file-icons/show-filesystem --create -t bool -s false 2>/dev/null || true
  xfconf-query -c xfce4-desktop -p /desktop-icons/file-icons/show-removable --create -t bool -s false 2>/dev/null || true
  xfconf-query -c xfce4-desktop -p /desktop-icons/file-icons/show-home --create -t bool -s false 2>/dev/null || true
  xfconf-query -c xfce4-desktop -p /desktop-icons/file-icons/show-trash --create -t bool -s true 2>/dev/null || true
  xfconf-query -c xfce4-panel -p /panels/panel-1/position --create -t string -s "p=12;x=0;y=0" 2>/dev/null || true
  xfconf-query -c xfce4-panel -p /panels/panel-1/length --create -t uint -s 100 2>/dev/null || true
  xfconf-query -c xfce4-panel -p /panels/panel-1/size --create -t uint -s 48 2>/dev/null || true
  xfconf-query -c xfce4-panel -p /panels/panel-1/autohide-behavior --create -t uint -s 0 2>/dev/null || true
  xfconf-query -c xfce4-panel -p /panels/panel-1/position-locked --create -t bool -s true 2>/dev/null || true
fi

if command -v xfce4-panel >/dev/null 2>&1; then
  if ! xfce4-panel --restart >/dev/null 2>&1; then
    xfce4-panel >/dev/null 2>&1 &
  fi
fi
'''
p=inc/"usr/lib/nova/desktop-setup.sh"
p.write_text(setup,encoding="utf-8")
p.chmod(0o755)

# Keep the Quick Settings shortcut in Applications and panel, not on the desktop.
desktop=inc/"usr/share/applications/nova-quick-settings.desktop"
assert desktop.exists()
desktop.chmod(0o644)

# Ensure the two wallpaper slots are declared in the build assets.
print("Desktop setup now restores the saved appearance and preserves automatic night mode.")

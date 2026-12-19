#!/bin/sh
set -eu
PANEL_SOURCE=/etc/nova/xfce4-panel.xml
sleep 5

mkdir -p "$HOME/.config/xfce4/xfconf/xfce-perchannel-xml" \
         "$HOME/.config/gtk-3.0" "$HOME/.config/nova" "$HOME/Desktop"
[ -f "$HOME/.config/nova/theme-mode" ] || printf 'auto\n' > "$HOME/.config/nova/theme-mode"

for item in Computer.desktop Nova-Settings.desktop Install-Nova-Linux.desktop; do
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
PYTHONPATH=/usr/lib/nova /usr/bin/python3 /usr/lib/nova/apply-user-settings.py >/dev/null 2>&1 || true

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
  if ! pgrep -u "$(id -u)" -x xfce4-panel >/dev/null 2>&1; then
    xfce4-panel >/dev/null 2>&1 &
  fi
fi

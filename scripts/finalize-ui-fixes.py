from pathlib import Path
import re
ROOT=Path("/data/workspace/nova-linux")
inc=ROOT/"config/includes.chroot"
shell=inc/"usr/lib/nova/shell.py"
s=shell.read_text(encoding="utf-8")
s=s.replace('        self.settings_status = None\n', '        self.settings_status = None\n        self._updating_settings = False\n', 1)
s=s.replace('    def _toggle_done(self, switch, success, message, kind):\n        switch.set_sensitive(True)\n        if not success:\n            switch.set_active(not switch.get_active())\n', '    def _toggle_done(self, switch, success, message, kind):\n        self._updating_settings = True\n        switch.set_sensitive(True)\n        if not success:\n            switch.set_active(not switch.get_active())\n        self._updating_settings = False\n', 1)
s=s.replace('    def on_wifi_toggled(self, switch, _pspec):\n        if not switch.get_sensitive():', '    def on_wifi_toggled(self, switch, _pspec):\n        if self._updating_settings or not switch.get_sensitive():', 1)
s=s.replace('    def on_bluetooth_toggled(self, switch, _pspec):\n        if not switch.get_sensitive():', '    def on_bluetooth_toggled(self, switch, _pspec):\n        if self._updating_settings or not switch.get_sensitive():', 1)
s=s.replace('    def refresh_device_status(self):\n        if self.settings_network_status:', '    def refresh_device_status(self):\n        self._updating_settings = True\n        if self.settings_network_status:', 1)
s=s.replace('            self.settings_widgets["bluetooth"].set_active(powered)\n        self.set_settings_status', '            self.settings_widgets["bluetooth"].set_active(powered)\n        self._updating_settings = False\n        self.set_settings_status', 1)
# Replace an incorrectly escaped colon literal in the nmcli escape decoder.
s=s.replace('line.replace("\\\\:", ":")', 'line.replace("\\\\:", ":")')
# Force exactly the valid Python literal with one escaped backslash followed by a colon.
lines=s.splitlines()
for i,line in enumerate(lines):
    if 'lines = [line.replace(' in line:
        lines[i] = '                lines = [line.replace("\\\\:", ":") for line in result.stdout.splitlines() if line.strip()]'
s="\n".join(lines)+"\n"
shell.write_text(s,encoding="utf-8")

# A session-start helper targets every monitor XFCE has actually discovered.
setup=inc/"usr/lib/nova/desktop-setup.sh"
setup.write_text("""#!/bin/sh
set -eu
WALL=/usr/share/backgrounds/nova/nova-wallpaper.svg
sleep 3
if command -v xfconf-query >/dev/null 2>&1; then
  KEYS=$(xfconf-query -c xfce4-desktop -l 2>/dev/null || true)
  FOUND=0
  for key in $(printf '%s\\n' "$KEYS" | grep '/last-image$' || true); do
    xfconf-query -c xfce4-desktop -p "$key" -s "$WALL" 2>/dev/null || true
    FOUND=1
  done
  for key in $(printf '%s\\n' "$KEYS" | grep '/image-style$' || true); do
    xfconf-query -c xfce4-desktop -p "$key" -s 5 2>/dev/null || true
  done
  if [ "$FOUND" -eq 0 ]; then
    MONITORS=$(xrandr --query 2>/dev/null | awk '$2 == "connected" {print $1}')
    for monitor in $MONITORS; do
      base="/backdrop/screen0/monitor$monitor/workspace0"
      xfconf-query -c xfce4-desktop -p "$base/last-image" --create -t string -s "$WALL" 2>/dev/null || true
      xfconf-query -c xfce4-desktop -p "$base/image-style" --create -t int -s 5 2>/dev/null || true
    done
  fi
  xfconf-query -c xfce4-desktop -p /desktop-icons/file-icons/show-filesystem --create -t bool -s false 2>/dev/null || true
  xfconf-query -c xfce4-desktop -p /desktop-icons/file-icons/show-removable --create -t bool -s false 2>/dev/null || true
  xfconf-query -c xfce4-desktop -p /desktop-icons/file-icons/show-home --create -t bool -s true 2>/dev/null || true
  xfconf-query -c xfce4-desktop -p /desktop-icons/file-icons/show-trash --create -t bool -s true 2>/dev/null || true
fi
""",encoding="utf-8")

# Update the live build hook to install a system-wide copy of the exact taskbar config.
hook=ROOT/"distro/live-build/config/hooks/live/0110-nova-services-and-panel.hook.chroot"
h=hook.read_text(encoding="utf-8")
h=h.replace('chmod 0755 /usr/lib/nova/agent.py /usr/lib/nova/shell.py', 'chmod 0755 /usr/lib/nova/agent.py /usr/lib/nova/shell.py /usr/lib/nova/desktop-setup.sh')
h=h.replace('chmod 0755 /etc/xdg/autostart/nova-shell.desktop', 'chmod 0755 /etc/xdg/autostart/nova-shell.desktop /etc/xdg/autostart/nova-desktop-setup.desktop')
# Replace the old default-panel mutation block with installation of the curated config.
marker='python3 - <<\'PY2\'\n'
idx=h.find(marker)
if idx >= 0:
    h=h[:idx]+"""mkdir -p /etc/xdg/xfce4/xfconf/xfce-perchannel-xml
cp /etc/skel/.config/xfce4/xfconf/xfce-perchannel-xml/xfce4-panel.xml \\
  /etc/xdg/xfce4/xfconf/xfce-perchannel-xml/xfce4-panel.xml
chmod 0644 /etc/xdg/xfce4/xfconf/xfce-perchannel-xml/xfce4-panel.xml

# Start the Bluetooth service so the system tray applet can discover adapters.
if command -v systemctl >/dev/null 2>&1; then
  systemctl enable bluetooth.service >/dev/null 2>&1 || true
fi
"""
hook.write_text(h,encoding="utf-8")

# Make both desktop shortcuts readable/executable for the live user.
for name in ["Nova-Settings.desktop","Nova-Assistant.desktop"]:
    f=inc/"etc/skel/Desktop"/name
    if f.exists():
        f.chmod(0o755)
setup.chmod(0o755)
print("Follow-up fixes applied.")

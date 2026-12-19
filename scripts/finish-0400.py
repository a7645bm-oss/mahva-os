from pathlib import Path
root=Path("/data/workspace/nova-linux")
shell=root/"config/includes.chroot/usr/lib/nova/shell.py"
s=shell.read_text(encoding="utf-8")
s=s.replace('0.8B\\\\nمحیط Live', '0.8B\\nمحیط Live')
shell.write_text(s,encoding="utf-8")

setup=root/"config/includes.chroot/usr/lib/nova/desktop-setup.sh"
t=setup.read_text(encoding="utf-8")
needle='''# Reload the configured panel once XFCE has completed its first-session setup.
if command -v xfce4-panel >/dev/null 2>&1; then
  if ! xfce4-panel --restart >/dev/null 2>&1; then
    xfce4-panel >/dev/null 2>&1 &
  fi
fi
'''
replacement='''# Reload XFConf after replacing the user profile, then enforce the bottom,
# full-width panel geometry via the live settings daemon.
if command -v pkill >/dev/null 2>&1; then
  pkill -u "$(id -u)" -x xfconfd 2>/dev/null || true
fi
sleep 1
if command -v xfconf-query >/dev/null 2>&1; then
  xfconf-query -c xfce4-panel -p /panels/panel-1/position --create -t string -s "p=6;x=0;y=0" 2>/dev/null || true
  xfconf-query -c xfce4-panel -p /panels/panel-1/length --create -t uint -s 100 2>/dev/null || true
  xfconf-query -c xfce4-panel -p /panels/panel-1/size --create -t uint -s 52 2>/dev/null || true
  xfconf-query -c xfce4-panel -p /panels/panel-1/autohide-behavior --create -t uint -s 0 2>/dev/null || true
  xfconf-query -c xfce4-panel -p /panels/panel-1/position-locked --create -t bool -s true 2>/dev/null || true
fi
if command -v xfce4-panel >/dev/null 2>&1; then
  if ! xfce4-panel --restart >/dev/null 2>&1; then
    xfce4-panel >/dev/null 2>&1 &
  fi
fi
'''
assert needle in t
setup.write_text(t.replace(needle,replacement,1),encoding="utf-8")
cleanup=root/"distro/live-build/config/hooks/live/0120-nova-optimizations.hook.chroot"
cs=cleanup.read_text(encoding="utf-8").replace('rm -rf /tmp/* /var/tmp/*\n','')
cleanup.write_text(cs,encoding="utf-8")
print("Panel runtime enforcement and About text corrected.")

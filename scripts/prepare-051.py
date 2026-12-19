from pathlib import Path
root=Path("/data/workspace/nova-linux")
inc=root/"config/includes.chroot"

# The panel already reads its system/user profile at session start. Do not
# restart it from the delayed desktop-setup autostart, as XFCE's restart IPC
# can time out while the notification and quick-settings plugins initialize.
p=inc/"usr/lib/nova/desktop-setup.sh"
s=p.read_text(encoding="utf-8")
old='''if command -v xfce4-panel >/dev/null 2>&1; then
  if ! xfce4-panel --restart >/dev/null 2>&1; then
    xfce4-panel >/dev/null 2>&1 &
  fi
fi
'''
new='''if command -v xfce4-panel >/dev/null 2>&1; then
  if ! pgrep -u "$(id -u)" -x xfce4-panel >/dev/null 2>&1; then
    xfce4-panel >/dev/null 2>&1 &
  fi
fi
'''
assert old in s, "Expected panel restart block not found"
p.write_text(s.replace(old,new,1),encoding="utf-8")
p.chmod(0o755)

# Create a small corrective release while preserving the UI and package set.
auto=root/"distro/live-build/auto/config"
a=auto.read_text(encoding="utf-8").replace("0.5.0","0.5.1").replace("NOVA_LINUX_050","NOVA_LINUX_051")
auto.write_text(a,encoding="utf-8")
build=root/"scripts/build-iso-docker.sh"
b=build.read_text(encoding="utf-8").replace("0.5.0","0.5.1")
build.write_text(b,encoding="utf-8")
build.chmod(0o755)
shell=inc/"usr/lib/nova/shell.py"
shell.write_text(shell.read_text(encoding="utf-8").replace("Nova Linux 0.5.0","Nova Linux 0.5.1"),encoding="utf-8")

print("Nova 0.5.1: removed timed-out panel restart; panel now starts only if missing.")

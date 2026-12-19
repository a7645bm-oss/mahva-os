from pathlib import Path
root=Path("/data/workspace/nova-linux")
shell=root/"config/includes.chroot/usr/lib/nova/shell.py"
s=shell.read_text(encoding="utf-8")
old='''    def hide_launcher_taskbar(self):
        width, _height = screen_geometry()
        move_x11_window("Nova Launcher", max(4, (width - 44) // 2), 5, 44, 44)
        return GLib.SOURCE_REMOVE
'''
new='''    def hide_launcher_taskbar(self):
        # Apply the X11 EWMH flags after the window manager has mapped the
        # transparent launcher, so it stays out of the taskbar and pager.
        try:
            subprocess.run(
                ["wmctrl", "-r", "Nova Launcher", "-b", "add,skip_taskbar,skip_pager"],
                capture_output=True, text=True, timeout=1, check=False
            )
        except Exception:
            pass
        width, _height = screen_geometry()
        move_x11_window("Nova Launcher", max(4, (width - 44) // 2), 5, 44, 44)
        return GLib.SOURCE_REMOVE
'''
assert old in s, "launcher helper region changed unexpectedly"
shell.write_text(s.replace(old,new,1),encoding="utf-8")
for f in [root/"distro/live-build/auto/config",root/"scripts/build-iso-docker.sh"]:
    t=f.read_text(encoding="utf-8").replace("0.3.1","0.3.2").replace("NOVA_LINUX_031","NOVA_LINUX_032")
    f.write_text(t,encoding="utf-8")
p=root/"scripts/patch-gtk4-launcher.py"
if p.exists(): p.unlink()
print("Launcher EWMH flags added; release is now 0.3.2.")

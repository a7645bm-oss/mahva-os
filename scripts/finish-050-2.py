from pathlib import Path
root=Path("/data/workspace/nova-linux")
inc=root/"config/includes.chroot"

# Explicitly include runtime and X11 helpers used by the floating launcher and popup.
p=root/"distro/live-build/config/package-lists/nova-desktop.list.chroot"
s=p.read_text(encoding="utf-8")
for pkg in ["python3-gi","gir1.2-gtk-4.0","wmctrl","xdotool","x11-xserver-utils","x11-utils"]:
    if pkg not in s.splitlines():
        s += pkg + "\n"
p.write_text(s,encoding="utf-8")

# Allow the already-running GTK shell to follow changes made from Quick Settings.
shell=inc/"usr/lib/nova/shell.py"
src=shell.read_text(encoding="utf-8")
old='''    def check_auto_appearance(self):
        if self.theme_mode == "auto" and is_dark("auto") != self.dark_mode:
            self.set_appearance("auto", persist=False)
        return GLib.SOURCE_CONTINUE
'''
new='''    def check_auto_appearance(self):
        selected = read_mode()
        if selected != self.theme_mode or is_dark(selected) != self.dark_mode:
            self.theme_mode = selected
            self.set_appearance(selected, persist=False)
        return GLib.SOURCE_CONTINUE
'''
assert old in src
src=src.replace(old,new,1)
# Keep the three appearance choice buttons visually synchronized.
src=src.replace('''        theme_box = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=7)
        for label, mode in [("روشن", "light"), ("تیره", "dark"), ("خودکار", "auto")]:
''','''        theme_box = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=7)
        self.appearance_buttons = {}
        for label, mode in [("روشن", "light"), ("تیره", "dark"), ("خودکار", "auto")]:
''',1)
src=src.replace('''            button.connect("clicked", lambda _b, selected=mode: self.set_appearance(selected))
            theme_box.append(button)
''','''            button.connect("clicked", lambda _b, selected=mode: self.set_appearance(selected))
            self.appearance_buttons[mode] = button
            theme_box.append(button)
''',1)
src=src.replace('''        self.dark_mode = dark
        apply_css(dark)
        for window in (self.main_window, self.launcher, self.notice_window):
''','''        self.dark_mode = dark
        apply_css(dark)
        for mode, button in getattr(self, "appearance_buttons", {}).items():
            button.remove_css_class("primary")
            button.remove_css_class("nav")
            button.add_css_class("primary" if mode == self.theme_mode else "nav")
        for window in (self.main_window, self.launcher, self.notice_window):
''',1)
shell.write_text(src,encoding="utf-8")

# Remove the corrupted transfer stub; the real wallpaper is vector and lives in backgrounds/nova.
for f in [root/"build-artifacts/nova-wallpaper-day.b64",
          root/"config/includes.chroot/usr/share/backgrounds/nova/nova-wallpaper-day.webp",
          root/"config/includes.chroot/usr/share/backgrounds/nova/nova-wallpaper-night.webp"]:
    try: f.unlink()
    except FileNotFoundError: pass

print("Added explicit GTK/X11 dependencies and synchronized external day/night selections.")

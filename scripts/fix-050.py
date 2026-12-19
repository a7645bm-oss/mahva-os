from pathlib import Path
root=Path("/data/workspace/nova-linux")
inc=root/"config/includes.chroot"

# Point the shared appearance controller at the actual lightweight vector wallpapers.
p=inc/"usr/lib/nova/appearance.py"
s=p.read_text(encoding="utf-8").replace("nova-wallpaper-day.webp","nova-wallpaper-day.svg").replace("nova-wallpaper-night.webp","nova-wallpaper-night.svg")
p.write_text(s,encoding="utf-8")

# Correct the Quick Settings app's dark palette and apply it dynamically.
q=inc/"usr/lib/nova/quick-settings.py"
src=q.read_text(encoding="utf-8")
src=src.replace("from appearance import read_mode, apply_mode",
                "from appearance import read_mode, apply_mode, is_dark")
dark_css=r'''
DARK_CSS = b"""
.quick-shell.dark-mode { background: rgba(14,27,47,.98); color: #e7f1ff; border-color: #3a526e; }
.quick-shell.dark-mode .quick-title, .quick-shell.dark-mode .quick-time { color: #e1efff; }
.quick-shell.dark-mode .quick-date, .quick-shell.dark-mode .quick-sub { color: #a4bbd4; }
.quick-shell.dark-mode .quick-card { background: #20344f; color: #e8f2ff; border-color: #3a5575; }
.quick-shell.dark-mode .quick-card:hover { background: #2a4567; }
.quick-shell.dark-mode .quick-label { color: #e0efff; }
.quick-shell.dark-mode button.flat { color: #e3efff; }
.quick-shell.dark-mode button.flat:hover { background: #29415e; }
.quick-shell.dark-mode calendar { background: #1b2c45; color: #e7f1ff; border-color: #3b5674; }
.quick-shell.dark-mode calendar header, .quick-shell.dark-mode calendar button { color: #e7f1ff; }
.quick-shell.dark-mode scale trough { background: #344a67; }
.quick-shell.dark-mode scale highlight { background: #60b7ed; }
"""
'''
if "DARK_CSS = b" not in src:
    src=src.replace("def run(args, timeout=4):", dark_css+"\ndef run(args, timeout=4):",1)
src=src.replace('''        provider = Gtk.CssProvider()
        provider.load_from_data(CSS)
        Gtk.StyleContext.add_provider_for_display(
            Gdk.Display.get_default(), provider, Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION
        )
        self.build_window()
''','''        self.provider = Gtk.CssProvider()
        self.apply_theme_css()
        Gtk.StyleContext.add_provider_for_display(
            Gdk.Display.get_default(), self.provider, Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION
        )
        self.build_window()
''',1)
src=src.replace('''        root.add_css_class("quick-shell")
        root.set_direction(Gtk.TextDirection.RTL)
''','''        root.add_css_class("quick-shell")
        if is_dark(self.mode):
            root.add_css_class("dark-mode")
        root.set_direction(Gtk.TextDirection.RTL)
''',1)
src=src.replace('''        self.volume_scale.set_draw_value(False)
        self.volume_scale.set_draw_value(False)
''','''        self.volume_scale.set_draw_value(False)
''',1)
src=src.replace('''        dark = apply_mode(self.mode)
        self.night_button.set_label(self.night_label())
''','''        dark = apply_mode(self.mode)
        self.apply_theme_css()
        if dark:
            self.window.get_child().add_css_class("dark-mode")
        else:
            self.window.get_child().remove_css_class("dark-mode")
        self.night_button.set_label(self.night_label())
''',1)
insert='''    def apply_theme_css(self):
        if getattr(self, "provider", None):
            self.provider.load_from_data(CSS + (DARK_CSS if is_dark(self.mode) else b""))

'''
src=src.replace("    def build_window(self):\\n",insert+"    def build_window(self):\\n",1)
q.write_text(src,encoding="utf-8")

# Fix the accidental double append if present and the quick settings mode helper.
shell=inc/"usr/lib/nova/shell.py"
s=shell.read_text(encoding="utf-8")
s=s.replace("            dark = apply_mode(self.theme_mode, persist=False)\\n            dark = apply_mode(self.theme_mode, persist=False)\\n",
            "            dark = apply_mode(self.theme_mode, persist=False)\\n")
s=s.replace("        card.append(button)\\n        card.append(button)\\n        return card\\n",
            "        card.append(button)\\n        return card\\n")
shell.write_text(s,encoding="utf-8")
print("Appearance wallpaper paths and Quick Settings night styling fixed.")

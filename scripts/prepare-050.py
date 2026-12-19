from pathlib import Path
import re
import xml.etree.ElementTree as ET

def replace_region(text, start_marker, end_marker, replacement):
    start = text.index(start_marker)
    end = text.index(end_marker, start)
    return text[:start] + replacement + text[end:]

ROOT = Path("/data/workspace/nova-linux")
INC = ROOT / "config/includes.chroot"
shell = INC / "usr/lib/nova/shell.py"
src = shell.read_text(encoding="utf-8")

# Shared persistent theme state and the automatically scheduled night mode.
if "from appearance import read_mode, apply_mode, is_dark" not in src:
    src = src.replace("from gi.repository import Gtk, Gdk, GLib\n",
                      "from gi.repository import Gtk, Gdk, GLib\nfrom appearance import read_mode, apply_mode, is_dark\n", 1)

dark_css = r'''
DARK_CSS = b"""
window.dark-mode { background: #101b2e; color: #e8f0ff; }
window.dark-mode .card, window.dark-mode .settings-card,
window.dark-mode .settings-content { background: #1b2b43; color: #e8f0ff; border-color: #314762; }
window.dark-mode .sidebar, window.dark-mode .settings-nav { background: #15253b; border-color: #2b405b; }
window.dark-mode .title, window.dark-mode .settings-heading,
window.dark-mode .settings-page-title { color: #d7eaff; }
window.dark-mode .subtitle, window.dark-mode .dim,
window.dark-mode .settings-description { color: #a4bad2; }
window.dark-mode button.nav, window.dark-mode button.flat {
  background: #243750; color: #e5f0ff; border-color: #314b68;
}
window.dark-mode button.nav:hover, window.dark-mode button.flat:hover { background: #2b4667; }
window.dark-mode .settings-nav-button.active { background: #294d70; color: #ffffff; border-color: #3c648b; }
window.dark-mode entry { background: #14243a; color: #edf4ff; border-color: #314862; }
window.dark-mode .chat-user { background: #203d60; color: #ecf5ff; border-color: #31597f; }
window.dark-mode .chat-ai { background: #1d453f; color: #e2fff3; border-color: #2b675c; }
window.dark-mode .chat-notice { background: #4a2d4d; color: #ffefff; border-color: #68456c; }
window.dark-mode .notice-pill { background: linear-gradient(120deg,#1b3853,#25345e 60%,#4c3153); border-color: #3e5778; }
window.dark-mode .notice-text { color: #eaf3ff; }
window.dark-mode switch slider, window.dark-mode scale slider { background: #dcecff; }
window.dark-mode scale trough { background: #2c405b; }
window.dark-mode scale highlight { background: #68b7ee; }
"""
'''
if "DARK_CSS = b" not in src:
    src = src.replace("\ndef apply_css():\n", "\n" + dark_css + "\ndef apply_css(dark=False):\n", 1)
    src = src.replace(
        '''def apply_css(dark=False):
    provider = Gtk.CssProvider()
    provider.load_from_data(CSS)
    display = Gdk.Display.get_default()
    Gtk.StyleContext.add_provider_for_display(
        display, provider, Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION
    )
''',
        '''STYLE_PROVIDER = None

def apply_css(dark=False):
    global STYLE_PROVIDER
    if STYLE_PROVIDER is None:
        STYLE_PROVIDER = Gtk.CssProvider()
        Gtk.StyleContext.add_provider_for_display(
            Gdk.Display.get_default(), STYLE_PROVIDER,
            Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION
        )
    STYLE_PROVIDER.load_from_data(CSS + (DARK_CSS if dark else b""))
''',
        1
    )

# Remove the GTK3-incompatible text-align declaration from the popover CSS.
src = src.replace(" text-align: start;", "")

src = src.replace(
    "        self.settings_nav_buttons = {}\n",
    "        self.settings_nav_buttons = {}\n        self.theme_mode = read_mode()\n        self.dark_mode = is_dark(self.theme_mode)\n        self._auto_theme_timer_started = False\n",
    1
)

# Both startup paths apply the saved theme, then check automatic night mode.
src = src.replace(
    '''        if self.initial_page:
            apply_css()
            self.make_notice()
''',
    '''        if self.initial_page:
            apply_css(self.dark_mode)
            self.apply_saved_appearance()
            self.start_auto_theme_timer()
            self.make_notice()
''',
    1
)
src = src.replace(
    '''        apply_css()
        self.make_launcher()
        self.make_notice()
''',
    '''        apply_css(self.dark_mode)
        self.apply_saved_appearance()
        self.start_auto_theme_timer()
        self.make_launcher()
        self.make_notice()
''',
    1
)

# Mark each visible Nova window so the night CSS covers the whole application.
src = src.replace(
    'self.launcher.add_css_class("launcher-window")',
    'self.launcher.add_css_class("launcher-window")\n        if self.dark_mode: self.launcher.add_css_class("dark-mode")',
    1
)
src = src.replace(
    'self.notice_window.add_css_class("notice-window")',
    'self.notice_window.add_css_class("notice-window")\n        if self.dark_mode: self.notice_window.add_css_class("dark-mode")',
    1
)
src = src.replace(
    'self.main_window.add_css_class("nova-main")',
    'self.main_window.add_css_class("nova-main")\n        if self.dark_mode: self.main_window.add_css_class("dark-mode")',
    1
)

# Replace the old binary theme switch with Light / Dark / Automatic controls.
personal = r'''    def make_personal_settings(self):
        page = self.settings_section("شخصی‌سازی", "پس‌زمینه، حالت شب و حرکت‌های محیط را کنترل کن.")
        theme_box = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=7)
        for label, mode in [("روشن", "light"), ("تیره", "dark"), ("خودکار", "auto")]:
            button = Gtk.Button(label=label)
            button.add_css_class("primary" if self.theme_mode == mode else "nav")
            button.connect("clicked", lambda _b, selected=mode: self.set_appearance(selected))
            theme_box.append(button)
        page.append(self.make_setting_card(
            "preferences-desktop-theme-symbolic", "حالت ظاهری",
            "خودکار: از ساعت ۱۹ تا ۷ صبح پس‌زمینه و پنل تیره می‌شوند؛ در بقیهٔ ساعات روشن می‌مانند.",
            theme_box
        ))
        motion = Gtk.Switch()
        motion.set_valign(Gtk.Align.CENTER)
        motion.set_active(self.motion_enabled)
        motion.connect("notify::active", self.on_motion_toggled)
        page.append(self.make_setting_card(
            "preferences-desktop-effects-symbolic", "حرکت‌های نرم",
            "حرکت‌های اعلان و بازشدن پنل را روشن کن؛ خاموش‌کردن آن مصرف منابع را کمتر می‌کند.", motion
        ))
        page.append(self.make_action_card(
            "preferences-desktop-wallpaper-symbolic", "پس‌زمینهٔ دسکتاپ",
            "تصویر سه‌بعدی Nova برای حالت روشن و نسخهٔ تاریک آن برای حالت شب.",
            "انتخاب پس‌زمینه", lambda: self.launch_tool(["xfdesktop-settings"])
        ))
        return page

'''
src = replace_region(src, "    def make_personal_settings(self):\n", "    def make_display_settings(self):\n", personal)

appearance_methods = r'''    def apply_saved_appearance(self):
        def worker():
            dark = apply_mode(self.theme_mode, persist=False)
            GLib.idle_add(self.finish_appearance, dark, self.theme_mode, False)
        threading.Thread(target=worker, daemon=True).start()

    def start_auto_theme_timer(self):
        if not self._auto_theme_timer_started:
            self._auto_theme_timer_started = True
            GLib.timeout_add_seconds(60, self.check_auto_appearance)

    def check_auto_appearance(self):
        if self.theme_mode == "auto" and is_dark("auto") != self.dark_mode:
            self.set_appearance("auto", persist=False)
        return GLib.SOURCE_CONTINUE

    def set_appearance(self, mode, persist=True):
        if isinstance(mode, bool):
            mode = "dark" if mode else "light"
        if mode not in {"light", "dark", "auto"}:
            mode = "auto"
        self.theme_mode = mode
        def worker():
            dark = apply_mode(mode, persist=persist)
            GLib.idle_add(self.finish_appearance, dark, mode, True)
        threading.Thread(target=worker, daemon=True).start()

    def finish_appearance(self, dark, mode, show_status=True):
        self.dark_mode = dark
        apply_css(dark)
        for window in (self.main_window, self.launcher, self.notice_window):
            if not window:
                continue
            if dark:
                window.add_css_class("dark-mode")
            else:
                window.remove_css_class("dark-mode")
        if show_status:
            label = {"light": "حالت روشن فعال شد.", "dark": "حالت شب فعال شد.",
                     "auto": "حالت شب خودکار فعال شد؛ زمان‌بندی ۱۹ تا ۷."}[mode]
            self.set_settings_status(label)
        return GLib.SOURCE_REMOVE

'''
src = replace_region(src, "    def set_appearance(self, dark):\n", "    def open_system_settings(self):\n", appearance_methods)

# Update About version.
src = src.replace("Nova Linux 0.4.2", "Nova Linux 0.5.0")
shell.write_text(src, encoding="utf-8")

# Add the quick settings launcher entry.
quick_desktop = '''[Desktop Entry]
Version=1.0
Type=Application
Name=مرکز کنترل Nova
Name[en]=Nova Quick Settings
Comment=Wi-Fi, Bluetooth, sound, date and night mode
Exec=/usr/bin/python3 /usr/lib/nova/quick-settings.py
Icon=preferences-system
Terminal=false
Categories=Settings;System;
StartupNotify=true
'''
(INC / "usr/share/applications/nova-quick-settings.desktop").write_text(quick_desktop, encoding="utf-8")

# Install a compact set of everyday apps with translated-friendly menu names.
apps = {
    "nova-calendar.desktop": ("تقویم", "Orage Calendar", "orage", "x-office-calendar"),
    "nova-calculator.desktop": ("ماشین حساب", "Calculator", "galculator", "accessories-calculator"),
    "nova-image-viewer.desktop": ("نمایش تصاویر", "Image Viewer", "ristretto", "image-x-generic"),
    "nova-music.desktop": ("پخش موسیقی", "Music Player", "audacious", "audio-x-generic"),
    "nova-video.desktop": ("پخش فیلم", "Video Player", "parole", "video-x-generic"),
    "nova-search.desktop": ("جست‌وجوی فایل", "File Search", "catfish", "system-search"),
}
for filename, (fa, en, command, icon) in apps.items():
    data = f"""[Desktop Entry]
Version=1.0
Type=Application
Name={fa}
Name[en]={en}
Exec={command}
Icon={icon}
Terminal=false
Categories=Utility;AudioVideo;System;
StartupNotify=true
"""
    (INC / "usr/share/applications" / filename).write_text(data, encoding="utf-8")

# Desktop notification service starts with the XFCE session. The panel plugin
# itself is configured in the panel XML by the next step.
autostart = INC / "etc/xdg/autostart/nova-quick-settings.desktop"
autostart.write_text(quick_desktop.replace("Exec=/usr/bin/python3 /usr/lib/nova/quick-settings.py",
                      "Exec=/usr/bin/python3 /usr/lib/nova/quick-settings.py --panel"),
                     encoding="utf-8")
(autostart).unlink()  # launched on demand from the taskbar, not at every login

# Extend the XFCE panel with the notification-history plugin and quick-settings launcher.
panel_path = INC / "etc/skel/.config/xfce4/xfconf/xfce-perchannel-xml/xfce4-panel.xml"
tree = ET.parse(panel_path)
root = tree.getroot()
panel_node = root.find("./property[@name='panels']/property[@name='panel-1']")
ids_node = panel_node.find("./property[@name='plugin-ids']")
plugins_node = root.find("./property[@name='plugins']")
existing = [int(v.get("value")) for v in ids_node.findall("value")]
for new_id in (15, 16):
    if new_id not in existing:
        ET.SubElement(ids_node, "value", {"type": "int", "value": str(new_id)})
ET.SubElement(plugins_node, "property", {
    "name": "plugin-15", "type": "string", "value": "notification-plugin"
})
plugin16 = ET.SubElement(plugins_node, "property", {
    "name": "plugin-16", "type": "string", "value": "launcher"
})
items = ET.SubElement(plugin16, "property", {"name": "items", "type": "array"})
ET.SubElement(items, "value", {"type": "string", "value": "nova-quick-settings.desktop"})
# A thinner glass panel with slightly smaller icons.
for name, value in (("size", "48"), ("icon-size", "23"), ("background-alpha", "86")):
    prop = panel_node.find(f"./property[@name='{name}']")
    if prop is not None:
        prop.set("value", value)
ET.indent(tree, space="  ")
tree.write(panel_path, encoding="utf-8", xml_declaration=True)
(INC / "etc/nova").mkdir(parents=True, exist_ok=True)
(INC / "etc/nova/xfce4-panel.xml").write_text(
    panel_path.read_text(encoding="utf-8"), encoding="utf-8"
)

# Package profile and build version.
desktop_list = ROOT / "distro/live-build/config/package-lists/nova-desktop.list.chroot"
d = desktop_list.read_text(encoding="utf-8")
for package in ["firefox-esr", "ristretto", "audacious", "parole", "galculator",
                "catfish", "gnome-calendar", "xfce4-clipman", "xfce4-notifyd", "libnotify-bin"]:
    if package not in d.splitlines():
        d += package + "\n"
desktop_list.write_text(d, encoding="utf-8")

auto = ROOT / "distro/live-build/auto/config"
a = auto.read_text(encoding="utf-8").replace("0.4.2", "0.5.0").replace("NOVA_LINUX_042", "NOVA_LINUX_050")
auto.write_text(a, encoding="utf-8")
build = ROOT / "scripts/build-iso-docker.sh"
b = build.read_text(encoding="utf-8").replace("0.4.2", "0.5.0")
build.write_text(b, encoding="utf-8")
build.chmod(0o755)
print("Nova 0.5.0 application, theme, notification and package profile updated.")

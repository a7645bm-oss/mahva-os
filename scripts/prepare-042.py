from pathlib import Path
import re

ROOT = Path("/data/workspace/nova-linux")
INC = ROOT / "config/includes.chroot"

# Correct panel geometry: p=12 is the bottom edge in XFCE.
panel = INC / "etc/skel/.config/xfce4/xfconf/xfce-perchannel-xml/xfce4-panel.xml"
text = panel.read_text(encoding="utf-8")
assert 'value="p=6;x=0;y=0"' in text
panel.write_text(text.replace('value="p=6;x=0;y=0"', 'value="p=12;x=0;y=0"', 1), encoding="utf-8")
etc_panel = INC / "etc/nova/xfce4-panel.xml"
etc_panel.write_text(panel.read_text(encoding="utf-8"), encoding="utf-8")

setup = INC / "usr/lib/nova/desktop-setup.sh"
setup_text = setup.read_text(encoding="utf-8")
assert '"p=6;x=0;y=0"' in setup_text
setup.write_text(setup_text.replace('"p=6;x=0;y=0"', '"p=12;x=0;y=0"'), encoding="utf-8")

# Give the Settings shortcut its own GTK application ID. This lets a desktop
# click open the custom Settings hub even while the assistant shell is active.
shell = INC / "usr/lib/nova/shell.py"
source = shell.read_text(encoding="utf-8")
if "import sys\n" not in source:
    source = source.replace("import subprocess\n", "import subprocess\nimport sys\n", 1)

source = source.replace(
    '    def __init__(self):\n        super().__init__(application_id="org.nova.linux.Shell")\n',
    '''    def __init__(self, initial_page=None):
        self.initial_page = initial_page
        app_id = "org.nova.linux.Settings" if initial_page else "org.nova.linux.Shell"
        super().__init__(application_id=app_id)
''',
    1
)

source = source.replace(
    '''    def on_activate(self, _app):
        if self.launcher:
            self.launcher.present()
            return
        apply_css()
        self.make_launcher()
        self.make_notice()
        GLib.timeout_add_seconds(8, self.refresh_health)
        self.refresh_health()
''',
    '''    def on_activate(self, _app):
        if self.initial_page:
            apply_css()
            self.make_notice()
            self.build_main()
            self.show_page(self.initial_page)
            self.initial_page = None
            GLib.timeout_add_seconds(8, self.refresh_health)
            self.refresh_health()
            return
        if self.launcher:
            self.launcher.present()
            return
        apply_css()
        self.make_launcher()
        self.make_notice()
        GLib.timeout_add_seconds(8, self.refresh_health)
        self.refresh_health()
''',
    1
)

source = source.replace(
    '        info = Gtk.Label(label="Nova Linux 0.4.0\\\\nDebian 13',
    '        info = Gtk.Label(label="Nova Linux 0.4.2\\\\nDebian 13',
    1
)

source = source.replace(
    '''if __name__ == "__main__":
    NovaShell().run([])
''',
    '''if __name__ == "__main__":
    initial_page = "settings" if "--settings" in sys.argv else None
    NovaShell(initial_page=initial_page).run([])
''',
    1
)
shell.write_text(source, encoding="utf-8")

settings_entry = '''[Desktop Entry]
Version=1.0
Type=Application
Name=تنظیمات سیستم
Name[en]=System Settings
Comment=Wi-Fi, Bluetooth, sound, display and personalization
Exec=/usr/bin/python3 /usr/lib/nova/shell.py --settings
Icon=preferences-system
Terminal=false
Categories=Settings;X-XFCE-SettingsDialog;
StartupNotify=true
'''
for path in [
    INC / "etc/skel/Desktop/Nova-Settings.desktop",
    INC / "usr/share/applications/nova-settings.desktop",
]:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(settings_entry, encoding="utf-8")
    if "Desktop" in str(path):
        path.chmod(0o755)
    else:
        path.chmod(0o644)

# A distinct menu entry for the same Settings hub.
for path in [
    INC / "etc/skel/Desktop/Nova-Settings.desktop",
    INC / "usr/share/applications/nova-settings.desktop",
]:
    assert "--settings" in path.read_text(encoding="utf-8")

# Bump image metadata and build output names.
auto = ROOT / "distro/live-build/auto/config"
a = auto.read_text(encoding="utf-8").replace("0.4.1", "0.4.2").replace("NOVA_LINUX_041", "NOVA_LINUX_042")
auto.write_text(a, encoding="utf-8")
build = ROOT / "scripts/build-iso-docker.sh"
build.write_text(build.read_text(encoding="utf-8").replace("0.4.1", "0.4.2"), encoding="utf-8")
build.chmod(0o755)

print("Prepared Nova 0.4.2: bottom panel and direct Nova Settings shortcut.")

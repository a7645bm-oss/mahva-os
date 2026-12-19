from pathlib import Path
import re

ROOT = Path("/data/workspace/nova-linux")
INC = ROOT / "config/includes.chroot"
NOVA = INC / "usr/lib/nova"

# Fix translation normalization and ensure AI response language is independent
# from the UI language.
i18n = NOVA / "i18n.py"
s = i18n.read_text(encoding="utf-8")
s = s.replace("key.replace('\\\\u200c', '')", "key.replace('\\u200c', '')")
s = s.replace('"بلوتوث و دستگاه‌ها": "Bluetooth & devices",',
              '"بلوتوث و دستگاه‌ها": "Bluetooth & devices",\n    "بلوتوث": "Bluetooth",\n    "انگلیسی (آمریکا)": "English (US)",\n    "فارسی": "Persian",\n    "راست‌دست": "Right-handed",\n    "چپ‌دست": "Left-handed",')
i18n.write_text(s, encoding="utf-8")

agent = NOVA / "agent.py"
a = agent.read_text(encoding="utf-8")
fa_start = a.find("    elif reply_language == \"fa\":")
else_start = a.find("    else:\n        prompt =", fa_start)
if fa_start >= 0 and else_start > fa_start:
    a = a[:fa_start] + '''    elif reply_language == "fa":
        prompt = """تو Nova، دستیار لینوکس هستی و به فارسی پاسخ می‌دهی. فقط JSON مطابق schema بده.
پاسخ عادی: type=message؛ برای اطلاعات زنده فقط از ابزارهای خواندنی مجاز استفاده کن.
هرگز شِل اجرا نکن و تنظیمات، فایل‌ها، مجوزها، بسته‌ها، سرویس‌ها یا پارتیشن‌ها را تغییر نده."""
''' + a[else_start:]
a = a.replace('return prompt + "\\\\n" + style_rules.get(style, style_rules["balanced"])',
              'return prompt + "\\n" + style_rules.get(style, style_rules["balanced"])')
agent.write_text(a, encoding="utf-8")

# Add persistent preference-aware AI and input controls to the Settings hub.
shell = NOVA / "shell.py"
src = shell.read_text(encoding="utf-8")
imports = "from i18n import tr, is_rtl\n"
if "from user_settings import load_settings" not in src:
    src = src.replace(imports, imports +
                      "from user_settings import load_settings, save_settings, apply_keyboard, apply_mouse, set_model_runtime\n", 1)
src = src.replace("        self.motion_enabled = True\n",
                  '        self.user_preferences = load_settings()\n        self.motion_enabled = bool(self.user_preferences.get("animations", True))\n', 1)

lines = src.splitlines(keepends=True)
for i, line in enumerate(lines):
    if '"personal"' in line and "make_personal_settings" in line:
        if not any('"assistant"' in x for x in lines):
            lines.insert(i + 1, '            ("assistant", tr("دستیار هوشمند"), "applications-science-symbolic", self.make_ai_settings),\n')
        break
src = "".join(lines)

if "    def make_ai_settings(self):\n" not in src:
    anchor = "    def make_display_settings(self):\n"
    ai_page = '''    def make_ai_settings(self):
        page = self.settings_section(
            tr("دستیار هوشمند"),
            tr("مدیریت اجرای مدل محلی، زبان پاسخ و میزان جزئیات.")
        )
        prefs = load_settings()
        model_row = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=10)
        model_text = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=3)
        title = Gtk.Label(label=tr("اجرای خودکار مدل محلی"))
        title.add_css_class("settings-heading")
        title.set_halign(Gtk.Align.START)
        model_text.append(title)
        desc = Gtk.Label(label=tr("مدل روی همین دستگاه اجرا می‌شود؛ خاموش‌کردن آن حافظه را آزاد می‌کند."))
        desc.add_css_class("settings-description")
        desc.set_wrap(True)
        desc.set_halign(Gtk.Align.START)
        model_text.append(desc)
        model_text.set_hexpand(True)
        model_row.append(model_text)
        self.model_enabled_switch = Gtk.Switch()
        self.model_enabled_switch.set_valign(Gtk.Align.CENTER)
        self.model_enabled_switch.set_active(bool(prefs.get("model_autostart", True)))
        self.model_enabled_switch.connect("notify::active", self.on_model_autostart_toggled)
        model_row.append(self.model_enabled_switch)
        page.append(self.make_setting_card(
            "applications-science-symbolic", tr("مدل محلی"),
            tr("Qwen3.5 0.8B روی پردازندهٔ همین رایانه اجرا می‌شود."), model_row
        ))

        self.model_style_dropdown = Gtk.DropDown.new_from_strings([
            tr("کوتاه"), tr("متعادل"), tr("با جزئیات")
        ])
        self.model_style_dropdown.set_selected({
            "concise": 0, "balanced": 1, "detailed": 2
        }.get(prefs.get("model_style", "balanced"), 1))
        self.model_style_dropdown.connect("notify::selected", self.on_model_preferences_changed)
        page.append(self.make_setting_card(
            "text-x-generic-symbolic", tr("سبک پاسخ"),
            tr("میزان جزئیات پاسخ‌های دستیار را انتخاب کن."), self.model_style_dropdown
        ))

        self.model_language_dropdown = Gtk.DropDown.new_from_strings([
            tr("هماهنگ با زبان پیام"), tr("فارسی"), tr("انگلیسی")
        ])
        self.model_language_dropdown.set_selected({
            "auto": 0, "fa": 1, "en": 2
        }.get(prefs.get("model_language", "auto"), 0))
        self.model_language_dropdown.connect("notify::selected", self.on_model_preferences_changed)
        page.append(self.make_setting_card(
            "preferences-desktop-locale-symbolic", tr("زبان پاسخ دستیار"),
            tr("زبان پاسخ می‌تواند با زبان پیام هماهنگ شود یا ثابت بماند."), self.model_language_dropdown
        ))

        actions = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=8)
        start = Gtk.Button(label=tr("اجرای مدل اکنون"))
        start.add_css_class("primary")
        start.connect("clicked", lambda *_: self.control_model_service(True))
        actions.append(start)
        stop = Gtk.Button(label=tr("توقف مدل"))
        stop.add_css_class("nav")
        stop.connect("clicked", lambda *_: self.control_model_service(False))
        actions.append(stop)
        page.append(actions)
        page.append(self.make_action_card(
            "preferences-system-symbolic", tr("راه‌اندازی اولیه"),
            tr("زبان، ورودی‌ها و ظاهر اولیه را دوباره انتخاب کن."),
            tr("اجرای راه‌انداز اولیه"), lambda: self.launch_tool(
                ["/usr/bin/python3", "/usr/lib/nova/first-run.py", "--reconfigure"]
            )
        ))
        return page

    def on_model_autostart_toggled(self, switch, _pspec):
        prefs = load_settings()
        prefs["model_autostart"] = switch.get_active()
        save_settings(prefs)
        self.control_model_service(switch.get_active())

    def on_model_preferences_changed(self, *_args):
        style_index = self.model_style_dropdown.get_selected()
        language_index = self.model_language_dropdown.get_selected()
        prefs = load_settings()
        prefs["model_style"] = ["concise", "balanced", "detailed"][min(2, style_index)]
        prefs["model_language"] = ["auto", "fa", "en"][min(2, language_index)]
        save_settings(prefs)
        self.set_settings_status(tr("تنظیمات دستیار ذخیره شد؛ در پیام بعدی اعمال می‌شود."))

    def control_model_service(self, enabled):
        set_model_runtime(enabled)
        verb = "start" if enabled else "stop"
        try:
            subprocess.Popen(
                ["pkexec", "/bin/systemctl", verb, "nova-llm.service"],
                stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL
            )
            self.set_settings_status(
                tr("درخواست اجرای مدل ارسال شد.") if enabled
                else tr("درخواست توقف مدل ارسال شد.")
            )
        except OSError as exc:
            self.set_settings_status(tr("کنترل سرویس مدل ممکن نشد: {exc}").format(exc=exc))

'''
    assert anchor in src
    src = src.replace(anchor, ai_page + anchor, 1)

# Live-editable keyboard and mouse controls, plus a link back to the wizard.
start = src.index("    def make_input_settings(self):\n")
end = src.index("    def make_about_settings(self):\n", start)
input_page = '''    def make_input_settings(self):
        prefs = load_settings()
        page = self.settings_section(
            tr("ماوس و صفحه‌کلید"),
            tr("چیدمان زبان، جهت ماوس و سرعت اشاره‌گر را مدیریت کن.")
        )
        self.keyboard_dropdown = Gtk.DropDown.new_from_strings([
            tr("انگلیسی (آمریکا)"), tr("فارسی"), tr("انگلیسی + فارسی")
        ])
        self.keyboard_dropdown.set_selected({
            "us": 0, "ir": 1, "us,ir": 2
        }.get(prefs.get("keyboard_layout", "us,ir"), 2))
        page.append(self.make_setting_card(
            "input-keyboard-symbolic", tr("چیدمان صفحه‌کلید"),
            tr("برای تغییر سریع زبان از Alt+Shift استفاده کن."), self.keyboard_dropdown
        ))

        self.mouse_handed_dropdown = Gtk.DropDown.new_from_strings([
            tr("راست‌دست"), tr("چپ‌دست")
        ])
        self.mouse_handed_dropdown.set_selected(1 if prefs.get("mouse_left_handed") else 0)
        page.append(self.make_setting_card(
            "input-mouse-symbolic", tr("جهت ماوس"),
            tr("دکمهٔ اصلی ماوس را برای دست چپ یا راست تنظیم کن."), self.mouse_handed_dropdown
        ))

        self.mouse_speed_scale = Gtk.Scale.new_with_range(Gtk.Orientation.HORIZONTAL, -1.0, 1.0, 0.1)
        self.mouse_speed_scale.set_draw_value(True)
        self.mouse_speed_scale.set_value(float(prefs.get("mouse_speed", 0.0)))
        page.append(self.make_setting_card(
            "input-mouse-symbolic", tr("سرعت اشاره‌گر"),
            tr("مقدار منفی آرام‌تر و مقدار مثبت سریع‌تر است."), self.mouse_speed_scale
        ))

        apply_button = Gtk.Button(label=tr("ذخیره و اعمال ورودی‌ها"))
        apply_button.add_css_class("primary")
        apply_button.connect("clicked", self.save_input_preferences)
        page.append(apply_button)
        page.append(self.make_action_card(
            "preferences-desktop-keyboard-symbolic", tr("تنظیمات پیشرفته"),
            tr("تنظیمات تکرار کلید، میان‌برها و رفتار تاچ‌پد."),
            tr("باز کردن تنظیمات ورودی"), lambda: self.launch_tool(["xfce4-keyboard-settings"])
        ))
        page.append(self.make_action_card(
            "preferences-system-symbolic", tr("راه‌اندازی اولیه"),
            tr("تمام گزینه‌های اولیهٔ زبان، مدل و ظاهر را دوباره مرور کن."),
            tr("اجرای راه‌انداز اولیه"), lambda: self.launch_tool(
                ["/usr/bin/python3", "/usr/lib/nova/first-run.py", "--reconfigure"]
            )
        ))
        return page

    def save_input_preferences(self, _button):
        prefs = load_settings()
        prefs["keyboard_layout"] = ["us", "ir", "us,ir"][min(2, self.keyboard_dropdown.get_selected())]
        prefs["mouse_left_handed"] = self.mouse_handed_dropdown.get_selected() == 1
        prefs["mouse_speed"] = round(self.mouse_speed_scale.get_value(), 1)
        save_settings(prefs)
        apply_keyboard(prefs)
        apply_mouse(prefs)
        self.set_settings_status(tr("تنظیمات صفحه‌کلید و ماوس اعمال و ذخیره شد."))

'''
src = src[:start] + input_page + src[end:]
shell.write_text(src, encoding="utf-8")

# First-run UI direction and persistent locale for LightDM/X sessions.
wizard = NOVA / "first-run.py"
w = wizard.read_text(encoding="utf-8")
w = w.replace(
    '        outer.add_css_class("wizard-shell")\n',
    '        outer.add_css_class("wizard-shell")\n        outer.set_direction(Gtk.TextDirection.RTL if self.language == "fa" else Gtk.TextDirection.LTR)\n',
    1
)
w = w.replace(
    '        self.subtitle.set_text(self.t("Set up your desktop in a few simple steps."))\n',
    '        self.subtitle.set_text(self.t("Set up your desktop in a few simple steps."))\n        self.window.set_direction(Gtk.TextDirection.RTL if self.language == "fa" else Gtk.TextDirection.LTR)\n',
    1
)
old_profile = '''        profile.write_text("\\n".join(lines) + "\\n", encoding="utf-8")

        apply_keyboard(saved)
'''
new_profile = '''        profile.write_text("\\n".join(lines) + "\\n", encoding="utf-8")
        xsession = __import__("pathlib").Path.home() / ".xsessionrc"
        exports = (
            "export LANG=en_US.UTF-8\\nexport LANGUAGE=en_US:en\\n"
            if saved["language"] == "en"
            else "export LANG=fa_IR.UTF-8\\nexport LANGUAGE=fa_IR:en\\n"
        )
        xsession.write_text(exports, encoding="utf-8")

        apply_keyboard(saved)
'''
assert old_profile in w
w = w.replace(old_profile, new_profile, 1)
wizard.write_text(w, encoding="utf-8")

# User-visible installer launcher; installer only starts when explicitly selected.
installer_entry = '''[Desktop Entry]
Version=1.0
Type=Application
Name=Install Nova Linux
Name[fa]=نصب Nova Linux
Comment=Install Nova Linux to a disk you choose; this can modify the selected disk.
Comment[fa]=نصب نوا روی دیسکی که خودت انتخاب می‌کنی؛ این کار دیسک انتخاب‌شده را تغییر می‌دهد.
Exec=/usr/sbin/debian-installer-launcher
Icon=debian-installer
Terminal=false
Categories=System;
StartupNotify=true
'''
for path in [
    INC / "etc/skel/Desktop/Install-Nova-Linux.desktop",
    INC / "usr/share/applications/nova-install.desktop"
]:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(installer_entry, encoding="utf-8")
    path.chmod(0o755 if "Desktop" in str(path) else 0o644)

setup_entry = '''[Desktop Entry]
Version=1.0
Type=Application
Name=Nova First Run Setup
Name[fa]=راه‌اندازی اولیهٔ نوا
Comment=Change language, keyboard, mouse, model and appearance preferences
Exec=/usr/bin/python3 /usr/lib/nova/first-run.py --reconfigure
Icon=preferences-desktop-locale
Terminal=false
Categories=Settings;
StartupNotify=true
'''
(INC / "usr/share/applications/nova-first-run.desktop").write_text(setup_entry, encoding="utf-8")

# Include the desktop installer command explicitly.
pkg = ROOT / "distro/live-build/config/package-lists/nova-desktop.list.chroot"
p = pkg.read_text(encoding="utf-8")
for item in ["debian-installer-launcher", "xinput", "x11-xkb-utils"]:
    if item not in p.splitlines():
        p += item + "\n"
pkg.write_text(p, encoding="utf-8")

# Enable the graphical installer frontend, while keeping Live as the default.
auto = ROOT / "distro/live-build/auto/config"
a = auto.read_text(encoding="utf-8")
if "--debian-installer-gui" not in a:
    lines = a.splitlines()
    for index, line in enumerate(lines):
        if line.rstrip().endswith("live " + chr(92)):
            lines.insert(index + 1, "  --debian-installer-gui true " + chr(92))
            break
    a = "\n".join(lines) + "\n"
auto.write_text(a, encoding="utf-8")

# Fix GRUB's runtime variable expansion.
grub = ROOT / "distro/live-build/config/bootloaders/grub-pc/grub.cfg"
g = grub.read_text(encoding="utf-8")
literal = chr(92) + chr(36) + "{grub_platform}"
expanded = chr(36) + "{grub_platform}"
grub.write_text(g.replace(literal, expanded), encoding="utf-8")

# Ensure the desktop installer icon is copied into the live user's Desktop.
setup = NOVA / "desktop-setup.sh"
setup_text = setup.read_text(encoding="utf-8")
setup_text = setup_text.replace(
    "for item in Computer.desktop Nova-Settings.desktop; do",
    "for item in Computer.desktop Nova-Settings.desktop Install-Nova-Linux.desktop; do", 1
)
setup.write_text(setup_text, encoding="utf-8")

print("Settings hub now has persistent AI and input controls; installer launcher and English user session are wired.")

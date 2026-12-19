from pathlib import Path
import re

ROOT = Path("/data/workspace/nova-linux")
INC = ROOT / "config/includes.chroot"
NOVA = INC / "usr/lib/nova"

# Persist wallpaper choice and keep session locale synchronized on future logins.
prefs = NOVA / "user_settings.py"
s = prefs.read_text(encoding="utf-8")
s = s.replace('    "appearance": "auto",\n', '    "appearance": "auto",\n    "wallpaper_style": "orbit",\n', 1)
s = s.replace('''    if settings["appearance"] not in ("auto", "light", "dark"):
        settings["appearance"] = "auto"
''','''    if settings["appearance"] not in ("auto", "light", "dark"):
        settings["appearance"] = "auto"
    if settings["wallpaper_style"] not in ("orbit", "pastel"):
        settings["wallpaper_style"] = "orbit"
''',1)
if "def apply_language_environment(settings=None):" not in s:
    anchor = "def save_settings(settings):\n"
    method = '''def apply_language_environment(settings=None):
    settings = settings or load_settings()
    language = settings.get("language", "fa")
    lang, language_list = (
        ("en_US.UTF-8", "en_US:en") if language == "en"
        else ("fa_IR.UTF-8", "fa_IR:en")
    )
    for filename in (".profile", ".xsessionrc"):
        path = Path.home() / filename
        try:
            lines = path.read_text(encoding="utf-8").splitlines() if path.exists() else []
            lines = [line for line in lines if not line.startswith(("export LANG=", "export LANGUAGE="))]
            lines.extend(["# Nova language preference", f"export LANG={lang}", f"export LANGUAGE={language_list}"])
            path.write_text("\\\\n".join(lines) + "\\\\n", encoding="utf-8")
        except OSError:
            pass


'''
    s = s.replace(anchor, method + anchor, 1)
s = s.replace('''    set_model_runtime(bool(current["model_autostart"]))
    return current
''','''    set_model_runtime(bool(current["model_autostart"]))
    apply_language_environment(current)
    return current
''',1)
prefs.write_text(s, encoding="utf-8")

# Wallpaper style follows the persistent user preference, while day/night
# continues to select the matching orbital image.
appearance = NOVA / "appearance.py"
a = appearance.read_text(encoding="utf-8")
a = a.replace("import datetime\n", "import datetime\nimport json\n", 1)
a = a.replace('NIGHT_WALL = "/usr/share/backgrounds/nova/nova-wallpaper-night.svg"\n',
              'NIGHT_WALL = "/usr/share/backgrounds/nova/nova-wallpaper-night.svg"\nPASTEL_WALL = "/usr/share/backgrounds/nova/nova-wallpaper.svg"\n', 1)
a = a.replace('''    wallpaper = NIGHT_WALL if dark else DAY_WALL
''','''    try:
        prefs = json.loads((Path.home() / ".config/nova/settings.json").read_text(encoding="utf-8"))
    except (OSError, ValueError, TypeError):
        prefs = {}
    wallpaper_style = prefs.get("wallpaper_style", "orbit")
    wallpaper = PASTEL_WALL if wallpaper_style == "pastel" else (NIGHT_WALL if dark else DAY_WALL)
''',1)
appearance.write_text(a, encoding="utf-8")

# Add the wallpaper style selector to the First Run appearance step.
wizard = NOVA / "first-run.py"
w = wizard.read_text(encoding="utf-8")
w = w.replace('''    "Appearance": "ظاهر محیط",
''','''    "Appearance": "ظاهر محیط",
    "Wallpaper style": "سبک پس‌زمینه",
    "Nova Orbital": "مداری Nova",
    "Pastel": "پاستلی",
    "Choose a wallpaper style for your desktop.": "سبک پس‌زمینهٔ دسکتاپ را انتخاب کن.",
''',1)
w = w.replace('''        box.append(self.card(appearance))
        motion_box = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=10)
''','''        box.append(self.card(appearance))
        wallpaper_values = [self.t("Nova Orbital"), self.t("Pastel")]
        wallpaper_index = 1 if self.settings.get("wallpaper_style") == "pastel" else 0
        wallpaper, self.wallpaper_dropdown = self.labelled_dropdown(
            "Wallpaper style", wallpaper_values, wallpaper_index
        )
        box.append(self.card(wallpaper))
        motion_box = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=10)
''',1)
w = w.replace('''            self.settings["appearance"] = ["auto", "light", "dark"][self.appearance_dropdown.get_selected()]
            self.settings["animations"] = self.motion_switch.get_active()
''','''            self.settings["appearance"] = ["auto", "light", "dark"][self.appearance_dropdown.get_selected()]
            self.settings["wallpaper_style"] = ["orbit", "pastel"][min(1, self.wallpaper_dropdown.get_selected())]
            self.settings["animations"] = self.motion_switch.get_active()
''',1)
wizard.write_text(w, encoding="utf-8")

# Add wallpaper selection to the live Settings hub and a language selector
# to the input/language category.
shell = NOVA / "shell.py"
src = shell.read_text(encoding="utf-8")
if "from user_settings import load_settings" in src and "apply_language_environment" not in src:
    src = src.replace(
        "from user_settings import load_settings, save_settings, apply_keyboard, apply_mouse, set_model_runtime",
        "from user_settings import load_settings, save_settings, apply_keyboard, apply_mouse, set_model_runtime, apply_language_environment",
        1
    )

needle = '''        page.append(self.make_setting_card(
            "preferences-desktop-theme-symbolic", tr('حالت ظاهری'),
'''
# Insert wallpaper control before smooth motion card.
anchor = '''        motion = Gtk.Switch()
        motion.set_valign(Gtk.Align.CENTER)
'''
wallpaper_ui = '''        prefs = load_settings()
        self.wallpaper_style_dropdown = Gtk.DropDown.new_from_strings([
            tr("Nova Orbital"), tr("Pastel")
        ])
        self.wallpaper_style_dropdown.set_selected(1 if prefs.get("wallpaper_style") == "pastel" else 0)
        self.wallpaper_style_dropdown.connect("notify::selected", self.on_wallpaper_style_changed)
        page.append(self.make_setting_card(
            "preferences-desktop-wallpaper-symbolic", tr("سبک پس‌زمینه"),
            tr("بین پس‌زمینهٔ مداری Nova و ترکیب رنگ پاستلی انتخاب کن."),
            self.wallpaper_style_dropdown
        ))
'''
assert anchor in src
src = src.replace(anchor, wallpaper_ui + anchor, 1)

# Insert language control at the top of the keyboard/mouse settings category.
anchor = '''        self.keyboard_dropdown = Gtk.DropDown.new_from_strings([
            tr("انگلیسی (آمریکا)"), tr("فارسی"), tr("انگلیسی + فارسی")
        ])
'''
language_ui = '''        self.ui_language_dropdown = Gtk.DropDown.new_from_strings([
            tr("فارسی"), tr("English")
        ])
        self.ui_language_dropdown.set_selected(1 if prefs.get("language") == "en" else 0)
        page.append(self.make_setting_card(
            "preferences-desktop-locale-symbolic", tr("زبان محیط"),
            tr("زبان منوها و برنامه‌های Nova در ورود بعدی تغییر می‌کند."),
            self.ui_language_dropdown
        ))
'''
assert anchor in src
src = src.replace(anchor, language_ui + anchor, 1)

src = src.replace(
    '''        prefs["keyboard_layout"] = ["us", "ir", "us,ir"][min(2, self.keyboard_dropdown.get_selected())]
        prefs["mouse_left_handed"]''',
    '''        prefs["language"] = "en" if self.ui_language_dropdown.get_selected() == 1 else "fa"
        prefs["keyboard_layout"] = ["us", "ir", "us,ir"][min(2, self.keyboard_dropdown.get_selected())]
        prefs["mouse_left_handed"]''',
    1
)
src = src.replace(
    '''        save_settings(prefs)
        apply_keyboard(prefs)
        apply_mouse(prefs)
        self.set_settings_status(tr("تنظیمات صفحه‌کلید و ماوس اعمال و ذخیره شد."))
''',
    '''        save_settings(prefs)
        apply_language_environment(prefs)
        apply_keyboard(prefs)
        apply_mouse(prefs)
        self.set_settings_status(tr("تنظیمات صفحه‌کلید و ماوس ذخیره شد؛ زبان در ورود بعدی کامل اعمال می‌شود."))
''',
    1
)
if "def on_wallpaper_style_changed(self" not in src:
    anchor = "    def on_motion_toggled(self, switch, _pspec):\n"
    handler = '''    def on_wallpaper_style_changed(self, dropdown, _pspec):
        prefs = load_settings()
        prefs["wallpaper_style"] = "pastel" if dropdown.get_selected() == 1 else "orbit"
        save_settings(prefs)
        try:
            from appearance import apply_mode
            apply_mode(prefs.get("appearance", "auto"))
        except Exception:
            pass
        self.set_settings_status(tr("پس‌زمینه به‌روزرسانی شد."))

'''
    assert anchor in src
    src = src.replace(anchor, handler + anchor, 1)
shell.write_text(src, encoding="utf-8")

# English translations for the added personalization controls.
i18n = NOVA / "i18n.py"
t = i18n.read_text(encoding="utf-8")
extra = '''ENGLISH.update({
    "زبان محیط": "Desktop language",
    "زبان منوها و برنامه‌های Nova در ورود بعدی تغییر می‌کند.": "Nova menus and applications will use this language at the next sign-in.",
    "سبک پس‌زمینه": "Wallpaper style",
    "بین پس‌زمینهٔ مداری Nova و ترکیب رنگ پاستلی انتخاب کن.": "Choose the Nova orbital wallpaper or the pastel color design.",
    "Nova Orbital": "Nova Orbital",
    "Pastel": "Pastel",
    "مداری Nova": "Nova Orbital",
    "پاستلی": "Pastel",
    "پس‌زمینه به‌روزرسانی شد.": "Wallpaper updated.",
    "تنظیمات صفحه‌کلید و ماوس ذخیره شد؛ زبان در ورود بعدی کامل اعمال می‌شود.": "Keyboard and mouse settings saved; the language is fully applied at next sign-in.",
})
'''
t = t.replace("ENGLISH_NORMALIZED =", extra + "\nENGLISH_NORMALIZED =", 1)
i18n.write_text(t, encoding="utf-8")

print("Wallpaper and language preferences added to first-run and Settings.")

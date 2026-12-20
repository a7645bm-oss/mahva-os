#!/usr/bin/python3
"""Bilingual MAHVA OS first-run setup wizard."""
import argparse
import subprocess
import gi
gi.require_version("Gtk", "4.0")
from gi.repository import Gtk, Gdk, GLib

from user_settings import DEFAULTS, load_settings, save_settings, apply_keyboard, apply_mouse

FA = {
    "Welcome to MAHVA": "به MAHVA OS خوش آمدید",
    "Set up your desktop in a few simple steps.": "محیط دسکتاپ را در چند مرحلهٔ ساده تنظیم کنید.",
    "Language": "زبان",
    "Choose the language for MAHVA and the desktop session.": "زبان MAHVA OS و نشست دسکتاپ را انتخاب کنید.",
    "Persian (فارسی)": "فارسی (Persian)",
    "English": "انگلیسی (English)",
    "Keyboard and mouse": "صفحه‌کلید و ماوس",
    "Choose your keyboard layout and pointer preferences.": "چیدمان صفحه‌کلید و تنظیمات اشاره‌گر را انتخاب کنید.",
    "Keyboard layout": "چیدمان صفحه‌کلید",
    "English (US)": "انگلیسی (آمریکا)",
    "Persian": "فارسی",
    "English + Persian (Alt+Shift)": "انگلیسی + فارسی (Alt+Shift)",
    "Mouse handedness": "جهت ماوس",
    "Right-handed": "راست‌دست",
    "Left-handed": "چپ‌دست",
    "Pointer speed": "سرعت اشاره‌گر",
    "Assistant": "دستیار هوشمند",
    "Choose how the local AI model behaves on this computer.": "نحوهٔ کار مدل هوش مصنوعی محلی را انتخاب کنید.",
    "Start the local model automatically": "اجرای خودکار مدل محلی",
    "The model runs on this computer. Turning this off saves memory until you start it manually.": "مدل روی همین دستگاه اجرا می‌شود. خاموش‌کردن این گزینه تا زمان اجرای دستی، حافظه را آزاد نگه می‌دارد.",
    "Response style": "سبک پاسخ‌گویی",
    "Concise": "کوتاه",
    "Balanced": "متعادل",
    "Detailed": "با جزئیات",
    "Response language": "زبان پاسخ",
    "Follow my message": "هماهنگ با زبان پیام",
    "Appearance": "ظاهر محیط",
    "Wallpaper style": "سبک پس‌زمینه",
    "MAHVA Orbital": "مداری MAHVA",
    "Pastel": "پاستلی",
    "Choose a wallpaper style for your desktop.": "سبک پس‌زمینهٔ دسکتاپ را انتخاب کن.",
    "Choose a look that suits you. You can change it later in Settings.": "ظاهر دلخواهتان را انتخاب کنید. بعداً از تنظیمات هم قابل تغییر است.",
    "Light": "روشن",
    "Dark": "تیره",
    "Automatic (day/night)": "خودکار (روز/شب)",
    "Smooth animations": "انیمیشن‌های نرم",
    "Use subtle transitions and animated notices. Turn them off to reduce motion.": "از جابه‌جایی‌های نرم و اعلان‌های متحرک استفاده شود. برای کاهش حرکت خاموش کنید.",
    "Back": "بازگشت",
    "Next": "بعدی",
    "Finish setup": "پایان تنظیمات",
    "Settings saved": "تنظیمات ذخیره شد",
    "Your preferences are saved. The language is fully applied at the next sign-in; keyboard, mouse and appearance settings are applied now.": "تنظیمات ذخیره شد. زبان کامل در ورود بعدی اعمال می‌شود؛ تنظیمات صفحه‌کلید، ماوس و ظاهر همین حالا اعمال شده‌اند.",
    "MAHVA Setup": "راه‌اندازی نوا",
    "Step": "مرحله",
}
EN = {key: key for key in FA}
EN.update({
    "Persian (فارسی)": "Persian (فارسی)",
    "English": "English",
    "Persian": "Persian",
    "Right-handed": "Right-handed",
    "Left-handed": "Left-handed",
    "Concise": "Concise",
    "Balanced": "Balanced",
    "Detailed": "Detailed",
    "Follow my message": "Follow my message",
    "Light": "Light",
    "Dark": "Dark",
    "Automatic (day/night)": "Automatic (day/night)",
})

class MAHVAFirstRun(Gtk.Application):
    def __init__(self, reconfigure=False):
        super().__init__(application_id="org.mahva.os.Setup")
        self.reconfigure = reconfigure
        self.settings = load_settings()
        self.language = self.settings.get("language", "fa")
        self.index = 0
        self.pages = []
        self.connect("activate", self.on_activate)

    def t(self, value):
        return value if self.language == "en" else FA.get(value, value)

    def on_activate(self, _app):
        if self.settings.get("setup_complete") and not self.reconfigure:
            self.quit()
            return
        self.provider = Gtk.CssProvider()
        self.provider.load_from_data(b"""
        window { background: #f3f8fb; color: #23384b; }
        .wizard-shell { background: #ffffff; border: 1px solid #e1edf2; border-radius: 24px; padding: 26px; }
        .wizard-title { color: #315a65; font-size: 24px; font-weight: 800; }
        .wizard-sub { color: #748a98; font-size: 13px; }
        .wizard-card { background: #f4f9fc; border: 1px solid #e3edf2; border-radius: 17px; padding: 14px; }
        .wizard-step { color: #4a8990; font-size: 12px; font-weight: 700; }
        button { border-radius: 12px; padding: 9px 16px; }
        button.suggested-action { background: #dcedff; color: #245177; }
        button.flat { background: transparent; color: #526e7f; }
        """)
        Gtk.StyleContext.add_provider_for_display(
            Gdk.Display.get_default(), self.provider,
            Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION
        )
        self.window = Gtk.ApplicationWindow(application=self, title="MAHVA Setup")
        self.window.set_default_size(740, 590)
        self.window.set_resizable(False)
        self.window.connect("close-request", lambda *_: False)
        outer = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=14)
        self.outer = outer
        outer.set_margin_top(20)
        outer.set_margin_bottom(20)
        outer.set_margin_start(20)
        outer.set_margin_end(20)
        outer.add_css_class("wizard-shell")
        outer.set_direction(Gtk.TextDirection.RTL if self.language == "fa" else Gtk.TextDirection.LTR)
        self.window.set_child(outer)

        header = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=10)
        brand = Gtk.Label(label="MAHVA")
        brand.add_css_class("wizard-title")
        header.append(brand)
        header_spacer = Gtk.Box()
        header_spacer.set_hexpand(True)
        header.append(header_spacer)
        self.step_label = Gtk.Label(label="")
        self.step_label.add_css_class("wizard-step")
        header.append(self.step_label)
        outer.append(header)

        self.title = Gtk.Label(label="")
        self.title.add_css_class("wizard-title")
        self.title.set_halign(Gtk.Align.START)
        outer.append(self.title)
        self.subtitle = Gtk.Label(label="")
        self.subtitle.add_css_class("wizard-sub")
        self.subtitle.set_halign(Gtk.Align.START)
        self.subtitle.set_wrap(True)
        outer.append(self.subtitle)

        self.stack = Gtk.Stack()
        self.stack.set_transition_type(Gtk.StackTransitionType.SLIDE_LEFT_RIGHT)
        self.stack.set_transition_duration(180)
        self.stack.set_vexpand(True)
        outer.append(self.stack)

        footer = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=8)
        self.back_button = Gtk.Button(label="")
        self.back_button.add_css_class("flat")
        self.back_button.connect("clicked", self.previous_step)
        footer.append(self.back_button)
        spacer = Gtk.Box()
        spacer.set_hexpand(True)
        footer.append(spacer)
        self.next_button = Gtk.Button(label="")
        self.next_button.add_css_class("suggested-action")
        self.next_button.connect("clicked", self.next_step)
        footer.append(self.next_button)
        outer.append(footer)

        self.build_pages()
        self.show_step(0)
        self.window.present()

    def build_pages(self):
        self.pages = [
            self.language_page(),
            self.input_page(),
            self.assistant_page(),
            self.appearance_page(),
        ]
        direction = Gtk.TextDirection.RTL if self.language == "fa" else Gtk.TextDirection.LTR
        self.stack.set_direction(direction)
        for index, page in enumerate(self.pages):
            page.set_direction(direction)
            self.stack.add_named(page, str(index))

    def card(self, child):
        box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=10)
        box.add_css_class("wizard-card")
        box.append(child)
        return box

    def labelled_dropdown(self, label_text, values, selected=0):
        box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=6)
        label = Gtk.Label(label=self.t(label_text))
        label.set_halign(Gtk.Align.START)
        label.add_css_class("wizard-sub")
        box.append(label)
        dropdown = Gtk.DropDown.new_from_strings(values)
        dropdown.set_selected(selected)
        box.append(dropdown)
        return box, dropdown

    def language_page(self):
        box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=18)
        title = Gtk.Label(label=self.t("Choose the language for MAHVA and the desktop session."))
        title.add_css_class("wizard-sub")
        title.set_halign(Gtk.Align.START)
        box.append(title)
        values = ["فارسی (Persian)", "English"]
        self.language_dropdown = Gtk.DropDown.new_from_strings(values)
        self.language_dropdown.set_selected(1 if self.language == "en" else 0)
        box.append(self.card(self.language_dropdown))
        self.language_dropdown.connect("notify::selected", self.on_language_changed)
        note = Gtk.Label(label="You can change this later in MAHVA OS Settings.")
        note.add_css_class("wizard-sub")
        note.set_halign(Gtk.Align.START)
        box.append(note)
        return box

    def on_language_changed(self, dropdown, _pspec):
        self.language = "en" if dropdown.get_selected() == 1 else "fa"
        current_index = self.index
        for child in list(self.pages):
            self.stack.remove(child)
        self.build_pages()
        self.show_step(current_index)

    def previous_step(self, _button):
        self.collect_current()
        self.show_step(self.index - 1)

    def input_page(self):
        box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=13)
        keyboard_values = [
            self.t("English (US)"),
            self.t("Persian"),
            self.t("English + Persian (Alt+Shift)"),
        ]
        keyboard, self.keyboard_dropdown = self.labelled_dropdown(
            "Keyboard layout", keyboard_values,
            {"us": 0, "ir": 1, "us,ir": 2}.get(self.settings.get("keyboard_layout"), 2)
        )
        box.append(self.card(keyboard))
        hand_values = [self.t("Right-handed"), self.t("Left-handed")]
        handed, self.handed_dropdown = self.labelled_dropdown(
            "Mouse handedness", hand_values,
            1 if self.settings.get("mouse_left_handed") else 0
        )
        box.append(self.card(handed))
        speed_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=7)
        speed_label = Gtk.Label(label=self.t("Pointer speed"))
        speed_label.set_halign(Gtk.Align.START)
        speed_label.add_css_class("wizard-sub")
        speed_box.append(speed_label)
        self.speed_scale = Gtk.Scale.new_with_range(Gtk.Orientation.HORIZONTAL, -1.0, 1.0, 0.1)
        self.speed_scale.set_draw_value(True)
        self.speed_scale.set_value(float(self.settings.get("mouse_speed", 0.0)))
        speed_box.append(self.speed_scale)
        box.append(self.card(speed_box))
        return box

    def assistant_page(self):
        box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=13)
        model_box = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=10)
        model_text = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=3)
        title = Gtk.Label(label=self.t("Start the local model automatically"))
        title.set_halign(Gtk.Align.START)
        title.add_css_class("wizard-sub")
        model_text.append(title)
        desc = Gtk.Label(label=self.t("The model runs on this computer. Turning this off saves memory until you start it manually."))
        desc.set_wrap(True)
        desc.set_halign(Gtk.Align.START)
        desc.add_css_class("wizard-sub")
        model_text.append(desc)
        model_text.set_hexpand(True)
        model_box.append(model_text)
        self.model_switch = Gtk.Switch()
        self.model_switch.set_valign(Gtk.Align.CENTER)
        self.model_switch.set_active(bool(self.settings.get("model_autostart", False)))
        model_box.append(self.model_switch)
        box.append(self.card(model_box))

        style_values = [self.t("Concise"), self.t("Balanced"), self.t("Detailed")]
        style_index = {"concise": 0, "balanced": 1, "detailed": 2}.get(self.settings.get("model_style"), 1)
        style, self.style_dropdown = self.labelled_dropdown("Response style", style_values, style_index)
        box.append(self.card(style))

        language_values = [
            self.t("Follow my message"),
            self.t("Persian"),
            self.t("English"),
        ]
        language_index = {"auto": 0, "fa": 1, "en": 2}.get(self.settings.get("model_language"), 0)
        reply, self.reply_language_dropdown = self.labelled_dropdown("Response language", language_values, language_index)
        box.append(self.card(reply))
        return box

    def appearance_page(self):
        box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=13)
        themes = [self.t("Automatic (day/night)"), self.t("Light"), self.t("Dark")]
        theme_index = {"auto": 0, "light": 1, "dark": 2}.get(self.settings.get("appearance"), 0)
        appearance, self.appearance_dropdown = self.labelled_dropdown("Appearance", themes, theme_index)
        box.append(self.card(appearance))
        wallpaper_values = [self.t("MAHVA Orbital"), self.t("Pastel")]
        wallpaper_index = 1 if self.settings.get("wallpaper_style") == "pastel" else 0
        wallpaper, self.wallpaper_dropdown = self.labelled_dropdown(
            "Wallpaper style", wallpaper_values, wallpaper_index
        )
        box.append(self.card(wallpaper))
        motion_box = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=10)
        motion_text = Gtk.Label(label=self.t("Use subtle transitions and animated notices. Turn them off to reduce motion."))
        motion_text.set_wrap(True)
        motion_text.set_halign(Gtk.Align.START)
        motion_text.add_css_class("wizard-sub")
        motion_text.set_hexpand(True)
        motion_box.append(motion_text)
        self.motion_switch = Gtk.Switch()
        self.motion_switch.set_valign(Gtk.Align.CENTER)
        self.motion_switch.set_active(bool(self.settings.get("animations", True)))
        motion_box.append(self.motion_switch)
        box.append(self.card(motion_box))
        return box

    def update_header(self):
        self.title.set_text(self.t("Welcome to MAHVA"))
        self.subtitle.set_text(self.t("Set up your desktop in a few simple steps."))
        direction = Gtk.TextDirection.RTL if self.language == "fa" else Gtk.TextDirection.LTR
        self.window.set_direction(direction)
        if hasattr(self, "outer"):
            self.outer.set_direction(direction)
        self.back_button.set_label(self.t("Back"))
        self.next_button.set_label(self.t("Finish setup") if self.index == 3 else self.t("Next"))
        self.step_label.set_text(f"{self.t('Step')} {self.index + 1} / 4")

    def show_step(self, index):
        self.index = max(0, min(3, index))
        self.stack.set_visible_child_name(str(self.index))
        self.back_button.set_sensitive(self.index > 0)
        self.update_header()

    def next_step(self, _button):
        if self.index < 3:
            self.collect_current()
            self.show_step(self.index + 1)
            return
        self.collect_current()
        self.finish()

    def collect_current(self):
        if self.index == 0:
            self.settings["language"] = self.language
        elif self.index == 1:
            self.settings["keyboard_layout"] = ["us", "ir", "us,ir"][self.keyboard_dropdown.get_selected()]
            self.settings["mouse_left_handed"] = self.handed_dropdown.get_selected() == 1
            self.settings["mouse_speed"] = round(self.speed_scale.get_value(), 1)
        elif self.index == 2:
            self.settings["model_autostart"] = self.model_switch.get_active()
            self.settings["model_style"] = ["concise", "balanced", "detailed"][self.style_dropdown.get_selected()]
            self.settings["model_language"] = ["auto", "fa", "en"][self.reply_language_dropdown.get_selected()]
        elif self.index == 3:
            self.settings["appearance"] = ["auto", "light", "dark"][self.appearance_dropdown.get_selected()]
            self.settings["wallpaper_style"] = ["orbit", "pastel"][min(1, self.wallpaper_dropdown.get_selected())]
            self.settings["animations"] = self.motion_switch.get_active()

    def finish(self):
        self.settings["setup_complete"] = True
        saved = save_settings(self.settings)
        try:
            subprocess.Popen(
                ["pkexec", "/bin/systemctl",
                 "start" if saved["model_autostart"] else "stop",
                 "nova-llm.service"],
                stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL
            )
        except OSError:
            pass
        profile = __import__("pathlib").Path.home() / ".profile"
        lines = []
        if profile.exists():
            lines = profile.read_text(encoding="utf-8").splitlines()
        lines = [line for line in lines if not line.startswith(("export LANG=", "export LANGUAGE="))]
        if saved["language"] == "en":
            lines += ["# MAHVA language preference", "export LANG=en_US.UTF-8", "export LANGUAGE=en_US:en"]
        else:
            lines += ["# MAHVA language preference", "export LANG=fa_IR.UTF-8", "export LANGUAGE=fa_IR:en"]
        profile.write_text("\n".join(lines) + "\n", encoding="utf-8")
        xsession = __import__("pathlib").Path.home() / ".xsessionrc"
        exports = (
            "export LANG=en_US.UTF-8\nexport LANGUAGE=en_US:en\n"
            if saved["language"] == "en"
            else "export LANG=fa_IR.UTF-8\nexport LANGUAGE=fa_IR:en\n"
        )
        xsession.write_text(exports, encoding="utf-8")

        apply_keyboard(saved)
        apply_mouse(saved)
        try:
            from appearance import apply_mode
            apply_mode(saved["appearance"])
        except Exception:
            pass
        self.window.set_child(None)
        done = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=15)
        done.set_margin_top(80)
        done.set_margin_start(40)
        done.set_margin_end(40)
        heading = Gtk.Label(label=self.t("Settings saved"))
        heading.add_css_class("wizard-title")
        done.append(heading)
        note = Gtk.Label(label=self.t("Your preferences are saved. The language is fully applied at the next sign-in; keyboard, mouse and appearance settings are applied now."))
        note.set_wrap(True)
        note.add_css_class("wizard-sub")
        done.append(note)
        self.window.set_child(done)
        GLib.timeout_add_seconds(4, lambda: (self.quit(), GLib.SOURCE_REMOVE)[1])

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--reconfigure", action="store_true")
    args = parser.parse_args()
    MAHVAFirstRun(reconfigure=args.reconfigure).run([])

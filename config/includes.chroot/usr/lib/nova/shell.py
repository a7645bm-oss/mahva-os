#!/usr/bin/python3
"""MAHVA desktop shell: pastel chat UI, top launcher orb, animated top notice."""
import json
import re
import subprocess
import sys
import threading
import urllib.request
from urllib.error import URLError
import gi

gi.require_version("Gtk", "4.0")
from gi.repository import Gtk, Gdk, GLib
from i18n import tr, is_rtl
from user_settings import load_settings, save_settings, apply_keyboard, apply_mouse, set_model_runtime, apply_language_environment
from appearance import read_mode, apply_mode, is_dark

AGENT_URL = "http://127.0.0.1:8765"
CSS = b"""
window { background: #f3f8fb; color: #233446; }
window.nova-main { background: #f3f8fb; }
window.launcher-window, window.notice-window { background: transparent; box-shadow: none; }
button { border-radius: 13px; padding: 8px 12px; font-weight: 600; }
button.nav { background: #f5f9fc; color: #456171; border: 1px solid #e3edf3; }
button.nav:hover { background: #e7f3f8; color: #254c5d; }
button.primary { background: #dcedff; color: #244e78; border: 1px solid #cfe4fb; }
button.pink { background: #ffe5ef; color: #75475e; border: 1px solid #f5d2e0; }
button.orb { background: linear-gradient(135deg, #d9f5e6, #d9eaff 58%, #ffe1ed);
             color: #456b72; border: 2px solid rgba(255,255,255,.95); border-radius: 999px;
             font-size: 19px; padding: 1px; min-width: 42px; min-height: 42px; }
button.orb:hover { background: #d0f0e2; }
.title { font-size: 25px; font-weight: 800; color: #315a60; }
.subtitle { color: #728998; font-size: 13px; }
.card { background: #ffffff; border: 1px solid #e0eaf0; border-radius: 20px; padding: 16px; }
.sidebar { background: #edf5f2; border: 1px solid #dfece7; border-radius: 22px; padding: 14px; }
.chat-user { background: #e0efff; border: 1px solid #cfe3f8; border-radius: 18px; padding: 13px; color: #234b70; }
.chat-ai { background: #e3f5e9; border: 1px solid #d2eadb; border-radius: 18px; padding: 13px; color: #315c4d; }
.chat-notice { background: #fff0f5; border: 1px solid #f6dce7; border-radius: 18px; padding: 13px; color: #704b60; }
entry { background: #ffffff; border: 1px solid #dbe7ee; border-radius: 16px; padding: 12px; color: #233449; }
scrolledwindow { background: transparent; }
.notice-pill { background: linear-gradient(120deg, #e1f6e8, #e0efff 60%, #ffe5ef);
               border: 1px solid #d7e9ed; border-radius: 32px; padding: 12px 18px; }
.notice-text { color: #36546a; font-size: 14px; font-weight: 600; }
.dim { color: #77909b; }
.status-good { color: #3a8b68; font-weight: 700; }
.settings-card { background: #ffffff; border: 1px solid #e1eaf0; border-radius: 19px; padding: 15px; }
.settings-heading { color: #315967; font-size: 15px; font-weight: 800; }
.settings-description { color: #7a909d; font-size: 12px; }
.settings-icon { color: #397078; background: #e8f4f3; border-radius: 12px; padding: 9px; }
.settings-nav { background: #edf5f5; border: 1px solid #e0eceb; border-radius: 18px; padding: 9px; }
.settings-nav-button { min-height: 43px; border-radius: 12px; background: transparent; color: #55707b; border: 1px solid transparent; }
.settings-nav-button:hover { background: #e3f0f3; }
.settings-nav-button.active { background: #dcecf4; color: #2e617d; border: 1px solid #cfE3ee; }
.settings-content { background: #ffffff; border: 1px solid #e2ebf0; border-radius: 20px; padding: 17px; }
.settings-page-title { font-size: 19px; font-weight: 800; color: #365c68; }
.settings-action { background: #f7fafc; border: 1px solid #e5edf1; border-radius: 15px; }
.settings-action:hover { background: #edf6fc; border-color: #d6e8f5; }
.context-action { background: transparent; border: 0; border-radius: 10px; }
.context-action:hover { background: #eaf4fb; }
switch { min-width: 48px; }
scale trough { background: #e2edf2; border-radius: 99px; min-height: 6px; }
scale highlight { background: #83b9aa; border-radius: 99px; }
scale slider { background: #ffffff; border: 1px solid #bdd4d6; min-width: 18px; min-height: 18px; }
popover contents { background: #ffffff; border: 1px solid #e1eaf0; border-radius: 16px; padding: 7px; }
"""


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

STYLE_PROVIDER = None

def apply_css(dark=False):
    global STYLE_PROVIDER
    if STYLE_PROVIDER is None:
        STYLE_PROVIDER = Gtk.CssProvider()
        Gtk.StyleContext.add_provider_for_display(
            Gdk.Display.get_default(), STYLE_PROVIDER,
            Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION
        )
    STYLE_PROVIDER.load_from_data(CSS + (DARK_CSS if dark else b""))

def screen_geometry():
    try:
        out = subprocess.check_output(["xrandr", "--current"], text=True, timeout=1)
        match = re.search(r"current\s+(\d+)\s+x\s+(\d+)", out)
        if match:
            return int(match.group(1)), int(match.group(2))
    except Exception:
        pass
    display = Gdk.Display.get_default()
    monitors = display.get_monitors()
    if monitors.get_n_items():
        rect = monitors.get_item(0).get_geometry()
        return rect.width, rect.height
    return 1280, 800

def move_x11_window(title, x, y, width=-1, height=-1):
    try:
        rows = subprocess.check_output(["wmctrl", "-lG"], text=True, timeout=1).splitlines()
        for row in rows:
            parts = row.split(maxsplit=7)
            if len(parts) == 8 and title in parts[7]:
                wid = parts[0]
                subprocess.run(["wmctrl", "-ir", wid, "-b",
                                "add,above,sticky,skip_taskbar,skip_pager"],
                               stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=1)
                subprocess.run(["wmctrl", "-ir", wid, "-e",
                                f"0,{x},{y},{width},{height}"],
                               stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=1)
                return True
    except Exception:
        pass
    return False

class MAHVAShell(Gtk.Application):
    def __init__(self, initial_page=None):
        self.initial_page = initial_page
        app_id = "org.nova.linux.Settings" if initial_page else "org.nova.linux.Shell"
        super().__init__(application_id=app_id)
        self.connect("activate", self.on_activate)
        self.history = []
        self.main_window = None
        self.launcher = None
        self.notice_window = None
        self.notice_label = None
        self._notice_timer = None
        self._busy = False
        self.status_label = None
        self.settings_widgets = {}
        self.settings_status = None
        self._updating_settings = False
        self._launcher_revealed = False
        self._notice_animation = None
        self.user_preferences = load_settings()
        self.motion_enabled = bool(self.user_preferences.get("animations", True))
        self.settings_nav_buttons = {}
        self.theme_mode = read_mode()
        self.dark_mode = is_dark(self.theme_mode)
        self._auto_theme_timer_started = False

    def on_activate(self, _app):
        if self.initial_page:
            apply_css(self.dark_mode)
            self.apply_saved_appearance()
            self.start_auto_theme_timer()
            self.make_notice()
            self.build_main()
            self.show_page(self.initial_page)
            self.initial_page = None
            GLib.timeout_add_seconds(8, self.refresh_health)
            GLib.timeout_add_seconds(10, self.refresh_user_preferences)
            self.refresh_health()
            return
        if self.launcher:
            self.launcher.present()
            return
        apply_css(self.dark_mode)
        self.apply_saved_appearance()
        self.start_auto_theme_timer()
        self.make_launcher()
        self.make_notice()
        GLib.timeout_add_seconds(8, self.refresh_health)
        GLib.timeout_add_seconds(10, self.refresh_user_preferences)
        self.refresh_health()

    def make_launcher(self):
        self.launcher = Gtk.ApplicationWindow(application=self, title="MAHVA Launcher")
        self.launcher.add_css_class("launcher-window")
        if self.dark_mode: self.launcher.add_css_class("dark-mode")
        self.launcher.set_decorated(False)
        self.launcher.set_resizable(False)
        self.launcher.set_default_size(44, 44)
        self.launcher.set_hide_on_close(True)
        button = Gtk.Button(label="✦")
        button.add_css_class("orb")
        button.set_tooltip_text(tr('برای نمایش MAHVA، نشانگر را به لبهٔ بالای صفحه ببر'))
        button.connect("clicked", lambda *_: self.open_main())
        right_click = Gtk.GestureClick()
        right_click.set_button(3)
        right_click.connect(
            "pressed",
            lambda gesture, count, x, y: self.show_launcher_context(button, x, y)
        )
        button.add_controller(right_click)
        self.launcher.set_child(button)
        self.launcher.present()
        self.launcher.set_opacity(0.0)
        GLib.timeout_add(700, self.hide_launcher_taskbar)
        GLib.timeout_add(250, self.position_launcher)

    def show_launcher_context(self, anchor, x, y):
        popover = Gtk.Popover()
        popover.set_has_arrow(False)
        popover.add_css_class("context-menu")
        box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=3)
        actions = [
            (tr('باز کردن دستیار MAHVA'), self.open_main),
            (tr('تنظیمات دستگاه'), lambda: self.open_main_and_page("settings")),
            (tr('وضعیت سیستم'), lambda: self.open_main_and_page("system")),
        ]
        for label, callback in actions:
            item = Gtk.Button(label=label)
            item.add_css_class("context-action")
            item.connect("clicked", lambda _button, cb=callback: (cb(), popover.popdown()))
            box.append(item)
        popover.set_child(box)
        popover.set_parent(anchor)
        self._launcher_popover = popover
        popover.popup()

    def open_main_and_page(self, page):
        self.open_main()
        self.show_page(page)

    def hide_launcher_taskbar(self):
        # Apply the X11 EWMH flags after the window manager has mapped the
        # transparent launcher, so it stays out of the taskbar and pager.
        try:
            subprocess.run(
                ["wmctrl", "-r", "MAHVA Launcher", "-b", "add,skip_taskbar,skip_pager"],
                capture_output=True, text=True, timeout=1, check=False
            )
        except Exception:
            pass
        width, _height = screen_geometry()
        move_x11_window("MAHVA Launcher", max(4, (width - 44) // 2), 5, 44, 44)
        return GLib.SOURCE_REMOVE

    def position_launcher(self):
        if not self.launcher:
            return GLib.SOURCE_REMOVE
        reveal = False
        try:
            output = subprocess.check_output(
                ["xdotool", "getmouselocation", "--shell"],
                text=True, timeout=0.4
            )
            match = re.search(r"^Y=(\d+)$", output, re.M)
            if match:
                reveal = int(match.group(1)) <= 18
        except Exception:
            reveal = False
        if reveal != self._launcher_revealed:
            self._launcher_revealed = reveal
            self.launcher.set_opacity(1.0 if reveal else 0.0)
        return GLib.SOURCE_CONTINUE

    def make_notice(self):
        self.notice_window = Gtk.ApplicationWindow(application=self, title="MAHVA Notice")
        self.notice_window.add_css_class("notice-window")
        if self.dark_mode: self.notice_window.add_css_class("dark-mode")
        self.notice_window.set_decorated(False)
        self.notice_window.set_resizable(False)
        self.notice_window.set_default_size(48, 48)
        self.notice_window.set_hide_on_close(True)
        outer = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=10)
        outer.add_css_class("notice-pill")
        outer.set_halign(Gtk.Align.CENTER)
        self.notice_label = Gtk.Label(label="")
        self.notice_label.add_css_class("notice-text")
        self.notice_label.set_wrap(True)
        self.notice_label.set_xalign(0.5)
        self.notice_label.set_direction(Gtk.TextDirection.RTL if is_rtl() else Gtk.TextDirection.LTR)
        outer.append(self.notice_label)
        button = Gtk.Button()
        button.set_child(outer)
        button.connect("clicked", lambda *_: self.open_main())
        self.notice_window.set_child(button)

    def notify(self, message):
        if not self.notice_window:
            return
        message = (message or "").strip()
        if not message:
            return
        if self._notice_animation:
            GLib.source_remove(self._notice_animation)
            self._notice_animation = None
        if self._notice_timer:
            GLib.source_remove(self._notice_timer)
            self._notice_timer = None

        self.notice_label.set_text(message[:240])
        length = len(message)
        width = min(560, max(260, 112 + length * 4))
        height = 72 if length < 70 else (96 if length < 145 else 124)
        screen_w, _ = screen_geometry()
        target_x = max(4, (screen_w - width) // 2)
        target_y = 58

        if not self.motion_enabled:
            self.notice_window.set_default_size(width, height)
            self.notice_window.set_opacity(1.0)
            self.notice_window.present()
            move_x11_window("MAHVA Notice", target_x, target_y, width, height)
        else:
            self.notice_window.set_default_size(48, 48)
            self.notice_window.set_opacity(0.08)
            self.notice_window.present()
            steps = 18
            state = {"step": 0}
            def animate():
                state["step"] += 1
                t = min(1.0, state["step"] / steps)
                eased = 1.0 - (1.0 - t) ** 3
                w = int(48 + (width - 48) * eased)
                h = int(48 + (height - 48) * eased)
                y = int(10 + (target_y - 10) * eased)
                self.notice_window.set_default_size(w, h)
                self.notice_window.set_opacity(0.08 + 0.92 * eased)
                # Reposition every sixth frame rather than spawning wmctrl
                # on every frame; the window manager performs the interpolation.
                if state["step"] in (1, 7, 13, steps):
                    move_x11_window("MAHVA Notice",
                                    max(4, (screen_w - w) // 2), y, w, h)
                if state["step"] >= steps:
                    self._notice_animation = None
                    return GLib.SOURCE_REMOVE
                return GLib.SOURCE_CONTINUE
            self._notice_animation = GLib.timeout_add(16, animate)

        self._notice_timer = GLib.timeout_add_seconds(5, self.hide_notice)

    def hide_notice(self):
        self._notice_timer = None
        if not self.notice_window:
            return GLib.SOURCE_REMOVE
        if self._notice_animation:
            GLib.source_remove(self._notice_animation)
            self._notice_animation = None
        if not self.motion_enabled:
            self.notice_window.set_visible(False)
            return GLib.SOURCE_REMOVE
        state = {"step": 0}
        def fade_out():
            state["step"] += 1
            t = min(1.0, state["step"] / 8)
            self.notice_window.set_opacity(1.0 - t)
            if state["step"] in (4, 8):
                width, height = screen_geometry()
                move_x11_window("MAHVA Notice", max(4, (width - 48) // 2),
                                max(0, 58 - int(14 * t)), 48, 48)
            if state["step"] >= 8:
                self.notice_window.set_visible(False)
                self._notice_animation = None
                return GLib.SOURCE_REMOVE
            return GLib.SOURCE_CONTINUE
        self._notice_animation = GLib.timeout_add(16, fade_out)
        return GLib.SOURCE_REMOVE

    def open_main(self):
        if not self.main_window:
            self.build_main()
        self.main_window.present()
        self.main_window.set_visible(True)
        GLib.timeout_add(150, lambda: self.main_window.present() or GLib.SOURCE_REMOVE)

    def build_main(self):
        self.main_window = Gtk.ApplicationWindow(application=self, title=tr('MAHVA OS • دستیار محلی'))
        self.main_window.add_css_class("nova-main")
        if self.dark_mode: self.main_window.add_css_class("dark-mode")
        self.main_window.set_default_size(1080, 740)
        self.main_window.set_resizable(True)
        self.main_window.connect("close-request", self.on_main_close)

        root = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=14)
        root.set_margin_top(16)
        root.set_margin_bottom(16)
        root.set_margin_start(16)
        root.set_margin_end(16)
        root.set_direction(Gtk.TextDirection.RTL if is_rtl() else Gtk.TextDirection.LTR)
        self.main_window.set_child(root)

        sidebar = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=10)
        sidebar.set_size_request(205, -1)
        sidebar.add_css_class("sidebar")
        brand = Gtk.Label(label="✦  MAHVA")
        brand.add_css_class("title")
        brand.set_halign(Gtk.Align.CENTER)
        sidebar.append(brand)
        tagline = Gtk.Label(label=tr('دستیار محلی سیستم\u200cعامل'))
        tagline.add_css_class("subtitle")
        sidebar.append(tagline)
        self.status_label = Gtk.Label(label=tr('در حال بررسی مدل…'))
        self.status_label.add_css_class("dim")
        sidebar.append(self.status_label)
        sidebar.append(Gtk.Separator(orientation=Gtk.Orientation.HORIZONTAL))
        for label, page in [
            (tr('گفتگو'), "chat"),
            (tr('وضعیت سیستم'), "system"),
            (tr('راهنمای لینوکس'), "commands"),
            (tr('تنظیمات دستگاه'), "settings"),
        ]:
            btn = Gtk.Button(label=label)
            btn.add_css_class("nav")
            btn.connect("clicked", lambda _b, p=page: self.show_page(p))
            sidebar.append(btn)
        spacer = Gtk.Box()
        spacer.set_vexpand(True)
        sidebar.append(spacer)
        footer = Gtk.Label(label=tr('محلی • خصوصی • آزمایشی'))
        footer.add_css_class("dim")
        sidebar.append(footer)
        root.append(sidebar)

        content = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=12)
        content.set_hexpand(True)
        content.set_vexpand(True)
        heading = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=8)
        titlebox = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=2)
        title = Gtk.Label(label=tr('سلام، من MAHVA هستم'))
        title.add_css_class("title")
        title.set_halign(Gtk.Align.START)
        titlebox.append(title)
        subtitle = Gtk.Label(label=tr('دستیار سبک لینوکس؛ اجرا و پردازش روی همین دستگاه'))
        subtitle.add_css_class("subtitle")
        subtitle.set_halign(Gtk.Align.START)
        titlebox.append(subtitle)
        heading.append(titlebox)
        spacer2 = Gtk.Box()
        spacer2.set_hexpand(True)
        heading.append(spacer2)
        orb = Gtk.Label(label="✦")
        orb.add_css_class("title")
        heading.append(orb)
        content.append(heading)
        self.stack = Gtk.Stack()
        self.stack.set_transition_type(Gtk.StackTransitionType.CROSSFADE)
        self.stack.set_transition_duration(160)
        self.stack.set_hexpand(True)
        self.stack.set_vexpand(True)
        self.stack.add_named(self.make_chat_page(), "chat")
        self.stack.add_named(self.make_system_page(), "system")
        self.stack.add_named(self.make_commands_page(), "commands")
        self.stack.add_named(self.make_settings_page(), "settings")
        content.append(self.stack)
        root.append(content)
        self.main_window.present()

    def on_main_close(self, _window):
        self.main_window.set_visible(False)
        return True

    def show_page(self, name):
        self.stack.set_visible_child_name(name)
        if name == "system":
            self.run_quick("get_system_info")

    def make_chat_page(self):
        page = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=12)
        welcome = Gtk.Label(label=tr('درخواستت را بنویس؛ می\u200cتوانم راهنمایی کنم و اطلاعات خواندنی سیستم را بررسی کنم.'))
        welcome.set_wrap(True)
        welcome.set_xalign(0)
        welcome.set_direction(Gtk.TextDirection.RTL if is_rtl() else Gtk.TextDirection.LTR)
        welcome.add_css_class("chat-notice")
        page.append(welcome)

        self.messages_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=10)
        self.messages_box.set_margin_top(8)
        self.messages_box.set_margin_bottom(8)
        self.messages_box.set_margin_start(6)
        self.messages_box.set_margin_end(6)
        self.scroller = Gtk.ScrolledWindow()
        self.scroller.set_policy(Gtk.PolicyType.NEVER, Gtk.PolicyType.AUTOMATIC)
        self.scroller.set_vexpand(True)
        self.scroller.set_child(self.messages_box)
        page.append(self.scroller)

        quick = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=8)
        for label, prompt in [
            (tr('مشخصات سیستم'), tr('مشخصات سیستم را بررسی کن.')),
            (tr('وضعیت RAM'), tr('وضعیت حافظه RAM را بررسی کن.')),
            (tr('فضای دیسک'), tr('فضای دیسک را بررسی کن.')),
        ]:
            btn = Gtk.Button(label=label)
            btn.add_css_class("primary")
            btn.connect("clicked", lambda _b, p=prompt: self.send_message(p))
            quick.append(btn)
        page.append(quick)

        row = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=8)
        self.entry = Gtk.Entry()
        self.entry.set_hexpand(True)
        self.entry.set_placeholder_text(tr('پیامت را بنویس… (Enter برای ارسال)'))
        self.entry.set_direction(Gtk.TextDirection.RTL if is_rtl() else Gtk.TextDirection.LTR)
        self.entry.connect("activate", lambda *_: self.send_from_entry())
        row.append(self.entry)
        self.send_button = Gtk.Button(label=tr('ارسال'))
        self.send_button.add_css_class("pink")
        self.send_button.connect("clicked", lambda *_: self.send_from_entry())
        row.append(self.send_button)
        page.append(row)
        self.add_message("assistant", tr('سلام! مدل محلی MAHVA آمادهٔ گفتگو است. برای شروع می\u200cتوانی بپرسی «وضعیت سیستم چطوره؟».'))
        return page

    def make_system_page(self):
        page = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=12)
        title = Gtk.Label(label=tr('وضعیت دستگاه'))
        title.add_css_class("title")
        title.set_halign(Gtk.Align.START)
        page.append(title)
        info = Gtk.Label(label=tr('برای دریافت اطلاعات زنده، یکی از گزینه\u200cها را انتخاب کن.'))
        info.set_wrap(True)
        info.set_xalign(0)
        info.add_css_class("chat-notice")
        page.append(info)
        for label, prompt in [
            (tr('اطلاعات سیستم'), tr('مشخصات سیستم را بررسی کن.')),
            (tr('حافظه و RAM'), tr('وضعیت حافظه RAM و Swap را بررسی کن.')),
            (tr('فضای ذخیره\u200cسازی'), tr('فضای پارتیشن ریشه را بررسی کن.')),
        ]:
            btn = Gtk.Button(label=label)
            btn.add_css_class("primary")
            btn.connect("clicked", lambda _b, p=prompt: self.show_page("chat") or self.send_message(p))
            page.append(btn)
        page.append(Gtk.Label(label=tr('این ابزارها فقط اطلاعات را می\u200cخوانند و چیزی را روی سیستم تغییر نمی\u200cدهند.')))
        return page

    def make_commands_page(self):
        page = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=12)
        title = Gtk.Label(label=tr('راهنمای دستورهای لینوکس'))
        title.add_css_class("title")
        title.set_halign(Gtk.Align.START)
        page.append(title)
        examples = [
            ("ls", tr('نمایش فایل\u200cها و پوشه\u200cهای مسیر فعلی')),
            ("pwd", tr('نمایش مسیر فعلی')),
            ("df -h", tr('نمایش فضای فایل\u200cسیستم\u200cها')),
            ("free -h", tr('نمایش وضعیت RAM و Swap')),
            ("uname -a", tr('نمایش اطلاعات کرنل')),
            ("uptime", tr('نمایش مدت روشن بودن سیستم و بار پردازنده')),
        ]
        for command, desc in examples:
            card = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=4)
            card.add_css_class("card")
            code = Gtk.Label(label=command)
            code.set_xalign(0)
            code.add_css_class("status-good")
            text = Gtk.Label(label=desc)
            text.set_xalign(0)
            text.add_css_class("dim")
            card.append(code)
            card.append(text)
            page.append(card)
        note = Gtk.Label(label=tr('MAHVA این دستورها را توضیح می\u200cدهد؛ در نسخهٔ آزمایشی متن تولیدشده به شِل آزاد ارسال نمی\u200cشود.'))
        note.set_wrap(True)
        note.set_xalign(0)
        note.add_css_class("chat-notice")
        page.append(note)
        return page

    def make_settings_page(self):
        outer = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=12)
        header = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=3)
        title = Gtk.Label(label=tr('تنظیمات'))
        title.add_css_class("title")
        title.set_halign(Gtk.Align.START)
        header.append(title)
        subtitle = Gtk.Label(label=tr('کنترل شبکه، دستگاه\u200cها، صدا و ظاهر محیط MAHVA'))
        subtitle.add_css_class("subtitle")
        subtitle.set_halign(Gtk.Align.START)
        header.append(subtitle)
        outer.append(header)

        layout = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=12)
        layout.set_vexpand(True)
        nav = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=4)
        nav.set_size_request(188, -1)
        nav.add_css_class("settings-nav")
        self.settings_stack = Gtk.Stack()
        self.settings_stack.set_transition_type(Gtk.StackTransitionType.CROSSFADE)
        self.settings_stack.set_transition_duration(160)
        self.settings_stack.set_hexpand(True)
        self.settings_stack.set_vexpand(True)

        sections = [
            ("network", tr('شبکه و اینترنت'), "network-wireless-symbolic", self.make_network_settings),
            ("bluetooth", tr('بلوتوث و دستگاه\u200cها'), "bluetooth-symbolic", self.make_bluetooth_settings),
            ("sound", tr('صدا'), "audio-volume-high-symbolic", self.make_sound_settings),
            ("personal", tr('شخصی\u200cسازی'), "preferences-desktop-wallpaper-symbolic", self.make_personal_settings),
            ("assistant", tr("دستیار هوشمند"), "applications-science-symbolic", self.make_ai_settings),
            ("display", tr('نمایشگر'), "video-display-symbolic", self.make_display_settings),
            ("power", tr('برق و باتری'), "battery-symbolic", self.make_power_settings),
            ("input", tr('ماوس و صفحه\u200cکلید'), "input-keyboard-symbolic", self.make_input_settings),
            ("about", tr('دربارهٔ سیستم'), "help-about-symbolic", self.make_about_settings),
        ]
        group = None
        self.settings_nav_buttons = {}
        for key, label, icon_name, builder in sections:
            button = Gtk.ToggleButton()
            button.add_css_class("settings-nav-button")
            row = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=9)
            icon = Gtk.Image.new_from_icon_name(icon_name)
            icon.set_pixel_size(18)
            row.append(icon)
            text = Gtk.Label(label=label)
            text.set_xalign(0)
            text.set_hexpand(True)
            row.append(text)
            button.set_child(row)
            if group is None:
                group = button
            else:
                button.set_group(group)
            button.connect("toggled", lambda b, name=key: self.on_settings_nav_toggled(b, name))
            nav.append(button)
            self.settings_nav_buttons[key] = button
            self.settings_stack.add_named(builder(), key)

        spacer = Gtk.Box()
        spacer.set_vexpand(True)
        nav.append(spacer)
        nav_footer = Gtk.Label(label=tr('MAHVA • تنظیمات محلی'))
        nav_footer.add_css_class("settings-description")
        nav.append(nav_footer)
        layout.append(nav)
        content = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=10)
        content.add_css_class("settings-content")
        content.set_hexpand(True)
        content.set_vexpand(True)
        content.append(self.settings_stack)
        layout.append(content)
        outer.append(layout)

        self.settings_status = Gtk.Label(label=tr('تغییرات فقط روی همین نشست زنده اعمال می\u200cشوند.'))
        self.settings_status.add_css_class("dim")
        self.settings_status.set_halign(Gtk.Align.START)
        outer.append(self.settings_status)

        self.settings_nav_buttons["network"].set_active(True)
        self.settings_stack.set_visible_child_name("network")
        scroller = Gtk.ScrolledWindow()
        scroller.set_policy(Gtk.PolicyType.NEVER, Gtk.PolicyType.AUTOMATIC)
        scroller.set_child(outer)
        scroller.set_hexpand(True)
        scroller.set_vexpand(True)
        return scroller

    def on_settings_nav_toggled(self, button, name):
        if button.get_active() and hasattr(self, "settings_stack"):
            self.settings_stack.set_visible_child_name(name)
            for key, nav_button in self.settings_nav_buttons.items():
                if key == name:
                    nav_button.add_css_class("active")
                else:
                    nav_button.remove_css_class("active")
        return GLib.SOURCE_REMOVE

    def settings_section(self, title_text, description):
        page = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=12)
        title = Gtk.Label(label=title_text)
        title.add_css_class("settings-page-title")
        title.set_halign(Gtk.Align.START)
        page.append(title)
        desc = Gtk.Label(label=description)
        desc.add_css_class("subtitle")
        desc.set_halign(Gtk.Align.START)
        desc.set_wrap(True)
        page.append(desc)
        return page

    def make_network_settings(self):
        page = self.settings_section(tr('شبکه و اینترنت'), tr('مدیریت Wi-Fi، اتصال سیمی و شبکه\u200cهای ذخیره\u200cشده.'))
        wifi = Gtk.Switch()
        wifi.set_valign(Gtk.Align.CENTER)
        wifi.set_active(self.read_wifi_state())
        wifi.connect("notify::active", self.on_wifi_toggled)
        self.settings_widgets["wifi"] = wifi
        wifi_card = self.make_setting_card(
            "network-wireless-symbolic", "Wi-Fi",
            tr('روشن یا خاموش\u200cکردن آداپتور بی\u200cسیم'), wifi
        )
        scan = Gtk.Button(label=tr('جست\u200cوجوی شبکه\u200cها'))
        scan.add_css_class("primary")
        scan.connect("clicked", lambda *_: self.scan_wifi_networks())
        wifi_card.append(scan)
        self.settings_network_status = self.small_label(self.read_network_summary())
        wifi_card.append(self.settings_network_status)
        page.append(wifi_card)
        page.append(self.make_action_card(
            "network-wired-symbolic", tr('مدیریت اتصال\u200cها'),
            tr('اتصال\u200cهای Wi-Fi و Ethernet و تنظیمات ذخیره\u200cشده را ببین.'),
            tr('باز کردن مدیریت شبکه'), lambda: self.launch_tool(["nm-connection-editor"])
        ))
        return page

    def make_bluetooth_settings(self):
        page = self.settings_section(tr('بلوتوث و دستگاه\u200cها'), tr('مدیریت دستگاه\u200cهای نزدیک و اتصال\u200cهای بلوتوث.'))
        available, powered = self.read_bluetooth_state()
        control = Gtk.Switch()
        control.set_valign(Gtk.Align.CENTER)
        control.set_active(powered)
        control.set_sensitive(available)
        control.connect("notify::active", self.on_bluetooth_toggled)
        self.settings_widgets["bluetooth"] = control
        card = self.make_setting_card(
            "bluetooth-symbolic", "Bluetooth",
            tr('روشن یا خاموش\u200cکردن آداپتور بلوتوث'), control
        )
        card.append(self.small_label(
            tr('آداپتور در این دستگاه شناسایی شد.') if available
            else tr('در این ماشین مجازی آداپتور بلوتوث در دسترس نیست.')
        ))
        page.append(card)
        page.append(self.make_action_card(
            "input-mouse-symbolic", tr('دستگاه\u200cهای متصل'),
            tr('هدفون، ماوس و صفحه\u200cکلیدهای بلوتوثی را مدیریت کن.'),
            tr('باز کردن مدیریت Bluetooth'), lambda: self.launch_tool(["blueman-manager"])
        ))
        return page

    def make_sound_settings(self):
        page = self.settings_section(tr('صدا'), tr('بلندی صدا و دستگاه\u200cهای ورودی و خروجی را کنترل کن.'))
        volume = Gtk.Scale.new_with_range(Gtk.Orientation.HORIZONTAL, 0, 100, 2)
        volume.set_draw_value(True)
        volume.set_value_pos(Gtk.PositionType.RIGHT)
        volume.set_hexpand(True)
        volume.set_value(self.read_volume())
        volume.connect("value-changed", self.on_volume_changed)
        page.append(self.make_setting_card(
            "audio-volume-high-symbolic", tr('بلندی صدای خروجی'),
            tr('تنظیم سطح صدای بلندگو یا هدفون'), volume
        ))
        page.append(self.make_action_card(
            "audio-card-symbolic", tr('دستگاه\u200cهای صدا'),
            tr('انتخاب خروجی، میکروفون و کنترل سطح صدا.'),
            tr('باز کردن تنظیمات صدا'), lambda: self.launch_tool(["pavucontrol"])
        ))
        return page

    def make_personal_settings(self):
        page = self.settings_section(tr('شخصی\u200cسازی'), tr('پس\u200cزمینه، حالت شب و حرکت\u200cهای محیط را کنترل کن.'))
        theme_box = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=7)
        self.appearance_buttons = {}
        for label, mode in [(tr('روشن'), "light"), (tr('تیره'), "dark"), (tr('خودکار'), "auto")]:
            button = Gtk.Button(label=label)
            button.add_css_class("primary" if self.theme_mode == mode else "nav")
            button.connect("clicked", lambda _b, selected=mode: self.set_appearance(selected))
            self.appearance_buttons[mode] = button
            theme_box.append(button)
        page.append(self.make_setting_card(
            "preferences-desktop-theme-symbolic", tr('حالت ظاهری'),
            tr('خودکار: از ساعت ۱۹ تا ۷ صبح پس\u200cزمینه و پنل تیره می\u200cشوند؛ در بقیهٔ ساعات روشن می\u200cمانند.'),
            theme_box
        ))
        prefs = load_settings()
        self.wallpaper_style_dropdown = Gtk.DropDown.new_from_strings([
            tr("MAHVA Orbital"), tr("Pastel")
        ])
        self.wallpaper_style_dropdown.set_selected(1 if prefs.get("wallpaper_style") == "pastel" else 0)
        self.wallpaper_style_dropdown.connect("notify::selected", self.on_wallpaper_style_changed)
        page.append(self.make_setting_card(
            "preferences-desktop-wallpaper-symbolic", tr("سبک پس‌زمینه"),
            tr("بین پس‌زمینهٔ مداری MAHVA و ترکیب رنگ پاستلی انتخاب کن."),
            self.wallpaper_style_dropdown
        ))
        motion = Gtk.Switch()
        motion.set_valign(Gtk.Align.CENTER)
        motion.set_active(self.motion_enabled)
        motion.connect("notify::active", self.on_motion_toggled)
        page.append(self.make_setting_card(
            "preferences-desktop-effects-symbolic", tr('حرکت\u200cهای نرم'),
            tr('حرکت\u200cهای اعلان و بازشدن پنل را روشن کن؛ خاموش\u200cکردن آن مصرف منابع را کمتر می\u200cکند.'), motion
        ))
        page.append(self.make_action_card(
            "preferences-desktop-wallpaper-symbolic", tr('پس\u200cزمینهٔ دسکتاپ'),
            tr('تصویر سه\u200cبعدی MAHVA برای حالت روشن و نسخهٔ تاریک آن برای حالت شب.'),
            tr('انتخاب پس\u200cزمینه'), lambda: self.launch_tool(["xfdesktop-settings"])
        ))
        return page

    def make_ai_settings(self):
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
        self.model_enabled_switch.set_active(bool(prefs.get("model_autostart", False)))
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

    def make_display_settings(self):
        page = self.settings_section(tr('نمایشگر'), tr('رزولوشن، چیدمان مانیتورها و مقیاس صفحه را تنظیم کن.'))
        page.append(self.make_action_card(
            "video-display-symbolic", tr('تنظیمات نمایشگر'),
            tr('انتخاب رزولوشن، نرخ نوسازی و چیدمان نمایشگرها.'),
            tr('باز کردن تنظیمات نمایشگر'), lambda: self.launch_tool(["xfce4-display-settings"])
        ))
        page.append(self.make_action_card(
            "preferences-desktop-display-symbolic", tr('تنظیمات پنجره\u200cها'),
            tr('رفتار پنجره\u200cها، تمرکز و جلوه\u200cهای دسکتاپ.'),
            tr('باز کردن تنظیمات پنجره'), lambda: self.launch_tool(["xfwm4-settings"])
        ))
        return page

    def make_power_settings(self):
        page = self.settings_section(tr('برق و باتری'), tr('مدیریت مصرف انرژی و رفتار دستگاه هنگام بیکاری.'))
        page.append(self.make_action_card(
            "battery-symbolic", tr('مدیریت انرژی'),
            tr('تنظیم خاموش\u200cشدن نمایشگر و حالت\u200cهای کم\u200cمصرف.'),
            tr('تنظیمات انرژی'), lambda: self.launch_tool(["xfce4-power-manager-settings"])
        ))
        return page

    def make_input_settings(self):
        prefs = load_settings()
        page = self.settings_section(
            tr("ماوس و صفحه‌کلید"),
            tr("چیدمان زبان، جهت ماوس و سرعت اشاره‌گر را مدیریت کن.")
        )
        self.ui_language_dropdown = Gtk.DropDown.new_from_strings([
            tr("فارسی"), tr("English")
        ])
        self.ui_language_dropdown.set_selected(1 if prefs.get("language") == "en" else 0)
        page.append(self.make_setting_card(
            "preferences-desktop-locale-symbolic", tr("زبان محیط"),
            tr("زبان منوها و برنامه‌های MAHVA در ورود بعدی تغییر می‌کند."),
            self.ui_language_dropdown
        ))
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
        prefs["language"] = "en" if self.ui_language_dropdown.get_selected() == 1 else "fa"
        prefs["keyboard_layout"] = ["us", "ir", "us,ir"][min(2, self.keyboard_dropdown.get_selected())]
        prefs["mouse_left_handed"] = self.mouse_handed_dropdown.get_selected() == 1
        prefs["mouse_speed"] = round(self.mouse_speed_scale.get_value(), 1)
        save_settings(prefs)
        apply_language_environment(prefs)
        apply_keyboard(prefs)
        apply_mouse(prefs)
        self.set_settings_status(tr("تنظیمات صفحه‌کلید و ماوس ذخیره شد؛ زبان در ورود بعدی کامل اعمال می‌شود."))

    def make_about_settings(self):
        page = self.settings_section(tr('دربارهٔ MAHVA'), tr('اطلاعات نسخه و ابزارهای نگهداری سیستم.'))
        info = Gtk.Label(label=tr('MAHVA OS 0.6.0\nDebian 13 • XFCE • مدل محلی Qwen3.5 0.8B\nمحیط Live؛ نصب فقط با انتخاب صریح کاربر آغاز می‌شود.'))
        info.set_xalign(0)
        info.set_wrap(True)
        info.add_css_class("chat-notice")
        page.append(info)
        page.append(self.make_action_card(
            "utilities-system-monitor-symbolic", tr('مدیریت منابع'),
            tr('مصرف پردازنده، حافظه و پردازش\u200cها را مشاهده کن.'),
            tr('باز کردن مدیر وظایف'), lambda: self.launch_tool(["xfce4-taskmanager"])
        ))
        page.append(self.make_action_card(
            "preferences-system-symbolic", tr('تنظیمات کامل XFCE'),
            tr('دسترسی به سایر تنظیمات پیشرفتهٔ محیط دسکتاپ.'),
            tr('باز کردن تنظیمات کامل'), lambda: self.launch_tool(["xfce4-settings-manager"])
        ))
        return page

    def make_setting_card(self, icon_name, title_text, description, control):
        card = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=10)
        card.add_css_class("settings-card")
        row = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=10)
        icon = Gtk.Image.new_from_icon_name(icon_name)
        icon.set_pixel_size(23)
        icon.add_css_class("settings-icon")
        row.append(icon)
        text_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=3)
        text_box.set_hexpand(True)
        title = Gtk.Label(label=title_text)
        title.add_css_class("settings-heading")
        title.set_halign(Gtk.Align.START)
        text_box.append(title)
        description_label = Gtk.Label(label=description)
        description_label.add_css_class("settings-description")
        description_label.set_halign(Gtk.Align.START)
        description_label.set_wrap(True)
        text_box.append(description_label)
        row.append(text_box)
        row.append(control)
        card.append(row)
        return card

    def make_action_card(self, icon_name, title_text, description, button_text, callback):
        card = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=9)
        card.add_css_class("settings-card")
        row = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=10)
        icon = Gtk.Image.new_from_icon_name(icon_name)
        icon.set_pixel_size(23)
        icon.add_css_class("settings-icon")
        row.append(icon)
        text_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=3)
        title = Gtk.Label(label=title_text)
        title.add_css_class("settings-heading")
        title.set_halign(Gtk.Align.START)
        text_box.append(title)
        desc = Gtk.Label(label=description)
        desc.add_css_class("settings-description")
        desc.set_halign(Gtk.Align.START)
        desc.set_wrap(True)
        text_box.append(desc)
        row.append(text_box)
        card.append(row)
        button = Gtk.Button(label=button_text)
        button.add_css_class("nav")
        button.set_halign(Gtk.Align.START)
        button.connect("clicked", lambda *_: callback())
        card.append(button)
        return card

    def small_label(self, text):
        label = Gtk.Label(label=text)
        label.add_css_class("settings-description")
        label.set_xalign(0)
        label.set_wrap(True)
        return label

    def launch_tool(self, command):
        try:
            subprocess.Popen(command)
            if self.settings_status:
                self.settings_status.set_text(tr('برنامه باز شد.'))
        except Exception as exc:
            self.set_settings_status(f"برنامه باز نشد: {exc}")

    def on_wallpaper_style_changed(self, dropdown, _pspec):
        prefs = load_settings()
        prefs["wallpaper_style"] = "pastel" if dropdown.get_selected() == 1 else "orbit"
        save_settings(prefs)
        try:
            from appearance import apply_mode
            apply_mode(prefs.get("appearance", "auto"))
        except Exception:
            pass
        self.set_settings_status(tr("پس‌زمینه به‌روزرسانی شد."))

    def on_motion_toggled(self, switch, _pspec):
        self.motion_enabled = switch.get_active()
        self.set_settings_status(
            tr('حرکت\u200cهای نرم روشن شد.') if self.motion_enabled
            else tr('حرکت\u200cهای رابط کم شد تا مصرف منابع پایین\u200cتر بیاید.')
        )

    def read_wifi_state(self):
        try:
            result = subprocess.run(
                ["nmcli", "-t", "-f", "WIFI", "radio"],
                capture_output=True, text=True, timeout=3
            )
            return result.returncode == 0 and result.stdout.strip().lower() == "enabled"
        except Exception:
            return False

    def read_bluetooth_state(self):
        try:
            result = subprocess.run(
                ["bluetoothctl", "show"],
                capture_output=True, text=True, timeout=4
            )
            if result.returncode != 0 or "No default controller" in result.stdout:
                return False, False
            match = re.search(r"Powered:\s+(yes|no)", result.stdout, re.I)
            return True, bool(match and match.group(1).lower() == "yes")
        except Exception:
            return False, False

    def read_volume(self):
        try:
            result = subprocess.run(
                ["pactl", "get-sink-volume", "@DEFAULT_SINK@"],
                capture_output=True, text=True, timeout=3
            )
            match = re.search(r"(\d+)%", result.stdout)
            return int(match.group(1)) if match else 50
        except Exception:
            return 50

    def read_network_summary(self):
        try:
            result = subprocess.run(
                ["nmcli", "-t", "-f", "STATE,CONNECTIVITY", "general"],
                capture_output=True, text=True, timeout=3
            )
            return result.stdout.strip().replace(":", " • ") or tr('وضعیت شبکه در دسترس نیست.')
        except Exception:
            return tr('NetworkManager در دسترس نیست.')

    def _toggle_done(self, switch, success, message, kind):
        self._updating_settings = True
        switch.set_sensitive(True)
        if not success:
            switch.set_active(not switch.get_active())
        self._updating_settings = False
        if self.settings_status:
            self.settings_status.set_text(message)
        if kind == "wifi" and hasattr(self, "settings_network_status"):
            self.settings_network_status.set_text(self.read_network_summary())
        return GLib.SOURCE_REMOVE

    def on_wifi_toggled(self, switch, _pspec):
        if self._updating_settings or not switch.get_sensitive():
            return
        enabled = switch.get_active()
        switch.set_sensitive(False)
        def worker():
            try:
                result = subprocess.run(
                    ["nmcli", "radio", "wifi", "on" if enabled else "off"],
                    capture_output=True, text=True, timeout=10
                )
                success = result.returncode == 0
                message = tr('Wi-Fi روشن شد.') if enabled else tr('Wi-Fi خاموش شد.')
                if not success:
                    message = result.stderr.strip() or tr('تغییر وضعیت Wi-Fi ممکن نشد.')
            except Exception as exc:
                success, message = False, str(exc)
            GLib.idle_add(self._toggle_done, switch, success, message, "wifi")
        threading.Thread(target=worker, daemon=True).start()

    def on_bluetooth_toggled(self, switch, _pspec):
        if self._updating_settings or not switch.get_sensitive():
            return
        enabled = switch.get_active()
        switch.set_sensitive(False)
        def worker():
            try:
                result = subprocess.run(
                    ["bluetoothctl", "power", "on" if enabled else "off"],
                    capture_output=True, text=True, timeout=12
                )
                success = result.returncode == 0 and "Failed" not in result.stdout
                message = tr('Bluetooth روشن شد.') if enabled else tr('Bluetooth خاموش شد.')
                if not success:
                    message = (result.stderr or result.stdout).strip() or tr('تغییر وضعیت Bluetooth ممکن نشد.')
            except Exception as exc:
                success, message = False, str(exc)
            GLib.idle_add(self._toggle_done, switch, success, message, "bluetooth")
        threading.Thread(target=worker, daemon=True).start()

    def on_volume_changed(self, scale):
        value = int(scale.get_value())
        def worker():
            try:
                subprocess.run(
                    ["pactl", "set-sink-volume", "@DEFAULT_SINK@", f"{value}%"],
                    capture_output=True, text=True, timeout=3
                )
            except Exception:
                pass
        threading.Thread(target=worker, daemon=True).start()

    def scan_wifi_networks(self):
        if self.settings_status:
            self.settings_status.set_text(tr('در حال جست\u200cوجوی شبکه\u200cهای بی\u200cسیم…'))
        def worker():
            try:
                subprocess.run(
                    ["nmcli", "device", "wifi", "rescan"],
                    capture_output=True, text=True, timeout=8
                )
                result = subprocess.run(
                    ["nmcli", "-t", "-f", "IN-USE,SSID,SECURITY,SIGNAL", "device", "wifi", "list"],
                    capture_output=True, text=True, timeout=10
                )
                lines = [line.replace("\\:", ":") for line in result.stdout.splitlines() if line.strip()]
                text = "\n".join(lines[:18]) if lines else tr('شبکه\u200cای پیدا نشد.')
                GLib.idle_add(self.show_settings_dialog, tr('شبکه\u200cهای Wi-Fi'), text)
                GLib.idle_add(self.set_settings_status, tr('جست\u200cوجوی شبکه\u200cها تمام شد.'))
            except Exception as exc:
                GLib.idle_add(self.set_settings_status, f"جست‌وجوی شبکه انجام نشد: {exc}")
        threading.Thread(target=worker, daemon=True).start()

    def show_settings_dialog(self, title, message):
        dialog = Gtk.Window(title=title, transient_for=self.main_window, modal=True)
        dialog.set_default_size(440, 340)
        box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=12)
        box.set_margin_top(18)
        box.set_margin_bottom(18)
        box.set_margin_start(18)
        box.set_margin_end(18)
        label = Gtk.Label(label=message)
        label.set_xalign(0)
        label.set_yalign(0)
        label.set_selectable(True)
        label.set_wrap(True)
        scroll = Gtk.ScrolledWindow()
        scroll.set_vexpand(True)
        scroll.set_child(label)
        box.append(scroll)
        close = Gtk.Button(label=tr('بستن'))
        close.add_css_class("primary")
        close.connect("clicked", lambda *_: dialog.close())
        box.append(close)
        dialog.set_child(box)
        dialog.present()
        return GLib.SOURCE_REMOVE

    def set_settings_status(self, message):
        if self.settings_status:
            self.settings_status.set_text(message)
        return GLib.SOURCE_REMOVE

    def refresh_device_status(self):
        self._updating_settings = True
        if self.settings_network_status:
            self.settings_network_status.set_text(self.read_network_summary())
        if "wifi" in self.settings_widgets:
            self.settings_widgets["wifi"].set_active(self.read_wifi_state())
        available, powered = self.read_bluetooth_state()
        if "bluetooth" in self.settings_widgets:
            self.settings_widgets["bluetooth"].set_sensitive(available)
            self.settings_widgets["bluetooth"].set_active(powered)
        self._updating_settings = False
        self.set_settings_status(tr('وضعیت دستگاه به\u200cروزرسانی شد.'))
        return GLib.SOURCE_REMOVE

    def apply_saved_appearance(self):
        def worker():
            dark = apply_mode(self.theme_mode, persist=False)
            GLib.idle_add(self.finish_appearance, dark, self.theme_mode, False)
        threading.Thread(target=worker, daemon=True).start()

    def start_auto_theme_timer(self):
        if not self._auto_theme_timer_started:
            self._auto_theme_timer_started = True
            GLib.timeout_add_seconds(60, self.check_auto_appearance)

    def check_auto_appearance(self):
        selected = read_mode()
        if selected != self.theme_mode or is_dark(selected) != self.dark_mode:
            self.theme_mode = selected
            self.set_appearance(selected, persist=False)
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
        for mode, button in getattr(self, "appearance_buttons", {}).items():
            button.remove_css_class("primary")
            button.remove_css_class("nav")
            button.add_css_class("primary" if mode == self.theme_mode else "nav")
        for window in (self.main_window, self.launcher, self.notice_window):
            if not window:
                continue
            if dark:
                window.add_css_class("dark-mode")
            else:
                window.remove_css_class("dark-mode")
        if show_status:
            label = {"light": tr('حالت روشن فعال شد.'), "dark": tr('حالت شب فعال شد.'),
                     "auto": tr('حالت شب خودکار فعال شد؛ زمان\u200cبندی ۱۹ تا ۷.')}[mode]
            self.set_settings_status(label)
        return GLib.SOURCE_REMOVE

    def open_system_settings(self):
        try:
            subprocess.Popen(["xfce4-settings-manager"])
        except Exception as exc:
            self.set_settings_status(f"تنظیمات سیستم باز نشد: {exc}")

    def add_message(self, role, text):
        bubble = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=4)
        bubble.add_css_class("chat-user" if role == "user" else "chat-ai")
        label = Gtk.Label(label=text)
        label.set_wrap(True)
        label.set_selectable(True)
        label.set_xalign(0)
        label.set_direction(Gtk.TextDirection.RTL if is_rtl() else Gtk.TextDirection.LTR)
        bubble.append(label)
        row = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL)
        row.set_halign(Gtk.Align.END if role == "user" else Gtk.Align.START)
        row.append(bubble)
        self.messages_box.append(row)
        GLib.idle_add(self.scroll_to_bottom)

    def scroll_to_bottom(self):
        adj = self.scroller.get_vadjustment()
        adj.set_value(max(0, adj.get_upper() - adj.get_page_size()))
        return GLib.SOURCE_REMOVE

    def send_from_entry(self):
        text = self.entry.get_text().strip()
        if text:
            self.entry.set_text("")
            self.send_message(text)

    def send_message(self, text):
        if self._busy:
            self.notify(tr('یک درخواست در حال پردازش است.'))
            return
        self.show_page("chat")
        self._busy = True
        self.send_button.set_sensitive(False)
        self.add_message("user", text)
        self.history.append({"role": "user", "content": text})
        self.notify(tr('در حال فکر کردن…'))
        def worker():
            try:
                payload = {"messages": self.history[-10:]}
                request = urllib.request.Request(
                    AGENT_URL + "/chat",
                    data=json.dumps(payload, ensure_ascii=False).encode("utf-8"),
                    headers={"Content-Type": "application/json"},
                    method="POST"
                )
                with urllib.request.urlopen(request, timeout=190) as response:
                    data = json.loads(response.read().decode("utf-8"))
                answer = data.get("text", tr('پاسخی دریافت نشد.')) if data.get("ok") else data.get("error", tr('خطا'))
            except URLError:
                answer = tr('سرویس مدل هنوز آماده نیست یا ارتباط محلی برقرار نشد.')
            except Exception:
                answer = tr('در پردازش درخواست خطایی رخ داد.')
            GLib.idle_add(self.finish_message, answer)
        threading.Thread(target=worker, daemon=True).start()

    def finish_message(self, answer):
        self.history.append({"role": "assistant", "content": answer})
        self.history = self.history[-12:]
        self.add_message("assistant", answer)
        self._busy = False
        if self.send_button:
            self.send_button.set_sensitive(True)
        self.notify(answer)
        return GLib.SOURCE_REMOVE

    def run_quick(self, tool):
        prompts = {
            "get_system_info": tr('مشخصات سیستم را بررسی کن.'),
        }
        self.show_page("chat")
        self.send_message(prompts.get(tool, tr('وضعیت سیستم را بررسی کن.')))

    def refresh_user_preferences(self):
        try:
            self.user_preferences = load_settings()
            self.motion_enabled = bool(self.user_preferences.get("animations", True))
        except Exception:
            pass
        return GLib.SOURCE_CONTINUE

    def refresh_health(self):
        def worker():
            good = False
            try:
                with urllib.request.urlopen(AGENT_URL + "/health", timeout=2) as response:
                    data = json.loads(response.read().decode("utf-8"))
                    good = bool(data.get("model_ready"))
            except Exception:
                good = False
            GLib.idle_add(self.set_health, good)
        threading.Thread(target=worker, daemon=True).start()
        return GLib.SOURCE_CONTINUE

    def set_health(self, ready):
        if self.status_label:
            self.status_label.set_text(tr('● مدل آماده است') if ready else tr('● مدل در حال راه\u200cاندازی'))
            self.status_label.remove_css_class("dim")
            self.status_label.add_css_class("status-good" if ready else "dim")
        return GLib.SOURCE_REMOVE

if __name__ == "__main__":
    initial_page = "settings" if "--settings" in sys.argv else None
    MAHVAShell(initial_page=initial_page).run([])

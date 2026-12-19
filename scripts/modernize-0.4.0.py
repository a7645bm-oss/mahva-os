from pathlib import Path
import re, shutil

ROOT = Path("/data/workspace/nova-linux")
INC = ROOT / "config/includes.chroot"

def replace_region(text, start_marker, end_marker, replacement):
    start = text.index(start_marker)
    end = text.index(end_marker, start)
    return text[:start] + replacement + text[end:]

# Keep the Papirus icon assets intact; only update their layout and behavior.
shell_path = INC / "usr/lib/nova/shell.py"
src = shell_path.read_text(encoding="utf-8")

# GTK4 styling for Nova's own windows and its redesigned Settings hub.
css = r'''CSS = b"""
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
.context-action { background: transparent; border: 0; border-radius: 10px; text-align: start; }
.context-action:hover { background: #eaf4fb; }
switch { min-width: 48px; }
scale trough { background: #e2edf2; border-radius: 99px; min-height: 6px; }
scale highlight { background: #83b9aa; border-radius: 99px; }
scale slider { background: #ffffff; border: 1px solid #bdd4d6; min-width: 18px; min-height: 18px; }
popover contents { background: #ffffff; border: 1px solid #e1eaf0; border-radius: 16px; padding: 7px; }
"""'''
a = src.index('CSS = b"""')
b = src.index('\n"""', a + len('CSS = b"""')) + len('\n"""')
src = src[:a] + css + src[b:]

# More state for smooth, cancellable notifications and settings navigation.
src = src.replace('        self._launcher_revealed = False\n',
                  '        self._launcher_revealed = False\n        self._notice_animation = None\n        self.motion_enabled = True\n        self.settings_nav_buttons = {}\n', 1)
src = src.replace('        GLib.timeout_add(600, self.position_launcher)\n',
                  '        GLib.timeout_add(250, self.position_launcher)\n', 1)

# Add a native right-click popover to the discreet top-edge Nova orb.
needle = '        button.connect("clicked", lambda *_: self.open_main())\n'
insert = '''        button.connect("clicked", lambda *_: self.open_main())
        right_click = Gtk.GestureClick()
        right_click.set_button(3)
        right_click.connect(
            "pressed",
            lambda gesture, count, x, y: self.show_launcher_context(button, x, y)
        )
        button.add_controller(right_click)
'''
assert needle in src
src = src.replace(needle, insert, 1)
insert_method = r'''    def show_launcher_context(self, anchor, x, y):
        popover = Gtk.Popover()
        popover.set_has_arrow(False)
        popover.add_css_class("context-menu")
        box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=3)
        actions = [
            ("باز کردن دستیار Nova", self.open_main),
            ("تنظیمات دستگاه", lambda: self.open_main_and_page("settings")),
            ("وضعیت سیستم", lambda: self.open_main_and_page("system")),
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

'''
src = src.replace('    def hide_launcher_taskbar(self):\n', insert_method + '    def hide_launcher_taskbar(self):\n', 1)

# Replace the coarse, subprocess-heavy notice animation with a cancellable,
# eased 16 ms animation and a short fade-out.
notice_block = r'''    def notify(self, message):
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
            move_x11_window("Nova Notice", target_x, target_y, width, height)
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
                    move_x11_window("Nova Notice",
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
                move_x11_window("Nova Notice", max(4, (width - 48) // 2),
                                max(0, 58 - int(14 * t)), 48, 48)
            if state["step"] >= 8:
                self.notice_window.set_visible(False)
                self._notice_animation = None
                return GLib.SOURCE_REMOVE
            return GLib.SOURCE_CONTINUE
        self._notice_animation = GLib.timeout_add(16, fade_out)
        return GLib.SOURCE_REMOVE

'''
src = replace_region(src, '    def notify(self, message):\n', '    def open_main(self):\n', notice_block)

# A complete Settings hub with a category rail and distinct, scrollable pages.
settings_block = r'''    def make_settings_page(self):
        outer = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=12)
        header = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=3)
        title = Gtk.Label(label="تنظیمات")
        title.add_css_class("title")
        title.set_halign(Gtk.Align.START)
        header.append(title)
        subtitle = Gtk.Label(label="کنترل شبکه، دستگاه‌ها، صدا و ظاهر محیط Nova")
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
            ("network", "شبکه و اینترنت", "network-wireless-symbolic", self.make_network_settings),
            ("bluetooth", "بلوتوث و دستگاه‌ها", "bluetooth-symbolic", self.make_bluetooth_settings),
            ("sound", "صدا", "audio-volume-high-symbolic", self.make_sound_settings),
            ("personal", "شخصی‌سازی", "preferences-desktop-wallpaper-symbolic", self.make_personal_settings),
            ("display", "نمایشگر", "video-display-symbolic", self.make_display_settings),
            ("power", "برق و باتری", "battery-symbolic", self.make_power_settings),
            ("input", "ماوس و صفحه‌کلید", "input-keyboard-symbolic", self.make_input_settings),
            ("about", "دربارهٔ سیستم", "help-about-symbolic", self.make_about_settings),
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
        nav_footer = Gtk.Label(label="Nova • تنظیمات محلی")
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

        self.settings_status = Gtk.Label(label="تغییرات فقط روی همین نشست زنده اعمال می‌شوند.")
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
        page = self.settings_section("شبکه و اینترنت", "مدیریت Wi-Fi، اتصال سیمی و شبکه‌های ذخیره‌شده.")
        wifi = Gtk.Switch()
        wifi.set_valign(Gtk.Align.CENTER)
        wifi.set_active(self.read_wifi_state())
        wifi.connect("notify::active", self.on_wifi_toggled)
        self.settings_widgets["wifi"] = wifi
        wifi_card = self.make_setting_card(
            "network-wireless-symbolic", "Wi-Fi",
            "روشن یا خاموش‌کردن آداپتور بی‌سیم", wifi
        )
        scan = Gtk.Button(label="جست‌وجوی شبکه‌ها")
        scan.add_css_class("primary")
        scan.connect("clicked", lambda *_: self.scan_wifi_networks())
        wifi_card.append(scan)
        self.settings_network_status = self.small_label(self.read_network_summary())
        wifi_card.append(self.settings_network_status)
        page.append(wifi_card)
        page.append(self.make_action_card(
            "network-wired-symbolic", "مدیریت اتصال‌ها",
            "اتصال‌های Wi-Fi و Ethernet و تنظیمات ذخیره‌شده را ببین.",
            "باز کردن مدیریت شبکه", lambda: self.launch_tool(["nm-connection-editor"])
        ))
        return page

    def make_bluetooth_settings(self):
        page = self.settings_section("بلوتوث و دستگاه‌ها", "مدیریت دستگاه‌های نزدیک و اتصال‌های بلوتوث.")
        available, powered = self.read_bluetooth_state()
        control = Gtk.Switch()
        control.set_valign(Gtk.Align.CENTER)
        control.set_active(powered)
        control.set_sensitive(available)
        control.connect("notify::active", self.on_bluetooth_toggled)
        self.settings_widgets["bluetooth"] = control
        card = self.make_setting_card(
            "bluetooth-symbolic", "Bluetooth",
            "روشن یا خاموش‌کردن آداپتور بلوتوث", control
        )
        card.append(self.small_label(
            "آداپتور در این دستگاه شناسایی شد." if available
            else "در این ماشین مجازی آداپتور بلوتوث در دسترس نیست."
        ))
        page.append(card)
        page.append(self.make_action_card(
            "input-mouse-symbolic", "دستگاه‌های متصل",
            "هدفون، ماوس و صفحه‌کلیدهای بلوتوثی را مدیریت کن.",
            "باز کردن مدیریت Bluetooth", lambda: self.launch_tool(["blueman-manager"])
        ))
        return page

    def make_sound_settings(self):
        page = self.settings_section("صدا", "بلندی صدا و دستگاه‌های ورودی و خروجی را کنترل کن.")
        volume = Gtk.Scale.new_with_range(Gtk.Orientation.HORIZONTAL, 0, 100, 2)
        volume.set_draw_value(True)
        volume.set_value_pos(Gtk.PositionType.RIGHT)
        volume.set_hexpand(True)
        volume.set_value(self.read_volume())
        volume.connect("value-changed", self.on_volume_changed)
        page.append(self.make_setting_card(
            "audio-volume-high-symbolic", "بلندی صدای خروجی",
            "تنظیم سطح صدای بلندگو یا هدفون", volume
        ))
        page.append(self.make_action_card(
            "audio-card-symbolic", "دستگاه‌های صدا",
            "انتخاب خروجی، میکروفون و کنترل سطح صدا.",
            "باز کردن تنظیمات صدا", lambda: self.launch_tool(["pavucontrol"])
        ))
        return page

    def make_personal_settings(self):
        page = self.settings_section("شخصی‌سازی", "ظاهر روشن یا تیره و میزان حرکت‌های رابط را تنظیم کن.")
        theme_box = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=8)
        light = Gtk.Button(label="روشن")
        light.add_css_class("primary")
        light.connect("clicked", lambda *_: self.set_appearance(False))
        dark = Gtk.Button(label="تیره")
        dark.add_css_class("nav")
        dark.connect("clicked", lambda *_: self.set_appearance(True))
        theme_box.append(light)
        theme_box.append(dark)
        page.append(self.make_setting_card(
            "preferences-desktop-theme-symbolic", "پوستهٔ محیط",
            "پوستهٔ روشن یا تیرهٔ XFCE و آیکون‌های هماهنگ.", theme_box
        ))
        motion = Gtk.Switch()
        motion.set_valign(Gtk.Align.CENTER)
        motion.set_active(self.motion_enabled)
        motion.connect("notify::active", self.on_motion_toggled)
        page.append(self.make_setting_card(
            "preferences-desktop-effects-symbolic", "حرکت‌های نرم",
            "انیمیشن‌های Nova را روشن کن؛ خاموش‌کردن آن مصرف اضافی را کمتر می‌کند.", motion
        ))
        page.append(self.make_action_card(
            "preferences-desktop-wallpaper-symbolic", "پس‌زمینه",
            "پس‌زمینهٔ دسکتاپ را از تنظیمات XFCE تغییر بده.",
            "تنظیم پس‌زمینه", lambda: self.launch_tool(["xfdesktop-settings"])
        ))
        return page

    def make_display_settings(self):
        page = self.settings_section("نمایشگر", "رزولوشن، چیدمان مانیتورها و مقیاس صفحه را تنظیم کن.")
        page.append(self.make_action_card(
            "video-display-symbolic", "تنظیمات نمایشگر",
            "انتخاب رزولوشن، نرخ نوسازی و چیدمان نمایشگرها.",
            "باز کردن تنظیمات نمایشگر", lambda: self.launch_tool(["xfce4-display-settings"])
        ))
        page.append(self.make_action_card(
            "preferences-desktop-display-symbolic", "تنظیمات پنجره‌ها",
            "رفتار پنجره‌ها، تمرکز و جلوه‌های دسکتاپ.",
            "باز کردن تنظیمات پنجره", lambda: self.launch_tool(["xfwm4-settings"])
        ))
        return page

    def make_power_settings(self):
        page = self.settings_section("برق و باتری", "مدیریت مصرف انرژی و رفتار دستگاه هنگام بیکاری.")
        page.append(self.make_action_card(
            "battery-symbolic", "مدیریت انرژی",
            "تنظیم خاموش‌شدن نمایشگر و حالت‌های کم‌مصرف.",
            "تنظیمات انرژی", lambda: self.launch_tool(["xfce4-power-manager-settings"])
        ))
        return page

    def make_input_settings(self):
        page = self.settings_section("ماوس و صفحه‌کلید", "سرعت اشاره‌گر، چیدمان صفحه‌کلید و میان‌برها.")
        page.append(self.make_action_card(
            "input-keyboard-symbolic", "صفحه‌کلید",
            "چیدمان زبان‌ها، تکرار کلید و میان‌برهای صفحه‌کلید.",
            "تنظیم صفحه‌کلید", lambda: self.launch_tool(["xfce4-keyboard-settings"])
        ))
        page.append(self.make_action_card(
            "input-mouse-symbolic", "ماوس و تاچ‌پد",
            "سرعت، شتاب، اسکرول و رفتار کلیک.",
            "تنظیم ماوس", lambda: self.launch_tool(["xfce4-mouse-settings"])
        ))
        return page

    def make_about_settings(self):
        page = self.settings_section("دربارهٔ Nova", "اطلاعات نسخه و ابزارهای نگهداری سیستم.")
        info = Gtk.Label(label="Nova Linux 0.4.0\nDebian 13 • XFCE • مدل محلی Qwen3.5 0.8B\\nمحیط Live آزمایشی؛ نصب روی دیسک در این نسخه فعال نیست.")
        info.set_xalign(0)
        info.set_wrap(True)
        info.add_css_class("chat-notice")
        page.append(info)
        page.append(self.make_action_card(
            "utilities-system-monitor-symbolic", "مدیریت منابع",
            "مصرف پردازنده، حافظه و پردازش‌ها را مشاهده کن.",
            "باز کردن مدیر وظایف", lambda: self.launch_tool(["xfce4-taskmanager"])
        ))
        page.append(self.make_action_card(
            "preferences-system-symbolic", "تنظیمات کامل XFCE",
            "دسترسی به سایر تنظیمات پیشرفتهٔ محیط دسکتاپ.",
            "باز کردن تنظیمات کامل", lambda: self.launch_tool(["xfce4-settings-manager"])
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

'''
src = replace_region(src, '    def make_settings_page(self):\n', '    def small_label(self, text):\n', settings_block)

# Add launch, section-status, and animation preference handlers.
handlers = r'''    def launch_tool(self, command):
        try:
            subprocess.Popen(command)
            if self.settings_status:
                self.settings_status.set_text("برنامه باز شد.")
        except Exception as exc:
            self.set_settings_status(f"برنامه باز نشد: {exc}")

    def on_motion_toggled(self, switch, _pspec):
        self.motion_enabled = switch.get_active()
        self.set_settings_status(
            "حرکت‌های نرم روشن شد." if self.motion_enabled
            else "حرکت‌های رابط کم شد تا مصرف منابع پایین‌تر بیاید."
        )

'''
src = src.replace('    def read_wifi_state(self):\n', handlers + '    def read_wifi_state(self):\n', 1)

shell_path.write_text(src, encoding="utf-8")

# Full-width, standard XFCE panel. p=6 is the canonical bottom position.
panel = r'''<?xml version="1.0" encoding="UTF-8"?>
<channel name="xfce4-panel" version="1.0">
  <property name="configver" type="int" value="2"/>
  <property name="panels" type="array">
    <value type="int" value="1"/>
    <property name="dark-mode" type="bool" value="false"/>
    <property name="panel-1" type="empty">
      <property name="position" type="string" value="p=6;x=0;y=0"/>
      <property name="length" type="uint" value="100"/>
      <property name="length-adjust" type="bool" value="false"/>
      <property name="position-locked" type="bool" value="true"/>
      <property name="mode" type="uint" value="0"/>
      <property name="nrows" type="uint" value="1"/>
      <property name="icon-size" type="uint" value="26"/>
      <property name="size" type="uint" value="52"/>
      <property name="autohide-behavior" type="uint" value="0"/>
      <property name="enter-opacity" type="uint" value="100"/>
      <property name="leave-opacity" type="uint" value="100"/>
      <property name="background-style" type="uint" value="1"/>
      <property name="background-alpha" type="uint" value="94"/>
      <property name="background-color" type="array">
        <value type="uint" value="63736"/>
        <value type="uint" value="64250"/>
        <value type="uint" value="65535"/>
        <value type="uint" value="65535"/>
      </property>
      <property name="plugin-ids" type="array">
        <value type="int" value="1"/><value type="int" value="2"/>
        <value type="int" value="3"/><value type="int" value="4"/>
        <value type="int" value="5"/><value type="int" value="6"/>
        <value type="int" value="7"/><value type="int" value="8"/>
        <value type="int" value="9"/><value type="int" value="10"/>
        <value type="int" value="11"/><value type="int" value="12"/>
        <value type="int" value="13"/><value type="int" value="14"/>
      </property>
    </property>
  </property>
  <property name="plugins" type="empty">
    <property name="plugin-1" type="string" value="whiskermenu">
      <property name="button-title" type="string" value="Nova"/>
      <property name="show-button-title" type="bool" value="false"/>
      <property name="show-menu-icons" type="bool" value="true"/>
      <property name="show-tooltips" type="bool" value="true"/>
    </property>
    <property name="plugin-2" type="string" value="separator">
      <property name="expand" type="bool" value="true"/>
      <property name="style" type="uint" value="0"/>
    </property>
    <property name="plugin-3" type="string" value="launcher">
      <property name="items" type="array"><value type="string" value="nova-computer.desktop"/></property>
    </property>
    <property name="plugin-4" type="string" value="launcher">
      <property name="items" type="array"><value type="string" value="xfce4-web-browser.desktop"/></property>
    </property>
    <property name="plugin-5" type="string" value="launcher">
      <property name="items" type="array"><value type="string" value="xfce4-terminal-emulator.desktop"/></property>
    </property>
    <property name="plugin-6" type="string" value="launcher">
      <property name="items" type="array"><value type="string" value="nova-assistant.desktop"/></property>
    </property>
    <property name="plugin-7" type="string" value="tasklist">
      <property name="grouping" type="uint" value="1"/>
      <property name="show-labels" type="bool" value="false"/>
      <property name="show-handle" type="bool" value="false"/>
      <property name="flat-buttons" type="bool" value="true"/>
      <property name="show-only-minimized" type="bool" value="false"/>
      <property name="include-all-workspaces" type="bool" value="false"/>
      <property name="sort-order" type="uint" value="1"/>
    </property>
    <property name="plugin-8" type="string" value="separator">
      <property name="expand" type="bool" value="true"/>
      <property name="style" type="uint" value="0"/>
    </property>
    <property name="plugin-9" type="string" value="systray">
      <property name="square-icons" type="bool" value="true"/>
      <property name="icon-size" type="uint" value="22"/>
      <property name="single-row" type="bool" value="true"/>
    </property>
    <property name="plugin-10" type="string" value="indicator"/>
    <property name="plugin-11" type="string" value="pulseaudio"/>
    <property name="plugin-12" type="string" value="clock">
      <property name="mode" type="uint" value="2"/>
      <property name="digital-format" type="string" value="%H:%M&#10;%d %b"/>
      <property name="tooltip-format" type="string" value="%A %d %B %Y"/>
    </property>
    <property name="plugin-13" type="string" value="actions"/>
    <property name="plugin-14" type="string" value="showdesktop"/>
  </property>
</channel>
'''
panel_file = INC / "etc/skel/.config/xfce4/xfconf/xfce-perchannel-xml/xfce4-panel.xml"
panel_file.write_text(panel, encoding="utf-8")

# GTK3 CSS for XFCE panel, task buttons, menus and right-click context menus.
gtk_css = r'''/* Nova 0.4.0 — compact Windows-inspired panel styling */
#XfcePanelWindow,
XfcePanelWindow {
  background-color: rgba(248, 251, 255, 0.96);
  border-top: 1px solid rgba(255, 255, 255, 0.95);
}
.xfce4-panel button {
  background-image: none;
  background-color: transparent;
  border: 1px solid transparent;
  border-radius: 11px;
  box-shadow: none;
  padding: 5px 8px;
  margin: 3px 2px;
  color: #35556a;
}
.xfce4-panel button:hover {
  background-image: none;
  background-color: #eaf4fb;
  border-color: #dcebf5;
  box-shadow: none;
}
.xfce4-panel .tasklist button:checked,
.xfce4-panel .tasklist button:active {
  background-image: none;
  background-color: #e2effa;
  border: 1px solid #d0e4f2;
  border-bottom: 3px solid #70a9d0;
  box-shadow: none;
}
.xfce4-panel .tasklist button:checked:hover {
  background-color: #d9eafa;
}
menu, .menu {
  background-color: #ffffff;
  color: #304b5c;
  border: 1px solid #e0e9ef;
  border-radius: 13px;
  padding: 6px;
}
menu menuitem, .menu menuitem {
  padding: 8px 11px;
  border-radius: 9px;
}
menu menuitem:hover, .menu menuitem:hover {
  background-color: #eaf4fb;
  color: #274e68;
}
'''
gtk_css_path = INC / "etc/skel/.config/gtk-3.0/gtk.css"
gtk_css_path.parent.mkdir(parents=True, exist_ok=True)
gtk_css_path.write_text(gtk_css, encoding="utf-8")

# Computer is a real Thunar location shortcut, replacing the generic Home icon.
computer = '''[Desktop Entry]
Version=1.0
Type=Application
Name=Computer
Name[fa]=رایانه
Comment=Browse disks, removable devices and locations
Exec=thunar computer:///
Icon=computer
Terminal=false
Categories=System;FileManager;
'''
(INC / "usr/share/applications/nova-computer.desktop").write_text(computer, encoding="utf-8")
desktop_dir = INC / "etc/skel/Desktop"
desktop_dir.mkdir(parents=True, exist_ok=True)
(desktop_dir / "Computer.desktop").write_text(computer, encoding="utf-8")
for desktop_name in ["Computer.desktop", "Nova-Settings.desktop", "Nova-Assistant.desktop"]:
    f = desktop_dir / desktop_name
    if f.exists():
        f.chmod(0o755)
(INC / "usr/share/applications/nova-computer.desktop").chmod(0o644)

# Setup script force-loads the same panel configuration into the live user's
# XFConf profile before restarting the panel, avoiding the disappearing-dock issue.
desktop_setup = r'''#!/bin/sh
set -eu
WALL=/usr/share/backgrounds/nova/nova-wallpaper.svg
PANEL_SOURCE=/etc/nova/xfce4-panel.xml
sleep 5

mkdir -p "$HOME/.config/xfce4/xfconf/xfce-perchannel-xml" "$HOME/.config/gtk-3.0"
if [ -f "$PANEL_SOURCE" ]; then
  cp -f "$PANEL_SOURCE" "$HOME/.config/xfce4/xfconf/xfce-perchannel-xml/xfce4-panel.xml"
fi
if [ -f /etc/skel/.config/gtk-3.0/gtk.css ]; then
  cp -f /etc/skel/.config/gtk-3.0/gtk.css "$HOME/.config/gtk-3.0/gtk.css"
fi

if command -v xfconf-query >/dev/null 2>&1; then
  KEYS=$(xfconf-query -c xfce4-desktop -l 2>/dev/null || true)
  FOUND=0
  for key in $(printf '%s\n' "$KEYS" | grep '/last-image$' || true); do
    xfconf-query -c xfce4-desktop -p "$key" -s "$WALL" 2>/dev/null || true
    FOUND=1
  done
  for key in $(printf '%s\n' "$KEYS" | grep '/image-style$' || true); do
    xfconf-query -c xfce4-desktop -p "$key" -s 5 2>/dev/null || true
  done
  if [ "$FOUND" -eq 0 ]; then
    MONITORS=$(xrandr --query 2>/dev/null | awk '$2 == "connected" {print $1}')
    for monitor in $MONITORS; do
      base="/backdrop/screen0/monitor$monitor/workspace0"
      xfconf-query -c xfce4-desktop -p "$base/last-image" --create -t string -s "$WALL" 2>/dev/null || true
      xfconf-query -c xfce4-desktop -p "$base/image-style" --create -t int -s 5 2>/dev/null || true
    done
  fi
  xfconf-query -c xfce4-desktop -p /desktop-icons/file-icons/show-filesystem --create -t bool -s false 2>/dev/null || true
  xfconf-query -c xfce4-desktop -p /desktop-icons/file-icons/show-removable --create -t bool -s false 2>/dev/null || true
  xfconf-query -c xfce4-desktop -p /desktop-icons/file-icons/show-home --create -t bool -s false 2>/dev/null || true
  xfconf-query -c xfce4-desktop -p /desktop-icons/file-icons/show-trash --create -t bool -s true 2>/dev/null || true
fi

# Reload the configured panel once XFCE has completed its first-session setup.
if command -v xfce4-panel >/dev/null 2>&1; then
  xfce4-panel --restart >/dev/null 2>&1 || true
fi
'''
setup_path = INC / "usr/lib/nova/desktop-setup.sh"
setup_path.write_text(desktop_setup, encoding="utf-8")
setup_path.chmod(0o755)

# Add the authoritative panel config to /etc/nova; the Live hook installs it.
etc_nova = INC / "etc/nova"
etc_nova.mkdir(parents=True, exist_ok=True)
(etc_nova / "xfce4-panel.xml").write_text(panel, encoding="utf-8")

# Version and model-service resource caps.
llm_service = INC / "usr/lib/systemd/system/nova-llm.service"
service = llm_service.read_text(encoding="utf-8")
service = service.replace("--ctx-size 2048 --threads 2 --threads-batch 2 --parallel 1 --n-predict 160",
                          "--ctx-size 1536 --threads 2 --threads-batch 1 --parallel 1 --n-predict 128")
service = service.replace("CPUQuota=100%", "CPUQuota=80%", 1)
service = service.replace("MemoryMax=1536M", "MemoryMax=1280M", 1)
llm_service.write_text(service, encoding="utf-8")
agent_service = INC / "usr/lib/systemd/system/nova-agent.service"
if agent_service.exists():
    s = agent_service.read_text(encoding="utf-8").replace("CPUQuota=100%", "CPUQuota=60%").replace("MemoryMax=256M", "MemoryMax=192M")
    agent_service.write_text(s, encoding="utf-8")

print("Nova 0.4.0 UI, taskbar, Computer shortcut, settings hub, motion controls and panel config updated.")

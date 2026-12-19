from pathlib import Path
import re

ROOT = Path("/data/workspace/nova-linux")
inc = ROOT / "config/includes.chroot"

# --- Replace the existing assistant stylesheet and upgrade the launcher/settings UI. ---
shell_path = inc / "usr/lib/nova/shell.py"
src = shell_path.read_text(encoding="utf-8")

css = r'''CSS = b"""
window { background: #f3f8fb; color: #233446; }
window.nova-main { background: #f3f8fb; }
window.launcher-window, window.notice-window { background: transparent; box-shadow: none; }
button { border-radius: 14px; padding: 9px 13px; font-weight: 600; }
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
.settings-card { background: #ffffff; border: 1px solid #e1eaf0; border-radius: 20px; padding: 16px; }
.settings-heading { color: #315967; font-size: 16px; font-weight: 800; }
.settings-description { color: #7a909d; font-size: 12px; }
.settings-icon { background: #e8f4f3; color: #397078; border-radius: 14px; padding: 9px; font-size: 18px; }
.settings-section { color: #567583; font-size: 13px; font-weight: 800; }
switch { min-width: 48px; }
scale trough { background: #e2edf2; border-radius: 99px; min-height: 6px; }
scale highlight { background: #83b9aa; border-radius: 99px; }
scale slider { background: #ffffff; border: 1px solid #bdd4d6; min-width: 18px; min-height: 18px; }
"""'''

start = src.index('CSS = b"""')
end = src.index('\n"""', start + len('CSS = b"""')) + len('\n"""')
src = src[:start] + css + src[end:]

def replace_region(text, start_marker, end_marker, replacement):
    a = text.index(start_marker)
    b = text.index(end_marker, a)
    return text[:a] + replacement + text[b:]

launcher_block = r'''    def make_launcher(self):
        self.launcher = Gtk.ApplicationWindow(application=self, title="Nova Launcher")
        self.launcher.add_css_class("launcher-window")
        self.launcher.set_decorated(False)
        self.launcher.set_resizable(False)
        self.launcher.set_default_size(44, 44)
        self.launcher.set_hide_on_close(True)
        button = Gtk.Button(label="✦")
        button.add_css_class("orb")
        button.set_tooltip_text("برای نمایش Nova، نشانگر را به لبهٔ بالای صفحه ببر")
        button.connect("clicked", lambda *_: self.open_main())
        self.launcher.set_child(button)
        self.launcher.present()
        self.launcher.set_opacity(0.0)
        GLib.timeout_add(180, self.position_launcher)

    def position_launcher(self):
        if not self.launcher:
            return GLib.SOURCE_REMOVE
        width, _height = screen_geometry()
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
        self.launcher.set_opacity(1.0 if reveal else 0.0)
        move_x11_window("Nova Launcher", max(4, (width - 44) // 2), 5, 44, 44)
        return GLib.SOURCE_CONTINUE

'''
src = replace_region(src, '    def make_launcher(self):\n', '    def make_notice(self):\n', launcher_block)

settings_block = r'''    def make_settings_page(self):
        scroller = Gtk.ScrolledWindow()
        scroller.set_policy(Gtk.PolicyType.NEVER, Gtk.PolicyType.AUTOMATIC)
        scroller.set_hexpand(True)
        scroller.set_vexpand(True)
        body = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=14)
        body.set_margin_top(4)
        body.set_margin_bottom(12)
        body.set_margin_start(4)
        body.set_margin_end(4)
        scroller.set_child(body)

        heading = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=4)
        title = Gtk.Label(label="تنظیمات دستگاه")
        title.add_css_class("title")
        title.set_halign(Gtk.Align.START)
        heading.append(title)
        desc = Gtk.Label(label="شبکه، بلوتوث، صدا و ظاهر محیط Nova را از اینجا کنترل کن.")
        desc.add_css_class("subtitle")
        desc.set_halign(Gtk.Align.START)
        desc.set_wrap(True)
        heading.append(desc)
        body.append(heading)

        grid = Gtk.Grid()
        grid.set_column_spacing(12)
        grid.set_row_spacing(12)
        grid.set_column_homogeneous(True)
        body.append(grid)

        # Wi-Fi
        wifi_control = Gtk.Switch()
        wifi_control.set_valign(Gtk.Align.CENTER)
        wifi_control.set_active(self.read_wifi_state())
        wifi_control.connect("notify::active", self.on_wifi_toggled)
        self.settings_widgets["wifi"] = wifi_control
        wifi_card = self.make_setting_card(
            "◉", "Wi-Fi", "روشن یا خاموش کردن ارتباط بی‌سیم", wifi_control
        )
        wifi_scan = Gtk.Button(label="جست‌وجوی شبکه‌ها")
        wifi_scan.add_css_class("primary")
        wifi_scan.connect("clicked", lambda *_: self.scan_wifi_networks())
        wifi_card.append(wifi_scan)
        grid.attach(wifi_card, 0, 0, 1, 1)

        # Bluetooth
        bt_control = Gtk.Switch()
        bt_control.set_valign(Gtk.Align.CENTER)
        bt_available, bt_powered = self.read_bluetooth_state()
        bt_control.set_active(bt_powered)
        bt_control.set_sensitive(bt_available)
        bt_control.connect("notify::active", self.on_bluetooth_toggled)
        self.settings_widgets["bluetooth"] = bt_control
        bt_card = self.make_setting_card(
            "ᛒ", "Bluetooth",
            "اتصال به هدفون، ماوس و دستگاه‌های نزدیک", bt_control
        )
        if not bt_available:
            bt_card.append(self.small_label("در این ماشین مجازی آداپتور بلوتوث پیدا نشد."))
        else:
            bt_card.append(self.small_label("مدیریت آداپتور بلوتوث محلی"))
        grid.attach(bt_card, 1, 0, 1, 1)

        # Volume
        volume = Gtk.Scale.new_with_range(Gtk.Orientation.HORIZONTAL, 0, 100, 5)
        volume.set_draw_value(True)
        volume.set_value_pos(Gtk.PositionType.RIGHT)
        volume.set_hexpand(True)
        volume.set_value(self.read_volume())
        volume.connect("value-changed", self.on_volume_changed)
        volume_card = self.make_setting_card(
            "♫", "صدا", "تنظیم بلندی صدای خروجی", volume
        )
        grid.attach(volume_card, 0, 1, 1, 1)

        # Appearance
        theme_box = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=8)
        light = Gtk.Button(label="روشن")
        light.add_css_class("primary")
        light.connect("clicked", lambda *_: self.set_appearance(False))
        dark = Gtk.Button(label="تیره")
        dark.add_css_class("nav")
        dark.connect("clicked", lambda *_: self.set_appearance(True))
        theme_box.append(light)
        theme_box.append(dark)
        appearance_card = self.make_setting_card(
            "☼", "ظاهر محیط", "انتخاب پوستهٔ روشن یا تیره", theme_box
        )
        grid.attach(appearance_card, 1, 1, 1, 1)

        # Network status and system settings
        network_card = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=8)
        network_card.add_css_class("settings-card")
        network_title = Gtk.Label(label="وضعیت اتصال")
        network_title.add_css_class("settings-heading")
        network_title.set_halign(Gtk.Align.START)
        network_card.append(network_title)
        self.settings_network_status = self.small_label(self.read_network_summary())
        self.settings_network_status.set_halign(Gtk.Align.START)
        self.settings_network_status.set_wrap(True)
        network_card.append(self.settings_network_status)
        refresh = Gtk.Button(label="به‌روزرسانی وضعیت")
        refresh.add_css_class("nav")
        refresh.connect("clicked", lambda *_: self.refresh_device_status())
        network_card.append(refresh)
        grid.attach(network_card, 0, 2, 1, 1)

        system_card = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=8)
        system_card.add_css_class("settings-card")
        system_title = Gtk.Label(label="تنظیمات بیشتر")
        system_title.add_css_class("settings-heading")
        system_title.set_halign(Gtk.Align.START)
        system_card.append(system_title)
        system_desc = self.small_label("نمایشگر، صفحه‌کلید، ماوس، انرژی و دستگاه‌های جانبی")
        system_desc.set_halign(Gtk.Align.START)
        system_desc.set_wrap(True)
        system_card.append(system_desc)
        system_button = Gtk.Button(label="باز کردن تنظیمات سیستم")
        system_button.add_css_class("primary")
        system_button.connect("clicked", lambda *_: self.open_system_settings())
        system_card.append(system_button)
        grid.attach(system_card, 1, 2, 1, 1)

        self.settings_status = Gtk.Label(label="تنظیمات محلی دستگاه")
        self.settings_status.add_css_class("dim")
        self.settings_status.set_halign(Gtk.Align.START)
        body.append(self.settings_status)
        return scroller

    def make_setting_card(self, symbol, title_text, description, control):
        card = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=11)
        card.add_css_class("settings-card")
        row = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=10)
        icon = Gtk.Label(label=symbol)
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

    def small_label(self, text):
        label = Gtk.Label(label=text)
        label.add_css_class("settings-description")
        label.set_xalign(0)
        label.set_wrap(True)
        return label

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
            return result.stdout.strip().replace(":", " • ") or "وضعیت شبکه در دسترس نیست."
        except Exception:
            return "NetworkManager در دسترس نیست."

    def _toggle_done(self, switch, success, message, kind):
        switch.set_sensitive(True)
        if not success:
            switch.set_active(not switch.get_active())
        if self.settings_status:
            self.settings_status.set_text(message)
        if kind == "wifi" and hasattr(self, "settings_network_status"):
            self.settings_network_status.set_text(self.read_network_summary())
        return GLib.SOURCE_REMOVE

    def on_wifi_toggled(self, switch, _pspec):
        if not switch.get_sensitive():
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
                message = "Wi-Fi روشن شد." if enabled else "Wi-Fi خاموش شد."
                if not success:
                    message = result.stderr.strip() or "تغییر وضعیت Wi-Fi ممکن نشد."
            except Exception as exc:
                success, message = False, str(exc)
            GLib.idle_add(self._toggle_done, switch, success, message, "wifi")
        threading.Thread(target=worker, daemon=True).start()

    def on_bluetooth_toggled(self, switch, _pspec):
        if not switch.get_sensitive():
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
                message = "Bluetooth روشن شد." if enabled else "Bluetooth خاموش شد."
                if not success:
                    message = (result.stderr or result.stdout).strip() or "تغییر وضعیت Bluetooth ممکن نشد."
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
            self.settings_status.set_text("در حال جست‌وجوی شبکه‌های بی‌سیم…")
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
                lines = [line.replace("\\\:", ":") for line in result.stdout.splitlines() if line.strip()]
                text = "\n".join(lines[:18]) if lines else "شبکه‌ای پیدا نشد."
                GLib.idle_add(self.show_settings_dialog, "شبکه‌های Wi-Fi", text)
                GLib.idle_add(self.set_settings_status, "جست‌وجوی شبکه‌ها تمام شد.")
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
        close = Gtk.Button(label="بستن")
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
        if self.settings_network_status:
            self.settings_network_status.set_text(self.read_network_summary())
        if "wifi" in self.settings_widgets:
            self.settings_widgets["wifi"].set_active(self.read_wifi_state())
        available, powered = self.read_bluetooth_state()
        if "bluetooth" in self.settings_widgets:
            self.settings_widgets["bluetooth"].set_sensitive(available)
            self.settings_widgets["bluetooth"].set_active(powered)
        self.set_settings_status("وضعیت دستگاه به‌روزرسانی شد.")
        return GLib.SOURCE_REMOVE

    def set_appearance(self, dark):
        theme = "Adwaita-dark" if dark else "Adwaita"
        icon_theme = "Papirus-Dark" if dark else "Papirus"
        def worker():
            ok = True
            try:
                for prop, value in (("/Net/ThemeName", theme), ("/Net/IconThemeName", icon_theme)):
                    result = subprocess.run(
                        ["xfconf-query", "-c", "xsettings", "-p", prop, "-s", value],
                        capture_output=True, text=True, timeout=3
                    )
                    if result.returncode != 0:
                        subprocess.run(
                            ["xfconf-query", "-c", "xsettings", "-p", prop,
                             "--create", "-t", "string", "-s", value],
                            capture_output=True, text=True, timeout=3
                        )
            except Exception:
                ok = False
            GLib.idle_add(self.set_settings_status,
                          "ظاهر محیط به‌روزرسانی شد." if ok else "تغییر ظاهر محیط ممکن نشد.")
        threading.Thread(target=worker, daemon=True).start()

    def open_system_settings(self):
        try:
            subprocess.Popen(["xfce4-settings-manager"])
        except Exception as exc:
            self.set_settings_status(f"تنظیمات سیستم باز نشد: {exc}")

'''
src = replace_region(src, '    def make_settings_page(self):\n', '    def add_message(self, role, text):\n', settings_block)

# Ensure the new switches have a storage dictionary.
src = src.replace('        self.status_label = None\n', '        self.status_label = None\n        self.settings_widgets = {}\n        self.settings_status = None\n', 1)
src = src.replace('        self.main_window = Gtk.ApplicationWindow(application=self, title="Nova Linux • دستیار محلی")\n', '        self.main_window = Gtk.ApplicationWindow(application=self, title="Nova Linux • دستیار محلی")\n        self.main_window.add_css_class("nova-main")\n', 1)
src = src.replace('            ("تنظیمات Nova", "settings"),', '            ("تنظیمات دستگاه", "settings"),', 1)
shell_path.write_text(src, encoding="utf-8")

# --- Modern pastel wallpaper (SVG; no raster dependency needed). ---
wallpaper = r'''<svg xmlns="http://www.w3.org/2000/svg" width="1920" height="1080" viewBox="0 0 1920 1080">
<defs>
 <linearGradient id="base" x1="0" y1="0" x2="1" y2="1">
  <stop offset="0" stop-color="#e7f8ed"/>
  <stop offset=".48" stop-color="#e8f2ff"/>
  <stop offset="1" stop-color="#ffebf2"/>
 </linearGradient>
 <linearGradient id="glass" x1="0" y1="0" x2="1" y2="1">
  <stop offset="0" stop-color="#ffffff" stop-opacity=".64"/>
  <stop offset="1" stop-color="#ffffff" stop-opacity=".08"/>
 </linearGradient>
 <radialGradient id="mint"><stop stop-color="#aee9ca" stop-opacity=".94"/><stop offset="1" stop-color="#aee9ca" stop-opacity="0"/></radialGradient>
 <radialGradient id="blue"><stop stop-color="#acd2fa" stop-opacity=".90"/><stop offset="1" stop-color="#acd2fa" stop-opacity="0"/></radialGradient>
 <radialGradient id="pink"><stop stop-color="#f8bfd4" stop-opacity=".90"/><stop offset="1" stop-color="#f8bfd4" stop-opacity="0"/></radialGradient>
 <filter id="blur"><feGaussianBlur stdDeviation="42"/></filter>
 <filter id="soft"><feGaussianBlur stdDeviation="3"/></filter>
</defs>
<rect width="1920" height="1080" fill="url(#base)"/>
<g filter="url(#blur)">
 <ellipse cx="320" cy="210" rx="520" ry="420" fill="url(#mint)"/>
 <ellipse cx="1500" cy="240" rx="620" ry="470" fill="url(#blue)"/>
 <ellipse cx="1120" cy="1000" rx="700" ry="480" fill="url(#pink)"/>
 <ellipse cx="920" cy="450" rx="520" ry="430" fill="#ffffff" opacity=".50"/>
</g>
<g fill="none" stroke="#ffffff" stroke-opacity=".44" stroke-width="2">
 <path d="M-80 810 C250 520 520 550 810 760 S1390 1010 2020 510"/>
 <path d="M-80 890 C250 600 520 630 810 840 S1390 1090 2020 590" stroke-opacity=".24"/>
 <path d="M-80 730 C250 440 520 470 810 680 S1390 930 2020 430" stroke-opacity=".24"/>
</g>
<g transform="translate(1450 355)">
 <circle r="250" fill="url(#glass)" stroke="#ffffff" stroke-opacity=".70" stroke-width="2"/>
 <circle r="194" fill="none" stroke="#ffffff" stroke-opacity=".48" stroke-width="2"/>
 <circle r="130" fill="none" stroke="#ffffff" stroke-opacity=".40" stroke-width="2"/>
 <path d="M0 -172 C35 -52 52 -35 172 0 C52 35 35 52 0 172 C-35 52 -52 35 -172 0 C-52 -35 -35 -52 0 -172Z" fill="#ffffff" fill-opacity=".72"/>
 <circle r="28" fill="#ffffff" fill-opacity=".65"/>
</g>
<g fill="#ffffff" opacity=".30">
 <rect x="160" y="130" width="330" height="210" rx="42"/>
 <rect x="225" y="385" width="210" height="24" rx="12"/>
 <rect x="225" y="430" width="145" height="18" rx="9"/>
 <rect x="1440" y="735" width="300" height="150" rx="36"/>
</g>
</svg>
'''
(inc / "usr/share/backgrounds/nova/nova-wallpaper.svg").write_text(wallpaper, encoding="utf-8")

# --- Windows 11-inspired XFCE panel: center app dock, right system tray/clock. ---
panel = r'''<?xml version="1.0" encoding="UTF-8"?>
<channel name="xfce4-panel" version="1.0">
  <property name="configver" type="int" value="2"/>
  <property name="panels" type="array">
    <value type="int" value="1"/>
    <property name="dark-mode" type="bool" value="false"/>
    <property name="panel-1" type="empty">
      <property name="position" type="string" value="p=7;x=0;y=0"/>
      <property name="length" type="uint" value="100"/>
      <property name="length-adjust" type="bool" value="false"/>
      <property name="position-locked" type="bool" value="true"/>
      <property name="icon-size" type="uint" value="28"/>
      <property name="size" type="uint" value="54"/>
      <property name="background-style" type="uint" value="1"/>
      <property name="background-color" type="string" value="#f8fbff"/>
      <property name="background-alpha" type="uint" value="94"/>
      <property name="plugin-ids" type="array">
        <value type="int" value="1"/><value type="int" value="2"/>
        <value type="int" value="3"/><value type="int" value="4"/>
        <value type="int" value="5"/><value type="int" value="6"/>
        <value type="int" value="7"/><value type="int" value="8"/>
        <value type="int" value="9"/><value type="int" value="10"/>
        <value type="int" value="11"/><value type="int" value="12"/>
      </property>
    </property>
  </property>
  <property name="plugins" type="empty">
    <property name="plugin-1" type="string" value="whiskermenu"/>
    <property name="plugin-2" type="string" value="separator">
      <property name="expand" type="bool" value="true"/>
      <property name="style" type="uint" value="0"/>
    </property>
    <property name="plugin-3" type="string" value="launcher">
      <property name="items" type="array"><value type="string" value="xfce4-web-browser.desktop"/></property>
    </property>
    <property name="plugin-4" type="string" value="launcher">
      <property name="items" type="array"><value type="string" value="xfce4-terminal-emulator.desktop"/></property>
    </property>
    <property name="plugin-5" type="string" value="launcher">
      <property name="items" type="array"><value type="string" value="Nova-Settings.desktop"/></property>
    </property>
    <property name="plugin-6" type="string" value="docklike"/>
    <property name="plugin-7" type="string" value="separator">
      <property name="expand" type="bool" value="true"/>
      <property name="style" type="uint" value="0"/>
    </property>
    <property name="plugin-8" type="string" value="systray">
      <property name="square-icons" type="bool" value="true"/>
    </property>
    <property name="plugin-9" type="string" value="indicator"/>
    <property name="plugin-10" type="string" value="pulseaudio"/>
    <property name="plugin-11" type="string" value="clock">
      <property name="mode" type="uint" value="2"/>
      <property name="digital-format" type="string" value="%H:%M&#10;%d %b"/>
      <property name="tooltip-format" type="string" value="%A %d %B %Y"/>
    </property>
    <property name="plugin-12" type="string" value="showdesktop"/>
  </property>
</channel>
'''
skel_panel = inc / "etc/skel/.config/xfce4/xfconf/xfce-perchannel-xml/xfce4-panel.xml"
skel_panel.parent.mkdir(parents=True, exist_ok=True)
skel_panel.write_text(panel, encoding="utf-8")

# --- Desktop Settings shortcut replaces the File System desktop icon. ---
desktop = inc / "etc/skel/Desktop"
desktop.mkdir(parents=True, exist_ok=True)
settings_entry = '''[Desktop Entry]
Version=1.0
Type=Application
Name=تنظیمات سیستم
Name[en]=System Settings
Comment=Wi-Fi, Bluetooth, sound, display and personalization
Exec=xfce4-settings-manager
Icon=preferences-system
Terminal=false
Categories=Settings;X-XFCE-SettingsDialog;
'''
(desktop / "Nova-Settings.desktop").write_text(settings_entry, encoding="utf-8")

# --- Setup script: apply background to the actual monitor XFCE creates at login;
# hide the filesystem/removable-drive desktop icons.
setup = r'''#!/bin/sh
set -eu
WALL="/usr/share/backgrounds/nova/nova-wallpaper.svg"
sleep 3
if command -v xfconf-query >/dev/null 2>&1; then
  for key in $(xfconf-query -c xfce4-desktop -l 2>/dev/null | grep '/last-image$' || true); do
    xfconf-query -c xfce4-desktop -p "$key" -s "$WALL" 2>/dev/null || true
  done
  for key in $(xfconf-query -c xfce4-desktop -l 2>/dev/null | grep '/image-style$' || true); do
    xfconf-query -c xfce4-desktop -p "$key" -s 5 2>/dev/null || true
  done
  xfconf-query -c xfce4-desktop -p /desktop-icons/file-icons/show-filesystem --create -t bool -s false 2>/dev/null || true
  xfconf-query -c xfce4-desktop -p /desktop-icons/file-icons/show-removable --create -t bool -s false 2>/dev/null || true
  xfconf-query -c xfce4-desktop -p /desktop-icons/file-icons/show-home --create -t bool -s true 2>/dev/null || true
  xfconf-query -c xfce4-desktop -p /desktop-icons/file-icons/show-trash --create -t bool -s true 2>/dev/null || true
fi
'''
(inc / "usr/lib/nova/desktop-setup.sh").write_text(setup, encoding="utf-8")

autostart = inc / "etc/xdg/autostart/nova-desktop-setup.desktop"
autostart.write_text('''[Desktop Entry]
Type=Application
Name=Nova Desktop Setup
Exec=/usr/lib/nova/desktop-setup.sh
Terminal=false
OnlyShowIn=XFCE;
X-GNOME-Autostart-enabled=true
''', encoding="utf-8")

# Update desktop icon theme to a consistent modern Papirus look; light theme by default.
xsettings = inc / "etc/skel/.config/xfce4/xfconf/xfce-perchannel-xml/xsettings.xml"
xsettings.write_text('''<?xml version="1.0" encoding="UTF-8"?>
<channel name="xsettings" version="1.0">
  <property name="Net" type="empty">
    <property name="ThemeName" type="string" value="Adwaita"/>
    <property name="IconThemeName" type="string" value="Papirus"/>
    <property name="EnableEventSounds" type="bool" value="false"/>
    <property name="EnableInputFeedbackSounds" type="bool" value="false"/>
  </property>
  <property name="Xft" type="empty">
    <property name="Antialias" type="int" value="1"/>
    <property name="Hinting" type="int" value="1"/>
    <property name="HintStyle" type="string" value="hintslight"/>
    <property name="RGBA" type="string" value="rgb"/>
  </property>
  <property name="Gtk" type="empty">
    <property name="FontName" type="string" value="Vazirmatn 10"/>
    <property name="MonospaceFontName" type="string" value="DejaVu Sans Mono 10"/>
    <property name="CursorThemeName" type="string" value="Adwaita"/>
    <property name="CursorSize" type="int" value="24"/>
  </property>
</channel>
''', encoding="utf-8")

# Add packages for a modern panel, taskbar, Bluetooth, network and sound controls.
lists = ROOT / "distro/live-build/config/package-lists"
assistant = lists / "nova-assistant.list.chroot"
text = assistant.read_text(encoding="utf-8")
for pkg in ["xdotool", "pulseaudio-utils"]:
    if pkg not in text.splitlines():
        text += pkg + "\n"
assistant.write_text(text, encoding="utf-8")

desktop_list = lists / "nova-desktop.list.chroot"
text = desktop_list.read_text(encoding="utf-8")
for pkg in ["adwaita-icon-theme", "xfce4-whiskermenu-plugin", "xfce4-docklike-plugin",
            "xfce4-pulseaudio-plugin", "xfce4-indicator-plugin", "blueman", "bluez", "rfkill"]:
    if pkg not in text.splitlines():
        text += pkg + "\n"
desktop_list.write_text(text, encoding="utf-8")

# Update the live build name and ISO volume.
auto = ROOT / "distro/live-build/auto/config"
text = auto.read_text(encoding="utf-8")
text = text.replace("nova-linux-0.2.2-amd64", "nova-linux-0.3.0-amd64")
text = text.replace("Nova Linux Preview 0.2.2", "Nova Linux Preview 0.3.0")
text = text.replace("NOVA_LINUX_022", "NOVA_LINUX_030")
auto.write_text(text, encoding="utf-8")

print("Modern UI sources, settings shortcut, wallpaper, panel config and package lists updated.")

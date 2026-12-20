#!/usr/bin/python3
"""MAHVA Quick Settings: compact glass panel for network, audio, date and notifications."""
import datetime
import subprocess
import threading
import gi

gi.require_version("Gtk", "4.0")
from gi.repository import Gtk, Gdk, GLib
from i18n import tr, is_rtl
from user_settings import load_settings
from appearance import read_mode, apply_mode, is_dark

CSS = b"""
window { background: transparent; color: #23364e; }
.quick-shell { background: rgba(245,250,255,.97); border: 1px solid rgba(255,255,255,.95); border-radius: 24px; padding: 18px; }
.quick-title { color: #264968; font-size: 21px; font-weight: 800; }
.quick-time { color: #24577c; font-size: 32px; font-weight: 800; }
.quick-date { color: #71899d; font-size: 12px; }
.quick-card { background: #eaf3fb; border: 1px solid #dceaf5; border-radius: 17px; padding: 12px; }
.quick-card:hover { background: #e1effb; border-color: #c9e0f3; }
.quick-card.active { background: #d7edff; border-color: #b7daf5; }
.quick-card.dark { background: #263d5a; border-color: #3a5575; color: #edf5ff; }
.quick-label { color: #315b77; font-size: 13px; font-weight: 700; }
.quick-sub { color: #7790a3; font-size: 11px; }
button { border-radius: 12px; padding: 7px 10px; }
button.flat { background: transparent; border: 1px solid transparent; }
button.flat:hover { background: #e4f0fb; }
calendar { background: #ffffff; border: 1px solid #e1ebf3; border-radius: 15px; padding: 7px; }
scale trough { background: #dce8f1; border-radius: 99px; min-height: 6px; }
scale highlight { background: #67acd8; border-radius: 99px; }
scale slider { background: #ffffff; border: 1px solid #c1d9e8; min-width: 17px; min-height: 17px; }
"""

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

def run(args, timeout=4):
    try:
        return subprocess.run(args, capture_output=True, text=True, timeout=timeout)
    except Exception:
        return None

def radio_state(field):
    result = run(["nmcli", "-t", "-f", field, "radio"])
    return bool(result and result.returncode == 0 and result.stdout.strip().lower() == "enabled")

def bt_state():
    result = run(["bluetoothctl", "show"])
    if not result or result.returncode != 0 or "No default controller" in result.stdout:
        return False, False
    return True, "Powered: yes" in result.stdout

class QuickSettings(Gtk.Application):
    def __init__(self):
        super().__init__(application_id="org.nova.linux.QuickSettings")
        self.connect("activate", self.activate)
        self.window = None
        self.mode = read_mode()
        self.status = None
        self.wifi_switch = None
        self.bt_switch = None
        self.dnd_switch = None
        self._busy = False
        self.motion_enabled = bool(load_settings().get("animations", True))

    def activate(self, _app):
        if self.window:
            self.window.present()
            return
        self.provider = Gtk.CssProvider()
        self.apply_theme_css()
        Gtk.StyleContext.add_provider_for_display(
            Gdk.Display.get_default(), self.provider, Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION
        )
        self.build_window()
    def apply_theme_css(self):
        if getattr(self, "provider", None):
            self.provider.load_from_data(CSS + (DARK_CSS if is_dark(self.mode) else b""))

    def build_window(self):
        self.window = Gtk.ApplicationWindow(application=self, title="MAHVA Quick Settings")
        self.window.set_decorated(False)
        self.window.set_resizable(False)
        self.window.set_default_size(382, 620)
        self.window.add_css_class("quick-window")
        self.window.connect("close-request", lambda *_: (self.window.set_visible(False), True)[1])

        root = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=12)
        root.set_margin_top(16)
        root.set_margin_bottom(16)
        root.set_margin_start(16)
        root.set_margin_end(16)
        root.add_css_class("quick-shell")
        if is_dark(self.mode):
            root.add_css_class("dark-mode")
        root.set_direction(Gtk.TextDirection.RTL if is_rtl() else Gtk.TextDirection.LTR)
        self.window.set_child(root)

        top = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=8)
        labels = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=1)
        title = Gtk.Label(label=tr('مرکز کنترل'))
        title.add_css_class("quick-title")
        title.set_halign(Gtk.Align.START)
        labels.append(title)
        self.date_label = Gtk.Label(label="")
        self.date_label.add_css_class("quick-date")
        self.date_label.set_halign(Gtk.Align.START)
        labels.append(self.date_label)
        top.append(labels)
        spacer = Gtk.Box()
        spacer.set_hexpand(True)
        top.append(spacer)
        close = Gtk.Button(label="×")
        close.add_css_class("flat")
        close.set_tooltip_text(tr('بستن'))
        close.connect("clicked", lambda *_: self.window.set_visible(False))
        top.append(close)
        root.append(top)

        clock = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=1)
        self.time_label = Gtk.Label(label="")
        self.time_label.add_css_class("quick-time")
        self.time_label.set_halign(Gtk.Align.START)
        clock.append(self.time_label)
        self.network_label = Gtk.Label(label=self.network_status())
        self.network_label.add_css_class("quick-sub")
        self.network_label.set_halign(Gtk.Align.START)
        clock.append(self.network_label)
        root.append(clock)

        grid = Gtk.Grid(column_spacing=9, row_spacing=9)
        grid.set_column_homogeneous(True)
        self.wifi_switch = self.make_tile(grid, 0, 0, "network-wireless-symbolic",
                                         "Wi-Fi", radio_state("WIFI"), self.toggle_wifi)
        available, powered = bt_state()
        self.bt_switch = self.make_tile(grid, 1, 0, "bluetooth-symbolic",
                                       tr('بلوتوث'), powered, self.toggle_bluetooth, available)
        self.dnd_switch = self.make_tile(grid, 0, 1, "notifications-disabled-symbolic",
                                        tr('مزاحم نشو'), self.read_dnd(), self.toggle_dnd)
        self.night_button = Gtk.Button(label=self.night_label())
        self.night_button.add_css_class("quick-card")
        self.night_button.connect("clicked", lambda *_: self.cycle_night_mode())
        grid.attach(self.night_button, 1, 1, 1, 1)
        root.append(grid)

        sound_card = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=7)
        sound_card.add_css_class("quick-card")
        sound_head = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=8)
        sound_icon = Gtk.Image.new_from_icon_name("audio-volume-high-symbolic")
        sound_icon.set_pixel_size(19)
        sound_head.append(sound_icon)
        sound_text = Gtk.Label(label=tr('بلندی صدا'))
        sound_text.add_css_class("quick-label")
        sound_text.set_halign(Gtk.Align.START)
        sound_text.set_hexpand(True)
        sound_head.append(sound_text)
        self.volume_value = Gtk.Label(label=f"{self.read_volume()}٪")
        self.volume_value.add_css_class("quick-sub")
        sound_head.append(self.volume_value)
        sound_card.append(sound_head)
        self.volume_scale = Gtk.Scale.new_with_range(Gtk.Orientation.HORIZONTAL, 0, 100, 2)
        self.volume_scale.set_draw_value(False)
        self.volume_scale.set_value(self.read_volume())
        self.volume_scale.connect("value-changed", self.volume_changed)
        sound_card.append(self.volume_scale)
        root.append(sound_card)

        calendar_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=5)
        cal_header = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=8)
        cal_label = Gtk.Label(label=tr('تقویم'))
        cal_label.add_css_class("quick-label")
        cal_label.set_halign(Gtk.Align.START)
        cal_label.set_hexpand(True)
        cal_header.append(cal_label)
        self.calendar = Gtk.Calendar()
        calendar_box.append(cal_header)
        calendar_box.append(self.calendar)
        root.append(calendar_box)

        bottom = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=8)
        settings = Gtk.Button(label=tr('تنظیمات'))
        settings.add_css_class("flat")
        settings.connect("clicked", lambda *_: self.launch(["/usr/bin/python3", "/usr/lib/nova/shell.py", "--settings"]))
        bottom.append(settings)
        notification = Gtk.Button(label=tr('تنظیم اعلان\u200cها'))
        notification.add_css_class("flat")
        notification.connect("clicked", lambda *_: self.launch(["xfce4-notifyd-config"]))
        bottom.append(notification)
        root.append(bottom)

        self.window.present()
        GLib.timeout_add(200, self.position_window)
        GLib.timeout_add_seconds(1, self.update_clock)
        GLib.timeout_add_seconds(10, self.refresh)
    def make_tile(self, grid, col, row, icon_name, label, active, callback, sensitive=True):
        tile = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=5)
        tile.add_css_class("quick-card")
        line = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=6)
        icon = Gtk.Image.new_from_icon_name(icon_name)
        icon.set_pixel_size(20)
        line.append(icon)
        name = Gtk.Label(label=label)
        name.add_css_class("quick-label")
        name.set_halign(Gtk.Align.START)
        name.set_hexpand(True)
        line.append(name)
        tile.append(line)
        switch = Gtk.Switch()
        switch.set_active(active)
        switch.set_sensitive(sensitive)
        switch.set_halign(Gtk.Align.START)
        switch.connect("state-set", lambda sw, state: (callback(bool(state)), False)[1])
        tile.append(switch)
        grid.attach(tile, col, row, 1, 1)
        return switch

    def position_window(self):
        try:
            output = subprocess.check_output(["xrandr", "--current"], text=True, timeout=1)
            import re
            match = re.search(r"current\s+(\d+)\s+x\s+(\d+)", output)
            width, height = (int(match.group(1)), int(match.group(2))) if match else (1366, 768)
        except Exception:
            width, height = 1366, 768
        try:
            rows = subprocess.check_output(["wmctrl", "-l"], text=True, timeout=1).splitlines()
            for row in rows:
                if "MAHVA Quick Settings" in row:
                    wid = row.split()[0]
                    x = max(6, width - 398)
                    y = max(8, height - 650)
                    subprocess.run(["wmctrl", "-ir", wid, "-b", "add,above,skip_taskbar,skip_pager"], timeout=1)
                    subprocess.run(["wmctrl", "-ir", wid, "-e", f"0,{x},{y},382,620"], timeout=1)
                    break
        except Exception:
            pass
        if not self.motion_enabled:
            self.window.set_opacity(1.0)
            return GLib.SOURCE_REMOVE
        self.window.set_opacity(0.0)
        state = {"n": 0}
        def fade():
            state["n"] += 1
            self.window.set_opacity(min(1.0, state["n"] / 10))
            return GLib.SOURCE_REMOVE if state["n"] >= 10 else GLib.SOURCE_CONTINUE
        GLib.timeout_add(16, fade)
        return GLib.SOURCE_REMOVE

    def update_clock(self):
        now = datetime.datetime.now()
        self.time_label.set_text(now.strftime("%H:%M"))
        self.date_label.set_text(now.strftime("%A • %d %B %Y"))
        return GLib.SOURCE_CONTINUE

    def network_status(self):
        result = run(["nmcli", "-t", "-f", "NAME,TYPE,DEVICE", "connection", "show", "--active"])
        if result and result.stdout.strip():
            first = result.stdout.splitlines()[0].replace("\\:", ":")
            return tr('اتصال فعال • ') + first.split(":")[0][:36]
        return tr('اتصال شبکه برقرار نیست')

    def read_volume(self):
        result = run(["pactl", "get-sink-volume", "@DEFAULT_SINK@"])
        if result:
            import re
            match = re.search(r"(\d+)%", result.stdout)
            if match:
                return min(100, int(match.group(1)))
        return 50

    def read_dnd(self):
        result = run(["xfconf-query", "-c", "xfce4-notifyd", "-p", "/do-not-disturb"])
        return bool(result and result.returncode == 0 and result.stdout.strip().lower() == "true")

    def toggle_wifi(self, enabled):
        run(["nmcli", "radio", "wifi", "on" if enabled else "off"], timeout=8)
        self.network_label.set_text(self.network_status())

    def toggle_bluetooth(self, enabled):
        run(["bluetoothctl", "power", "on" if enabled else "off"], timeout=8)

    def toggle_dnd(self, enabled):
        args = ["xfconf-query", "-c", "xfce4-notifyd", "-p", "/do-not-disturb",
                "--create", "-t", "bool", "-s", "true" if enabled else "false"]
        run(args)

    def volume_changed(self, scale):
        value = int(scale.get_value())
        self.volume_value.set_text(f"{value}٪")
        run(["pactl", "set-sink-volume", "@DEFAULT_SINK@", f"{value}%"], timeout=3)

    def cycle_night_mode(self):
        modes = ["light", "dark", "auto"]
        self.mode = modes[(modes.index(self.mode) + 1) % len(modes)]
        dark = apply_mode(self.mode)
        self.apply_theme_css()
        if dark:
            self.window.get_child().add_css_class("dark-mode")
        else:
            self.window.get_child().remove_css_class("dark-mode")
        self.night_button.set_label(self.night_label())
        self.status_text(tr('حالت شب: ') + (tr('روشن') if self.mode == "light" else tr('تیره') if self.mode == "dark" else tr('خودکار')))

    def night_label(self):
        label = {"light": tr('☀ حالت روشن'), "dark": tr('☾ حالت شب'), "auto": tr('◐ شب خودکار')}
        return label.get(self.mode, tr('◐ شب خودکار'))

    def status_text(self, message):
        self.network_label.set_text(message)
        return GLib.SOURCE_REMOVE

    def refresh(self):
        if not self.window or not self.window.get_visible():
            return GLib.SOURCE_CONTINUE
        self.network_label.set_text(self.network_status())
        self.volume_scale.set_value(self.read_volume())
        return GLib.SOURCE_CONTINUE

    def launch(self, command):
        try:
            subprocess.Popen(command)
        except Exception as exc:
            self.status_text(str(exc))

if __name__ == "__main__":
    QuickSettings().run([])

"""Shared MAHVA OS day/night appearance controller."""
from pathlib import Path
import datetime
import json
import subprocess

DAY_WALL = "/usr/share/backgrounds/nova/nova-wallpaper-day.svg"
NIGHT_WALL = "/usr/share/backgrounds/nova/nova-wallpaper-night.svg"
PASTEL_WALL = "/usr/share/backgrounds/nova/nova-wallpaper.svg"
MODE_FILE = Path.home() / ".config/nova/theme-mode"

def read_mode():
    try:
        mode = MODE_FILE.read_text(encoding="utf-8").strip().lower()
        return mode if mode in {"light", "dark", "auto"} else "auto"
    except OSError:
        return "auto"

def is_dark(mode=None, now=None):
    mode = mode or read_mode()
    if mode == "dark":
        return True
    if mode == "light":
        return False
    hour = (now or datetime.datetime.now()).hour
    return hour >= 19 or hour < 7

def run(args):
    try:
        return subprocess.run(args, capture_output=True, text=True, timeout=3).returncode == 0
    except Exception:
        return False

def set_value(channel, prop, kind, value):
    if run(["xfconf-query", "-c", channel, "-p", prop, "-s", str(value)]):
        return True
    return run(["xfconf-query", "-c", channel, "-p", prop, "--create",
                "-t", kind, "-s", str(value)])

def apply_mode(mode=None, persist=True):
    mode = mode or read_mode()
    if mode not in {"light", "dark", "auto"}:
        mode = "auto"
    if persist:
        MODE_FILE.parent.mkdir(parents=True, exist_ok=True)
        MODE_FILE.write_text(mode + "\n", encoding="utf-8")
    dark = is_dark(mode)
    theme = "Adwaita-dark" if dark else "Adwaita"
    icons = "Papirus-Dark" if dark else "Papirus"
    try:
        prefs = json.loads((Path.home() / ".config/nova/settings.json").read_text(encoding="utf-8"))
    except (OSError, ValueError, TypeError):
        prefs = {}
    wallpaper_style = prefs.get("wallpaper_style", "orbit")
    wallpaper = PASTEL_WALL if wallpaper_style == "pastel" else (NIGHT_WALL if dark else DAY_WALL)

    set_value("xsettings", "/Net/ThemeName", "string", theme)
    set_value("xsettings", "/Net/IconThemeName", "string", icons)
    set_value("xfce4-panel", "/panels/dark-mode", "bool", "true" if dark else "false")

    try:
        keys = subprocess.check_output(
            ["xfconf-query", "-c", "xfce4-desktop", "-l"], text=True, timeout=3
        ).splitlines()
    except Exception:
        keys = []
    last_images = [key for key in keys if key.endswith("/last-image")]
    if not last_images:
        last_images = ["/backdrop/screen0/monitorVirtual-1/workspace0/last-image"]
    for key in last_images:
        set_value("xfce4-desktop", key, "string", wallpaper)

    source = Path("/usr/share/nova/theme/gtk-dark.css" if dark
                  else "/usr/share/nova/theme/gtk-light.css")
    destination = Path.home() / ".config/gtk-3.0/gtk.css"
    try:
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_text(source.read_text(encoding="utf-8"), encoding="utf-8")
    except OSError:
        pass
    return dark

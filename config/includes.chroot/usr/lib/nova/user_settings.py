#!/usr/bin/python3
"""Persistent per-user setup preferences for MAHVA OS."""
import json
import os
import subprocess
import tempfile
import urllib.request
from pathlib import Path

DEFAULTS = {
    "language": "fa",
    "keyboard_layout": "us,ir",
    "mouse_left_handed": False,
    "mouse_speed": 0.0,
    "model_autostart": False,
    "model_style": "balanced",
    "model_language": "auto",
    "appearance": "auto",
    "wallpaper_style": "orbit",
    "animations": True,
    "setup_complete": False,
}

CONFIG_PATH = Path.home() / ".config/nova/settings.json"
MODEL_DISABLED = Path("/run/nova/model-disabled")


def load_settings():
    settings = dict(DEFAULTS)
    settings["language"] = "en" if os.environ.get("LANG", "").startswith("en") else "fa"
    try:
        stored = json.loads(CONFIG_PATH.read_text(encoding="utf-8"))
        if isinstance(stored, dict):
            settings.update({key: value for key, value in stored.items()
                             if key in DEFAULTS})
    except (OSError, ValueError, TypeError):
        pass
    if settings["language"] not in ("fa", "en"):
        settings["language"] = "fa"
    if settings["keyboard_layout"] not in ("us", "ir", "us,ir"):
        settings["keyboard_layout"] = "us,ir"
    if settings["model_style"] not in ("concise", "balanced", "detailed"):
        settings["model_style"] = "balanced"
    if settings["model_language"] not in ("auto", "fa", "en"):
        settings["model_language"] = "auto"
    if settings["appearance"] not in ("auto", "light", "dark"):
        settings["appearance"] = "auto"
    if settings["wallpaper_style"] not in ("orbit", "pastel"):
        settings["wallpaper_style"] = "orbit"
    try:
        settings["mouse_speed"] = max(-1.0, min(1.0, float(settings["mouse_speed"])))
    except (TypeError, ValueError):
        settings["mouse_speed"] = 0.0
    return settings


def set_model_runtime(enabled):
    try:
        MODEL_DISABLED.parent.mkdir(parents=True, exist_ok=True)
        if enabled:
            MODEL_DISABLED.unlink(missing_ok=True)
        else:
            MODEL_DISABLED.write_text("disabled by MAHVA OS setup\n", encoding="utf-8")
            MODEL_DISABLED.chmod(0o644)
        return True
    except OSError:
        return False


def apply_language_environment(settings=None):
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
            lines = [line for line in lines if not line.startswith(("export LANG=", "export LANGUAGE=", "# Nova language preference", "# MAHVA language preference"))]
            lines.extend(["# MAHVA language preference", f"export LANG={lang}", f"export LANGUAGE={language_list}"])
            path.write_text("\n".join(lines) + "\n", encoding="utf-8")
        except OSError:
            pass



def sync_agent_preferences(settings):
    # Send harmless language/model preferences to the loopback-only agent.
    try:
        payload = json.dumps(settings, ensure_ascii=False).encode("utf-8")
        request = urllib.request.Request(
            "http://127.0.0.1:8765/preferences",
            data=payload,
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with urllib.request.urlopen(request, timeout=1.5):
            return True
    except (OSError, ValueError):
        return False


def save_settings(settings):
    current = dict(DEFAULTS)
    current.update({key: value for key, value in settings.items() if key in DEFAULTS})
    CONFIG_PATH.parent.mkdir(parents=True, exist_ok=True)
    fd, temp_path = tempfile.mkstemp(prefix=".settings-", dir=str(CONFIG_PATH.parent))
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as handle:
            json.dump(current, handle, ensure_ascii=False, indent=2)
            handle.write("\n")
        os.chmod(temp_path, 0o600)
        os.replace(temp_path, CONFIG_PATH)
    finally:
        try:
            os.unlink(temp_path)
        except FileNotFoundError:
            pass
    set_model_runtime(bool(current["model_autostart"]))
    apply_language_environment(current)
    sync_agent_preferences(current)
    return current


def run(args, timeout=4):
    try:
        return subprocess.run(args, capture_output=True, text=True,
                              timeout=timeout, check=False)
    except (OSError, subprocess.TimeoutExpired):
        return None


def apply_keyboard(settings=None):
    settings = settings or load_settings()
    layout = settings.get("keyboard_layout", "us,ir")
    if layout == "us,ir":
        return run(["setxkbmap", "-layout", "us,ir",
                    "-option", "grp:alt_shift_toggle"]) is not None
    if layout in ("us", "ir"):
        return run(["setxkbmap", "-layout", layout, "-option", ""]) is not None
    return False


def apply_mouse(settings=None):
    settings = settings or load_settings()
    result = run(["xinput", "--list", "--short"])
    if not result or result.returncode != 0:
        return
    import re
    left_handed = bool(settings.get("mouse_left_handed", False))
    speed = max(-1.0, min(1.0, float(settings.get("mouse_speed", 0.0))))
    for line in result.stdout.splitlines():
        if "[slave pointer" not in line or "XTEST" in line:
            continue
        match = re.search(r"id=(\d+)", line)
        if not match:
            continue
        device_id = match.group(1)
        run(["xinput", "--set-prop", device_id, "libinput Accel Speed", str(speed)])
        if left_handed:
            run(["xinput", "--set-button-map", device_id, "3", "2", "1"])
        else:
            run(["xinput", "--set-button-map", device_id, "1", "2", "3"])

#!/usr/bin/python3
"""Re-apply user-selected keyboard, mouse, theme and model preferences."""
from user_settings import load_settings, apply_keyboard, apply_mouse, set_model_runtime

settings = load_settings()
apply_keyboard(settings)
apply_mouse(settings)
set_model_runtime(bool(settings.get("model_autostart", False)))

try:
    from appearance import apply_mode
    apply_mode(settings.get("appearance", "auto"))
except Exception:
    pass

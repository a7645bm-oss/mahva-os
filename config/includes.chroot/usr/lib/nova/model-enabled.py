#!/usr/bin/python3
# Systemd ExecCondition: start the local model only after explicit user opt-in.
import json
import sys
from pathlib import Path

DISABLED = Path("/run/nova/model-disabled")
PREFERENCES = Path("/var/lib/mahva/settings.json")

if DISABLED.exists():
    sys.exit(1)
try:
    settings = json.loads(PREFERENCES.read_text(encoding="utf-8"))
except (OSError, ValueError, TypeError):
    sys.exit(1)

sys.exit(0 if isinstance(settings, dict) and settings.get("model_autostart") is True else 1)

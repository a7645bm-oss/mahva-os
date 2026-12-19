#!/usr/bin/python3
"""Systemd ExecCondition: skip model auto-start when the user opted out."""
from pathlib import Path
import sys

disabled = Path("/run/nova/model-disabled")
sys.exit(1 if disabled.exists() else 0)

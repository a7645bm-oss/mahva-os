#!/usr/bin/python3
# Create a unique local model API key on each installation or Live boot.
import grp
import os
import secrets
import tempfile
from pathlib import Path

KEY_PATH = Path("/etc/nova/llm-api-key")


def main():
    KEY_PATH.parent.mkdir(parents=True, exist_ok=True)
    if KEY_PATH.is_file() and KEY_PATH.stat().st_size >= 32:
        return
    group = grp.getgrnam("mahva")
    fd, temporary = tempfile.mkstemp(prefix=".llm-api-key-", dir=str(KEY_PATH.parent))
    try:
        with os.fdopen(fd, "w", encoding="ascii") as handle:
            handle.write(secrets.token_urlsafe(48) + "\n")
            handle.flush()
            os.fsync(handle.fileno())
        os.chown(temporary, 0, group.gr_gid)
        os.chmod(temporary, 0o640)
        os.replace(temporary, KEY_PATH)
    finally:
        try:
            os.unlink(temporary)
        except FileNotFoundError:
            pass


if __name__ == "__main__":
    main()

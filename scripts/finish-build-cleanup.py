from pathlib import Path
p=Path("/data/workspace/nova-linux/scripts/build-iso-docker.sh")
s=p.read_text(encoding="utf-8")
s=s.replace("mkdir -p releases build-artifacts\n", "mkdir -p releases build-artifacts\nrm -f distro/live-build/nova-linux-*.iso\n", 1)
s=s.replace("  ls -lh \"$iso\" \"$iso.sha256\"\ndone\n", "  ls -lh \"$iso\" \"$iso.sha256\"\ndone\nrm -f \"$ISO_SOURCE\"\n", 1)
p.write_text(s,encoding="utf-8")
print("Build script now removes stale build ISOs and avoids keeping duplicate release copies.")

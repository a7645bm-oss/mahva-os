from pathlib import Path
p=Path("/data/workspace/nova-linux/scripts/modernize-0.4.0.py")
s=p.read_text(encoding="utf-8")
needle='INC = ROOT / "config/includes.chroot"\n'
helper='''INC = ROOT / "config/includes.chroot"

def replace_region(text, start_marker, end_marker, replacement):
    start = text.index(start_marker)
    end = text.index(end_marker, start)
    return text[:start] + replacement + text[end:]
'''
assert needle in s
s=s.replace(needle,helper,1)
s=s.replace('Nova Linux 0.4.0\\\\nDebian 13', 'Nova Linux 0.4.0\\nDebian 13')
p.write_text(s,encoding="utf-8")
print("Patch helper repaired.")

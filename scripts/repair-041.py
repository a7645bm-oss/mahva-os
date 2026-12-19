from pathlib import Path
p=Path("/data/workspace/nova-linux/scripts/prepare-041.py")
s=p.read_text(encoding="utf-8")
lines=s.splitlines()
out=[]
for line in lines:
    if line.strip().startswith('a=a.replace("keyboard-layouts='):
        out.append('for j, line in enumerate(a.splitlines()):')
        out.append('    if "--bootappend-live" in line:')
        out.append('        lines2 = a.splitlines()')
        out.append('        lines2[j] = line.replace("keyboard-layouts=us,ir", "keyboard-layouts=us,ir console=tty0 console=ttyS0,115200")')
        out.append('        a = "\\n".join(lines2) + "\\n"')
    else:
        out.append(line)
p.write_text("\n".join(out)+"\n",encoding="utf-8")
print("Repaired the bootappend edit.")

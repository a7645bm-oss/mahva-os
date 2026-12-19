from pathlib import Path
import ast, io, re, tokenize

ROOT = Path("/data/workspace/nova-linux")
INC = ROOT / "config/includes.chroot"
NOVA = INC / "usr/lib/nova"

def wrap_persian_literals(path, extra_import):
    source = path.read_text(encoding="utf-8")
    if extra_import not in source:
        marker = "from gi.repository import Gtk, Gdk, GLib\n"
        if marker in source:
            source = source.replace(marker, marker + extra_import + "\n", 1)
        elif path.name == "agent.py":
            source = source.replace("from pathlib import Path\n", "from pathlib import Path\n" + extra_import + "\n", 1)
    lines = source.splitlines(keepends=True)
    offsets, pos = [], 0
    for line in lines:
        offsets.append(pos)
        pos += len(line)
    replacements = []
    for token in tokenize.generate_tokens(io.StringIO(source).readline):
        if token.type != tokenize.STRING:
            continue
        if re.match(r"(?i)^[rubf]*f", token.string):
            continue
        try:
            value = ast.literal_eval(token.string)
        except Exception:
            continue
        if not isinstance(value, str) or not re.search(r"[\u0600-\u06ff]", value):
            continue
        start = offsets[token.start[0] - 1] + token.start[1]
        end = offsets[token.end[0] - 1] + token.end[1]
        replacements.append((start, end, "tr(" + repr(value) + ")"))
    for start, end, replacement in reversed(replacements):
        source = source[:start] + replacement + source[end:]
    path.write_text(source, encoding="utf-8")
    return len(replacements)

# Normalize Persian half-spaces in translation keys.
i18n = NOVA / "i18n.py"
s = i18n.read_text(encoding="utf-8")
s = s.replace(
    "\n\ndef language():\n",
    "\n\nENGLISH_NORMALIZED = {key.replace('\\\\u200c', ''): value for key, value in ENGLISH.items()}\n\n\ndef language():\n",
    1
)
s = s.replace("return ENGLISH.get(key, ENGLISH.get(text, text))",
              "return ENGLISH_NORMALIZED.get(key, ENGLISH.get(text, text))")
i18n.write_text(s, encoding="utf-8")

shell = NOVA / "shell.py"
n_shell = wrap_persian_literals(shell, "from i18n import tr, is_rtl")
quick = NOVA / "quick-settings.py"
n_quick = wrap_persian_literals(quick, "from i18n import tr, is_rtl")
for path in (shell, quick):
    content = path.read_text(encoding="utf-8")
    content = content.replace("Gtk.TextDirection.RTL)",
                              "Gtk.TextDirection.RTL if is_rtl() else Gtk.TextDirection.LTR)")
    path.write_text(content, encoding="utf-8")
content = shell.read_text(encoding="utf-8").replace("Nova Linux 0.5.1", "Nova Linux 0.6.0")
shell.write_text(content, encoding="utf-8")

# A per-user prompt controls language and response detail; tools remain read-only.
agent = NOVA / "agent.py"
a = agent.read_text(encoding="utf-8")
start = a.index('SYSTEM_PROMPT = """')
end = a.index("\n\nRESPONSE_SCHEMA", start)
dynamic_prompt = '''def load_preferences():
    try:
        value = json.loads((Path.home() / ".config/nova/settings.json").read_text(encoding="utf-8"))
        return value if isinstance(value, dict) else {}
    except (OSError, ValueError, TypeError):
        return {}


def system_prompt():
    prefs = load_preferences()
    reply_language = prefs.get("model_language", "auto")
    if reply_language == "en":
        prompt = """You are Nova, a helpful Linux desktop assistant. Reply in English.
Return only JSON matching the provided schema. Normal answers use type=message.
For live information use only get_system_info, get_memory_status, get_disk_status,
or list_home. These tools are read-only. Never execute shell commands or modify
system settings, files, permissions, packages, services, or partitions."""
    elif reply_language == "fa":
        prompt = """تو Nova، دستیار لینوکس هستی و به فارسی پاسخ می‌دهی. فقط JSON مطابق schema بده.
پاسخ عادی: type=message؛ برای اطلاعات زنده فقط از ابزارهای خواندنی مجاز استفاده کن.
هرگز شِل اجرا نکن و تنظیمات، فایل‌ها، مجوزها، بسته‌ها، سرویس‌ها یا پارتیشن‌ها را تغییر نده."""
    else:
        prompt = """You are Nova, a helpful Linux desktop assistant. Reply in the same language as the user's latest message.
Return only JSON matching the provided schema. Use only the read-only tools
get_system_info, get_memory_status, get_disk_status, and list_home.
Never execute shell commands or modify system settings, files, permissions,
packages, services, or partitions."""
    style = prefs.get("model_style", "balanced")
    style_rules = {
        "concise": "Keep answers concise and direct, usually one to three short sentences.",
        "detailed": "Give a clear, more detailed explanation with helpful steps when appropriate.",
        "balanced": "Use a balanced level of detail and explain unfamiliar terms briefly.",
    }
    return prompt + "\\\\n" + style_rules.get(style, style_rules["balanced"])
'''
a = a[:start] + dynamic_prompt + a[end:]
a = a.replace('"messages": [{"role": "system", "content": SYSTEM_PROMPT}] + messages[-6:],',
              '"messages": [{"role": "system", "content": system_prompt()}] + messages[-6:],')
if "from i18n import tr" not in a:
    a = a.replace("from pathlib import Path\n", "from pathlib import Path\nfrom i18n import tr\n", 1)
agent.write_text(a, encoding="utf-8")
wrap_persian_literals(agent, "from i18n import tr")
a = agent.read_text(encoding="utf-8")
a = a.replace('"messages": [{"role": "system", "content": SYSTEM_PROMPT}] + messages[-6:],',
              '"messages": [{"role": "system", "content": system_prompt()}] + messages[-6:],')
agent.write_text(a, encoding="utf-8")

for name in ["first-run.py", "apply-user-settings.py", "model-enabled.py"]:
    path = NOVA / name
    data = path.read_text(encoding="utf-8")
    if name == "first-run.py" and "import argparse" not in data:
        data = data.replace("import gi\n", "import argparse\nimport gi\n", 1)
    path.write_text(data, encoding="utf-8")
    path.chmod(0o755)

llm_service = INC / "usr/lib/systemd/system/nova-llm.service"
service = llm_service.read_text(encoding="utf-8")
if "ExecCondition=" not in service:
    service = service.replace(
        "ExecStart=/usr/bin/llama-server",
        "ExecCondition=/usr/lib/nova/model-enabled.py\nExecStart=/usr/bin/llama-server", 1
    )
llm_service.write_text(service, encoding="utf-8")
timer = INC / "usr/lib/systemd/system/nova-llm.timer"
timer.write_text(timer.read_text(encoding="utf-8").replace("OnActiveSec=30s", "OnActiveSec=180s"),
                 encoding="utf-8")

tmpfiles = INC / "etc/tmpfiles.d/nova.conf"
tmpfiles.parent.mkdir(parents=True, exist_ok=True)
tmpfiles.write_text("d /run/nova 0770 nova nova -\n", encoding="utf-8")

autostart = INC / "etc/xdg/autostart/nova-first-run.desktop"
autostart.write_text("""[Desktop Entry]
Type=Application
Name=Nova First Run Setup
Name[fa]=راه‌اندازی اولیهٔ نوا
Comment=Choose language, keyboard, mouse, AI and appearance settings
Exec=/usr/bin/python3 /usr/lib/nova/first-run.py
Terminal=false
OnlyShowIn=XFCE;
X-GNOME-Autostart-enabled=true
""", encoding="utf-8")

desktop_setup = INC / "usr/lib/nova/desktop-setup.sh"
setup_text = desktop_setup.read_text(encoding="utf-8")
needle = "PYTHONPATH=/usr/lib/nova python3 -c 'from appearance import apply_mode; apply_mode()' || true\n"
if "apply-user-settings.py" not in setup_text:
    setup_text = setup_text.replace(
        needle,
        needle + "PYTHONPATH=/usr/lib/nova /usr/bin/python3 /usr/lib/nova/apply-user-settings.py >/dev/null 2>&1 || true\n",
        1
    )
desktop_setup.write_text(setup_text, encoding="utf-8")

desktop_list = ROOT / "distro/live-build/config/package-lists/nova-desktop.list.chroot"
packages = desktop_list.read_text(encoding="utf-8")
for item in ["debian-installer-launcher", "xinput", "x11-xkb-utils"]:
    if item not in packages.splitlines():
        packages += item + "\n"
desktop_list.write_text(packages, encoding="utf-8")

auto = ROOT / "distro/live-build/auto/config"
config = auto.read_text(encoding="utf-8")
config = config.replace("0.5.1", "0.6.0").replace("NOVA_LINUX_051", "NOVA_LINUX_060")
config = config.replace("--debian-installer none", "--debian-installer live")
if "--debian-installer-gui" not in config:
    config = config.replace("--debian-installer live \\\\", "--debian-installer live \\\\\\n  --debian-installer-gui true \\\\", 1)
config = config.replace(" locales=fa_IR.UTF-8 keyboard-layouts=us,ir", "")
auto.write_text(config, encoding="utf-8")

build = ROOT / "scripts/build-iso-docker.sh"
build_script = build.read_text(encoding="utf-8").replace("0.5.1", "0.6.0")
build.write_text(build_script, encoding="utf-8")
build.chmod(0o755)

boot = ROOT / "distro/live-build/config/bootloaders"
(boot / "isolinux/isolinux.cfg").write_text(
    "include menu.cfg\ndefault vesamenu.c32\nprompt 0\ntimeout 100\n", encoding="utf-8"
)
(boot / "syslinux/syslinux.cfg").parent.mkdir(parents=True, exist_ok=True)
(boot / "syslinux/syslinux.cfg").write_text(
    "include menu.cfg\ndefault vesamenu.c32\nprompt 0\ntimeout 100\n", encoding="utf-8"
)
(boot / "syslinux_common/menu.cfg").write_text("""menu hshift 0
menu width 82
menu title Nova Linux Boot Menu
include stdmenu.cfg
include live.cfg
@OPTIONAL_INSTALLER_INCLUDE@
menu begin utilities
    menu label ^Utilities
    menu title Nova Linux Utilities
    include stdmenu.cfg
    label mainmenu
        menu label ^Back to main menu
        menu exit
    include utilities.cfg
menu end

menu clear
""", encoding="utf-8")
(boot / "syslinux_common/stdmenu.cfg").write_text("""menu background splash.png
menu color title * #FFFFFFFF *
menu color border * #00000000 #00000000 none
menu color sel * #ffffffff #648fc2ff *
menu color hotsel 1;7;37;40 #ffffffff #648fc2ff *
menu color tabmsg * #ffffffff #00000000 *
menu color help 37;40 #ffdddddd #00000000 none
menu vshift 10
menu rows 9
menu helpmsgrow 15
menu cmdlinerow 16
menu timeoutrow 16
menu tabmsgrow 18
menu tabmsg Press ENTER to start the selected option
""", encoding="utf-8")
(boot / "syslinux_common/live.cfg.in").write_text("""label nova-live-fa
    menu label ^Start Nova Linux (Persian)
    menu default
    kernel @LINUX@
    initrd @INITRD@
    append @APPEND_LIVE@ locales=fa_IR.UTF-8 keyboard-layouts=us,ir

label nova-live-en
    menu label Start Nova Linux (English)
    kernel @LINUX@
    initrd @INITRD@
    append @APPEND_LIVE@ locales=en_US.UTF-8 keyboard-layouts=us

label nova-live-safe
    menu label Start Nova Linux (Compatibility Mode)
    kernel @LINUX@
    initrd @INITRD@
    append @APPEND_LIVE_FAILSAFE@ locales=fa_IR.UTF-8 keyboard-layouts=us,ir
""", encoding="utf-8")

(boot / "grub-pc/config.cfg").write_text("""set default=0
set timeout=10
set timeout_style=menu

if [ x$feature_default_font_path = xy ] ; then
    font=unicode
else
    font=$prefix/unicode.pf2
fi
if loadfont $font ; then
    set gfxmode=800x600
    set gfxpayload=keep
    insmod efi_gop
    insmod efi_uga
    insmod video_bochs
    insmod video_cirrus
else
    set gfxmode=auto
    insmod all_video
fi
insmod gfxterm
insmod png
source /boot/grub/theme.cfg
terminal_output gfxterm
""", encoding="utf-8")
(boot / "grub-pc/grub.cfg").write_text("""source /boot/grub/config.cfg

menuentry "Start Nova Linux (Persian)" --id nova-live-fa {
    linux @KERNEL_LIVE@ @APPEND_LIVE@ locales=fa_IR.UTF-8 keyboard-layouts=us,ir
    initrd @INITRD_LIVE@
}
menuentry "Start Nova Linux (English)" --id nova-live-en {
    linux @KERNEL_LIVE@ @APPEND_LIVE@ locales=en_US.UTF-8 keyboard-layouts=us
    initrd @INITRD_LIVE@
}
menuentry "Start Nova Linux (Compatibility Mode)" --id nova-live-safe {
    linux @KERNEL_LIVE@ @APPEND_LIVE@ nomodeset locales=fa_IR.UTF-8 keyboard-layouts=us,ir
    initrd @INITRD_LIVE@
}

if @ENABLE_INSTALL_MENU@; then
    source /boot/grub/install_start.cfg
    submenu 'Advanced install options ...' --hotkey=a {
        source /boot/grub/theme.cfg
        source /boot/grub/install.cfg
    }
fi

submenu 'Utilities...' --hotkey=u {
    source /boot/grub/theme.cfg
    if [ "\${grub_platform}" = "efi" ]; then
        menuentry "UEFI Firmware Settings" --hotkey=f {
            fwsetup
        }
    fi
    if @ENABLE_VERIFY_CHECKSUMS@; then
        menuentry "Verify USB / boot media integrity" --hotkey=v {
            linux @KERNEL_LIVE@ @APPEND_VERIFY_CHECKSUMS@
            initrd @INITRD_LIVE@
        }
    fi
}
""", encoding="utf-8")
(boot / "grub-pc/theme.cfg").write_text("""set color_normal=light-gray/black
set color_highlight=white/blue
if [ -e /boot/grub/splash.png ]; then
    set theme=/boot/grub/live-theme/theme.txt
else
    set menu_color_normal=light-gray/black
    set menu_color_highlight=white/blue
fi
""", encoding="utf-8")

print("Nova 0.6.0 configuration prepared.")
print("Wrapped UI literals:", {"shell": n_shell, "quick-settings": n_quick})

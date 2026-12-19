from pathlib import Path
import re

ROOT = Path("/data/workspace/nova-linux")
NOVA = ROOT / "config/includes.chroot/usr/lib/nova"

# Make the boot-menu locale the initial first-run preference.
p = NOVA / "user_settings.py"
s = p.read_text(encoding="utf-8")
s = s.replace(
    '    settings = dict(DEFAULTS)\n    try:\n',
    '    settings = dict(DEFAULTS)\n    settings["language"] = "en" if os.environ.get("LANG", "").startswith("en") else "fa"\n    try:\n',
    1
)
p.write_text(s, encoding="utf-8")

# Use boot-menu language until the user completes the first-run wizard.
p = NOVA / "i18n.py"
s = p.read_text(encoding="utf-8")
old = '''        if settings.get("language") in ("fa", "en"):
            return settings["language"]
'''
new = '''        if settings.get("setup_complete") and settings.get("language") in ("fa", "en"):
            return settings["language"]
'''
assert old in s
s = s.replace(old, new, 1)
extra = {
    "Nova Linux 0.6.0\\nDebian 13 • XFCE • مدل محلی Qwen3.5 0.8B\\nمحیط Live آزمایشی؛ نصب روی دیسک در این نسخه فعال نیست.": "Nova Linux 0.6.0\\nDebian 13 • XFCE • Local Qwen3.5 0.8B model\\nLive preview with a graphical installer.",
    "Qwen3.5 0.8B روی پردازندهٔ همین رایانه اجرا می‌شود.": "Qwen3.5 0.8B runs on this computer's CPU.",
    "ابزار خواندنی با خطا روبه‌رو شد.": "The read-only system tool returned an error.",
    "اجرای خودکار مدل محلی": "Start the local model automatically",
    "اجرای راه‌انداز اولیه": "Run first-time setup",
    "اجرای مدل اکنون": "Start model now",
    "ارتباط محلی دستیار با خطا روبه‌رو شد.": "The local assistant connection failed.",
    "انگلیسی": "English",
    "انگلیسی + فارسی": "English + Persian",
    "این عملیات در نسخه آزمایشی فعال نیست.": "This operation is not enabled in the preview.",
    "این مسیر یک پوشه قابل‌نمایش نیست.": "This path is not a browsable directory.",
    "این پوشه خالی است.": "This folder is empty.",
    "با جزئیات": "Detailed",
    "باز کردن تنظیمات ورودی": "Open input settings",
    "برای تغییر سریع زبان از Alt+Shift استفاده کن.": "Use Alt+Shift to switch keyboard languages.",
    "تمام گزینه‌های اولیهٔ زبان، مدل و ظاهر را دوباره مرور کن.": "Review the initial language, model and appearance choices again.",
    "تنظیمات تکرار کلید، میان‌برها و رفتار تاچ‌پد.": "Configure key repeat, shortcuts and touchpad behavior.",
    "تنظیمات دستیار ذخیره شد؛ در پیام بعدی اعمال می‌شود.": "Assistant preferences saved; they apply to the next message.",
    "تنظیمات صفحه‌کلید و ماوس اعمال و ذخیره شد.": "Keyboard and mouse settings were applied and saved.",
    "تنظیمات پیشرفته": "Advanced settings",
    "توقف مدل": "Stop model",
    "جهت ماوس": "Mouse handedness",
    "خواندن این پوشه امکان‌پذیر نیست.": "This folder could not be read.",
    "درخواست اجرای مدل ارسال شد.": "Model start request sent.",
    "درخواست توقف مدل ارسال شد.": "Model stop request sent.",
    "دسترسی به مسیر خارج از پوشه شخصی مجاز نیست.": "Access outside the home folder is not allowed.",
    "دستیار هوشمند": "AI assistant",
    "دکمهٔ اصلی ماوس را برای دست چپ یا راست تنظیم کن.": "Choose the primary mouse button for left- or right-handed use.",
    "ذخیره و اعمال ورودی‌ها": "Save and apply input settings",
    "راه‌اندازی اولیه": "First-time setup",
    "زبان پاسخ دستیار": "Assistant response language",
    "زبان پاسخ می‌تواند با زبان پیام هماهنگ شود یا ثابت بماند.": "The response language can follow your message or stay fixed.",
    "ساختار پیام معتبر نیست.": "Invalid message structure.",
    "سبک پاسخ": "Response style",
    "سرعت اشاره‌گر": "Pointer speed",
    "فایل": "File",
    "فهرست پوشه شخصی": "Home folder listing",
    "متعادل": "Balanced",
    "متوجه درخواستت نشدم؛ دوباره ساده‌تر بپرس.": "I did not understand. Please try asking in a simpler way.",
    "محتویات پوشه:\\n": "Folder contents:\\n",
    "مدل روی همین دستگاه اجرا می‌شود؛ خاموش‌کردن آن حافظه را آزاد می‌کند.": "The model runs on this device. Turning it off frees memory.",
    "مدل محلی": "Local model",
    "مدل هنوز آماده نیست؛ چند لحظه بعد دوباره امتحان کن.": "The model is not ready yet. Try again in a moment.",
    "مدیریت اجرای مدل محلی، زبان پاسخ و میزان جزئیات.": "Manage the local model, response language and level of detail.",
    "مسیر درخواست‌شده معتبر نیست.": "The requested path is invalid.",
    "مقدار منفی آرام‌تر و مقدار مثبت سریع‌تر است.": "Negative values are slower; positive values are faster.",
    "میزان جزئیات پاسخ‌های دستیار را انتخاب کن.": "Choose how detailed the assistant's answers should be.",
    "نامشخص": "Unknown",
    "نتیجه": "Result",
    "هماهنگ با زبان پیام": "Follow the message language",
    "وضعیت حافظه": "Memory status",
    "وضعیت دیسک": "Disk status",
    "پاسخ مدل قابل تشخیص نبود.": "The model response could not be understood.",
    "پاسخ مدل قابل پردازش نبود؛ دوباره امتحان کن.": "The model response could not be processed. Please try again.",
    "پوشه": "Folder",
    "پیام کاربر دریافت نشد.": "No user message was received.",
    "چیدمان زبان، جهت ماوس و سرعت اشاره‌گر را مدیریت کن.": "Manage keyboard layouts, mouse handedness and pointer speed.",
    "چیدمان صفحه‌کلید": "Keyboard layout",
    "کنترل سرویس مدل ممکن نشد: {exc}": "Could not control the model service: {exc}",
    "کوتاه": "Concise",
}
s = s.replace("\n\nENGLISH_NORMALIZED =", "\n\nENGLISH.update(" + repr(extra) + ")\n\nENGLISH_NORMALIZED =", 1)
p.write_text(s, encoding="utf-8")

# Re-read motion preferences periodically so the first-run wizard's choices
# take effect even if the Nova shell was launched a few seconds earlier.
shell = NOVA / "shell.py"
src = shell.read_text(encoding="utf-8")
if "def refresh_user_preferences(self):" not in src:
    src = src.replace(
        "        GLib.timeout_add_seconds(8, self.refresh_health)\n",
        "        GLib.timeout_add_seconds(8, self.refresh_health)\n        GLib.timeout_add_seconds(10, self.refresh_user_preferences)\n",
        2
    )
    anchor = "    def refresh_health(self):\n"
    method = '''    def refresh_user_preferences(self):
        try:
            self.user_preferences = load_settings()
            self.motion_enabled = bool(self.user_preferences.get("animations", True))
        except Exception:
            pass
        return GLib.SOURCE_CONTINUE

'''
    src = src.replace(anchor, method + anchor, 1)
shell.write_text(src, encoding="utf-8")

# Quick Settings respects the reduced-motion preference too.
quick = NOVA / "quick-settings.py"
q = quick.read_text(encoding="utf-8")
if "from user_settings import load_settings" not in q:
    q = q.replace("from i18n import tr, is_rtl\n",
                  "from i18n import tr, is_rtl\nfrom user_settings import load_settings\n", 1)
q = q.replace(
    '        self._busy = False\n',
    '        self._busy = False\n        self.motion_enabled = bool(load_settings().get("animations", True))\n', 1
)
q = q.replace(
    '        self.window.set_opacity(0.0)\n        state = {"n": 0}\n',
    '        if not self.motion_enabled:\n            self.window.set_opacity(1.0)\n            return GLib.SOURCE_REMOVE\n        self.window.set_opacity(0.0)\n        state = {"n": 0}\n', 1
)
quick.write_text(q, encoding="utf-8")

# Correct title and installer notice.
about = shell.read_text(encoding="utf-8")
about = about.replace("محیط Live آزمایشی؛ نصب روی دیسک در این نسخه فعال نیست.",
                      "محیط Live؛ نصب فقط با انتخاب صریح کاربر آغاز می‌شود.")
shell.write_text(about, encoding="utf-8")

print("Default locale, English strings, AI preferences and reduced-motion behavior updated.")

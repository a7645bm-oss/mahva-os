"""Small runtime translation table for MAHVA's own GTK interface."""
import json
import os
from pathlib import Path

SETTINGS = Path.home() / ".config/nova/settings.json"

ENGLISH = {
    "برای نمایش MAHVA، نشانگر را به لبهٔ بالای صفحه ببر": "Move the pointer to the top edge to reveal MAHVA",
    "باز کردن دستیار MAHVA": "Open MAHVA assistant",
    "تنظیمات دستگاه": "Device settings",
    "وضعیت سیستم": "System status",
    "MAHVA OS • دستیار محلی": "MAHVA OS • Local assistant",
    "دستیار محلی سیستم‌عامل": "Local operating-system assistant",
    "در حال بررسی مدل…": "Checking the model…",
    "گفتگو": "Chat",
    "راهنمای لینوکس": "Linux help",
    "محلی • خصوصی • آزمایشی": "Local • Private • Preview",
    "سلام، من MAHVA هستم": "Hello, I'm MAHVA",
    "دستیار سبک لینوکس؛ اجرا و پردازش روی همین دستگاه": "A lightweight Linux assistant; everything runs on this device",
    "درخواستت را بنویس؛ می‌توانم راهنمایی کنم و اطلاعات خواندنی سیستم را بررسی کنم.": "Type a request. I can guide you and inspect read-only system information.",
    "مشخصات سیستم": "System information",
    "مشخصات سیستم را بررسی کن.": "Check system information.",
    "وضعیت RAM": "RAM status",
    "وضعیت حافظه RAM را بررسی کن.": "Check RAM status.",
    "فضای دیسک": "Disk space",
    "فضای دیسک را بررسی کن.": "Check disk space.",
    "پیامت را بنویس… (Enter برای ارسال)": "Write a message… (Enter to send)",
    "ارسال": "Send",
    "سلام! مدل محلی MAHVA آمادهٔ گفتگو است. برای شروع می‌توانی بپرسی «وضعیت سیستم چطوره؟».": "Hello! The local MAHVA model is ready. Ask about your system to get started.",
    "وضعیت دستگاه": "Device status",
    "برای دریافت اطلاعات زنده، یکی از گزینه‌ها را انتخاب کن.": "Choose an option to retrieve live information.",
    "اطلاعات سیستم": "System information",
    "حافظه و RAM": "Memory and RAM",
    "وضعیت حافظه RAM و Swap را بررسی کن.": "Check RAM and swap usage.",
    "فضای ذخیره‌سازی": "Storage",
    "وضعیت حافظه RAM و Swap را بررسی کن.": "Check RAM and swap usage.",
    "فضای پارتیشن ریشه را بررسی کن.": "Check root filesystem usage.",
    "این ابزارها فقط اطلاعات را می‌خوانند و چیزی را روی سیستم تغییر نمی‌دهند.": "These tools only read information and do not change the system.",
    "راهنمای دستورهای لینوکس": "Linux command guide",
    "نمایش فایل‌ها و پوشه‌های مسیر فعلی": "List files and folders in the current directory",
    "نمایش مسیر فعلی": "Show the current directory",
    "نمایش فضای فایل‌سیستم‌ها": "Show filesystem usage",
    "نمایش وضعیت RAM و Swap": "Show RAM and swap status",
    "نمایش اطلاعات کرنل": "Show kernel information",
    "نمایش مدت روشن بودن سیستم و بار پردازنده": "Show uptime and CPU load",
    "MAHVA این دستورها را توضیح می‌دهد؛ در نسخهٔ آزمایشی متن تولیدشده به شِل آزاد ارسال نمی‌شود.": "MAHVA explains these commands; generated text is never sent to an unrestricted shell in this preview.",
    "تنظیمات": "Settings",
    "کنترل شبکه، دستگاه‌ها، صدا و ظاهر محیط MAHVA": "Manage network, devices, sound and the MAHVA desktop.",
    "شبکه و اینترنت": "Network & Internet",
    "بلوتوث و دستگاه‌ها": "Bluetooth & devices",
    "بلوتوث": "Bluetooth",
    "انگلیسی (آمریکا)": "English (US)",
    "فارسی": "Persian",
    "راست‌دست": "Right-handed",
    "چپ‌دست": "Left-handed",
    "صدا": "Sound",
    "شخصی‌سازی": "Personalization",
    "نمایشگر": "Display",
    "برق و باتری": "Power & battery",
    "ماوس و صفحه‌کلید": "Mouse & keyboard",
    "دربارهٔ سیستم": "About",
    "MAHVA • تنظیمات محلی": "MAHVA • Local settings",
    "تغییرات فقط روی همین نشست زنده اعمال می‌شوند.": "Changes apply to this live session.",
    "مدیریت Wi-Fi، اتصال سیمی و شبکه‌های ذخیره‌شده.": "Manage Wi-Fi, wired connections and saved networks.",
    "روشن یا خاموش‌کردن آداپتور بی‌سیم": "Turn the wireless adapter on or off",
    "جست‌وجوی شبکه‌ها": "Scan for networks",
    "مدیریت اتصال‌ها": "Connections",
    "اتصال‌های Wi-Fi و Ethernet و تنظیمات ذخیره‌شده را ببین.": "View Wi-Fi, Ethernet and saved connection settings.",
    "باز کردن مدیریت شبکه": "Open network manager",
    "مدیریت دستگاه‌های نزدیک و اتصال‌های بلوتوث.": "Manage nearby devices and Bluetooth connections.",
    "روشن یا خاموش‌کردن آداپتور بلوتوث": "Turn the Bluetooth adapter on or off",
    "آداپتور در این دستگاه شناسایی شد.": "An adapter was detected on this device.",
    "در این ماشین مجازی آداپتور بلوتوث در دسترس نیست.": "No Bluetooth adapter is available in this virtual machine.",
    "دستگاه‌های متصل": "Connected devices",
    "هدفون، ماوس و صفحه‌کلیدهای بلوتوثی را مدیریت کن.": "Manage Bluetooth headphones, mice and keyboards.",
    "باز کردن مدیریت Bluetooth": "Open Bluetooth manager",
    "بلندی صدا و دستگاه‌های ورودی و خروجی را کنترل کن.": "Control volume and audio input/output devices.",
    "بلندی صدای خروجی": "Output volume",
    "تنظیم سطح صدای بلندگو یا هدفون": "Adjust speaker or headphone volume",
    "دستگاه‌های صدا": "Audio devices",
    "انتخاب خروجی، میکروفون و کنترل سطح صدا.": "Choose an output, microphone and sound level.",
    "باز کردن تنظیمات صدا": "Open sound settings",
    "پس‌زمینه، حالت شب و حرکت‌های محیط را کنترل کن.": "Control wallpaper, night mode and desktop motion.",
    "روشن": "Light",
    "تیره": "Dark",
    "خودکار": "Automatic",
    "حالت ظاهری": "Appearance mode",
    "خودکار: از ساعت ۱۹ تا ۷ صبح پس‌زمینه و پنل تیره می‌شوند؛ در بقیهٔ ساعات روشن می‌مانند.": "Automatic: the desktop and panel turn dark from 7 PM to 7 AM.",
    "حرکت‌های نرم": "Smooth animations",
    "حرکت‌های اعلان و بازشدن پنل را روشن کن؛ خاموش‌کردن آن مصرف منابع را کمتر می‌کند.": "Use animated notices and panel transitions. Turn them off to reduce motion and resource use.",
    "پس‌زمینهٔ دسکتاپ": "Desktop wallpaper",
    "تصویر سه‌بعدی MAHVA برای حالت روشن و نسخهٔ تاریک آن برای حالت شب.": "MAHVA's light and dark orbital wallpapers.",
    "انتخاب پس‌زمینه": "Choose wallpaper",
    "رزولوشن، چیدمان مانیتورها و مقیاس صفحه را تنظیم کن.": "Configure resolution, monitor layout and display scaling.",
    "تنظیمات نمایشگر": "Display settings",
    "انتخاب رزولوشن، نرخ نوسازی و چیدمان نمایشگرها.": "Choose resolution, refresh rate and monitor layout.",
    "باز کردن تنظیمات نمایشگر": "Open display settings",
    "تنظیمات پنجره‌ها": "Window settings",
    "رفتار پنجره‌ها، تمرکز و جلوه‌های دسکتاپ.": "Configure window behavior, focus and desktop effects.",
    "باز کردن تنظیمات پنجره": "Open window settings",
    "مدیریت مصرف انرژی و رفتار دستگاه هنگام بیکاری.": "Manage power use and idle behavior.",
    "مدیریت انرژی": "Power management",
    "تنظیم خاموش‌شدن نمایشگر و حالت‌های کم‌مصرف.": "Configure display blanking and power-saving modes.",
    "تنظیمات انرژی": "Power settings",
    "سرعت اشاره‌گر، چیدمان صفحه‌کلید و میان‌برها.": "Pointer speed, keyboard layout and shortcuts.",
    "صفحه‌کلید": "Keyboard",
    "چیدمان زبان‌ها، تکرار کلید و میان‌برهای صفحه‌کلید.": "Keyboard layouts, key repeat and shortcuts.",
    "تنظیم صفحه‌کلید": "Configure keyboard",
    "ماوس و تاچ‌پد": "Mouse & touchpad",
    "سرعت، شتاب، اسکرول و رفتار کلیک.": "Speed, acceleration, scrolling and click behavior.",
    "تنظیم ماوس": "Configure mouse",
    "دربارهٔ MAHVA": "About MAHVA",
    "اطلاعات نسخه و ابزارهای نگهداری سیستم.": "Version information and system maintenance tools.",
    "MAHVA OS 0.5.1\nDebian 13 • XFCE • مدل محلی Qwen3.5 0.8B\nمحیط Live آزمایشی؛ نصب روی دیسک در این نسخه فعال نیست.": "MAHVA OS 0.6.0\nDebian 13 • XFCE • Local Qwen3.5 0.8B model\nLive preview with a graphical installer.",
    "مدیریت منابع": "System monitor",
    "مصرف پردازنده، حافظه و پردازش‌ها را مشاهده کن.": "View CPU, memory and running processes.",
    "باز کردن مدیر وظایف": "Open task manager",
    "تنظیمات کامل XFCE": "Advanced XFCE settings",
    "دسترسی به سایر تنظیمات پیشرفتهٔ محیط دسکتاپ.": "Open the advanced desktop settings manager.",
    "باز کردن تنظیمات کامل": "Open all settings",
    "برنامه باز شد.": "Application opened.",
    "حرکت‌های نرم روشن شد.": "Smooth motion enabled.",
    "حرکت‌های رابط کم شد تا مصرف منابع پایین‌تر بیاید.": "Reduced motion enabled to save resources.",
    "وضعیت شبکه در دسترس نیست.": "Network status is unavailable.",
    "NetworkManager در دسترس نیست.": "NetworkManager is unavailable.",
    "Wi-Fi روشن شد.": "Wi-Fi enabled.",
    "Wi-Fi خاموش شد.": "Wi-Fi disabled.",
    "تغییر وضعیت Wi-Fi ممکن نشد.": "Could not change Wi-Fi state.",
    "Bluetooth روشن شد.": "Bluetooth enabled.",
    "Bluetooth خاموش شد.": "Bluetooth disabled.",
    "تغییر وضعیت Bluetooth ممکن نشد.": "Could not change Bluetooth state.",
    "در حال جست‌وجوی شبکه‌های بی‌سیم…": "Scanning for wireless networks…",
    "شبکه‌ای پیدا نشد.": "No networks found.",
    "شبکه‌های Wi-Fi": "Wi-Fi networks",
    "جست‌وجوی شبکه‌ها تمام شد.": "Network scan completed.",
    "بستن": "Close",
    "وضعیت دستگاه به‌روزرسانی شد.": "Device status updated.",
    "حالت روشن فعال شد.": "Light mode enabled.",
    "حالت شب فعال شد.": "Dark mode enabled.",
    "حالت شب خودکار فعال شد؛ زمان‌بندی ۱۹ تا ۷.": "Automatic night mode enabled (7 PM–7 AM).",
    "تنظیمات سیستم باز نشد: {exc}": "Could not open system settings: {exc}",
    "یک درخواست در حال پردازش است.": "A request is already being processed.",
    "در حال فکر کردن…": "Thinking…",
    "پاسخی دریافت نشد.": "No response received.",
    "خطا": "Error",
    "سرویس مدل هنوز آماده نیست یا ارتباط محلی برقرار نشد.": "The model service is not ready or the local connection failed.",
    "در پردازش درخواست خطایی رخ داد.": "An error occurred while processing the request.",
    "وضعیت سیستم را بررسی کن.": "Check system status.",
    "● مدل آماده است": "● Model ready",
    "● مدل در حال راه‌اندازی": "● Model starting",
    "مرکز کنترل": "Control Center",
    "مزاحم نشو": "Do Not Disturb",
    "تقویم": "Calendar",
    "تنظیم اعلان‌ها": "Notification settings",
    "اتصال فعال • ": "Connected • ",
    "اتصال شبکه برقرار نیست": "No network connection",
    "بلندی صدا": "Volume",
    "حالت شب: ": "Night mode: ",
    "☀ حالت روشن": "☀ Light mode",
    "☾ حالت شب": "☾ Dark mode",
    "◐ شب خودکار": "◐ Automatic night mode",
}


ENGLISH.update({'MAHVA OS 0.6.0\\nDebian 13 • XFCE • مدل محلی Qwen3.5 0.8B\\nمحیط Live آزمایشی؛ نصب روی دیسک در این نسخه فعال نیست.': 'MAHVA OS 0.6.0\\nDebian 13 • XFCE • Local Qwen3.5 0.8B model\\nLive preview with a graphical installer.', 'Qwen3.5 0.8B روی پردازندهٔ همین رایانه اجرا می\u200cشود.': "Qwen3.5 0.8B runs on this computer's CPU.", 'ابزار خواندنی با خطا روبه\u200cرو شد.': 'The read-only system tool returned an error.', 'اجرای خودکار مدل محلی': 'Start the local model automatically', 'اجرای راه\u200cانداز اولیه': 'Run first-time setup', 'اجرای مدل اکنون': 'Start model now', 'ارتباط محلی دستیار با خطا روبه\u200cرو شد.': 'The local assistant connection failed.', 'انگلیسی': 'English', 'انگلیسی + فارسی': 'English + Persian', 'این عملیات در نسخه آزمایشی فعال نیست.': 'This operation is not enabled in the preview.', 'این مسیر یک پوشه قابل\u200cنمایش نیست.': 'This path is not a browsable directory.', 'این پوشه خالی است.': 'This folder is empty.', 'با جزئیات': 'Detailed', 'باز کردن تنظیمات ورودی': 'Open input settings', 'برای تغییر سریع زبان از Alt+Shift استفاده کن.': 'Use Alt+Shift to switch keyboard languages.', 'تمام گزینه\u200cهای اولیهٔ زبان، مدل و ظاهر را دوباره مرور کن.': 'Review the initial language, model and appearance choices again.', 'تنظیمات تکرار کلید، میان\u200cبرها و رفتار تاچ\u200cپد.': 'Configure key repeat, shortcuts and touchpad behavior.', 'تنظیمات دستیار ذخیره شد؛ در پیام بعدی اعمال می\u200cشود.': 'Assistant preferences saved; they apply to the next message.', 'تنظیمات صفحه\u200cکلید و ماوس اعمال و ذخیره شد.': 'Keyboard and mouse settings were applied and saved.', 'تنظیمات پیشرفته': 'Advanced settings', 'توقف مدل': 'Stop model', 'جهت ماوس': 'Mouse handedness', 'خواندن این پوشه امکان\u200cپذیر نیست.': 'This folder could not be read.', 'درخواست اجرای مدل ارسال شد.': 'Model start request sent.', 'درخواست توقف مدل ارسال شد.': 'Model stop request sent.', 'دسترسی به مسیر خارج از پوشه شخصی مجاز نیست.': 'Access outside the home folder is not allowed.', 'دستیار هوشمند': 'AI assistant', 'دکمهٔ اصلی ماوس را برای دست چپ یا راست تنظیم کن.': 'Choose the primary mouse button for left- or right-handed use.', 'ذخیره و اعمال ورودی\u200cها': 'Save and apply input settings', 'راه\u200cاندازی اولیه': 'First-time setup', 'زبان پاسخ دستیار': 'Assistant response language', 'زبان پاسخ می\u200cتواند با زبان پیام هماهنگ شود یا ثابت بماند.': 'The response language can follow your message or stay fixed.', 'ساختار پیام معتبر نیست.': 'Invalid message structure.', 'سبک پاسخ': 'Response style', 'سرعت اشاره\u200cگر': 'Pointer speed', 'فایل': 'File', 'فهرست پوشه شخصی': 'Home folder listing', 'متعادل': 'Balanced', 'متوجه درخواستت نشدم؛ دوباره ساده\u200cتر بپرس.': 'I did not understand. Please try asking in a simpler way.', 'محتویات پوشه:\\n': 'Folder contents:\\n', 'مدل روی همین دستگاه اجرا می\u200cشود؛ خاموش\u200cکردن آن حافظه را آزاد می\u200cکند.': 'The model runs on this device. Turning it off frees memory.', 'مدل محلی': 'Local model', 'مدل هنوز آماده نیست؛ چند لحظه بعد دوباره امتحان کن.': 'The model is not ready yet. Try again in a moment.', 'مدیریت اجرای مدل محلی، زبان پاسخ و میزان جزئیات.': 'Manage the local model, response language and level of detail.', 'مسیر درخواست\u200cشده معتبر نیست.': 'The requested path is invalid.', 'مقدار منفی آرام\u200cتر و مقدار مثبت سریع\u200cتر است.': 'Negative values are slower; positive values are faster.', 'میزان جزئیات پاسخ\u200cهای دستیار را انتخاب کن.': "Choose how detailed the assistant's answers should be.", 'نامشخص': 'Unknown', 'نتیجه': 'Result', 'هماهنگ با زبان پیام': 'Follow the message language', 'وضعیت حافظه': 'Memory status', 'وضعیت دیسک': 'Disk status', 'پاسخ مدل قابل تشخیص نبود.': 'The model response could not be understood.', 'پاسخ مدل قابل پردازش نبود؛ دوباره امتحان کن.': 'The model response could not be processed. Please try again.', 'پوشه': 'Folder', 'پیام کاربر دریافت نشد.': 'No user message was received.', 'چیدمان زبان، جهت ماوس و سرعت اشاره\u200cگر را مدیریت کن.': 'Manage keyboard layouts, mouse handedness and pointer speed.', 'چیدمان صفحه\u200cکلید': 'Keyboard layout', 'کنترل سرویس مدل ممکن نشد: {exc}': 'Could not control the model service: {exc}', 'کوتاه': 'Concise'})

ENGLISH.update({
    "MAHVA OS 0.6.0\nDebian 13 • XFCE • مدل محلی Qwen3.5 0.8B\nمحیط Live؛ نصب فقط با انتخاب صریح کاربر آغاز می‌شود.": "MAHVA OS 0.6.0\nDebian 13 • XFCE • Local Qwen3.5 0.8B model\nLive desktop; installation starts only when you choose it.",
    "زبان، ورودی‌ها و ظاهر اولیه را دوباره انتخاب کن.": "Choose language, input devices and appearance again.",
    "محتویات پوشه:\n": "Folder contents:\n",
})

ENGLISH.update({
    "English": "English",
    "زبان محیط": "Desktop language",
    "زبان منوها و برنامه‌های MAHVA در ورود بعدی تغییر می‌کند.": "MAHVA menus and applications will use this language at the next sign-in.",
    "سبک پس‌زمینه": "Wallpaper style",
    "بین پس‌زمینهٔ مداری MAHVA و ترکیب رنگ پاستلی انتخاب کن.": "Choose the MAHVA orbital wallpaper or the pastel color design.",
    "MAHVA Orbital": "MAHVA Orbital",
    "Pastel": "Pastel",
    "مداری MAHVA": "MAHVA Orbital",
    "پاستلی": "Pastel",
    "پس‌زمینه به‌روزرسانی شد.": "Wallpaper updated.",
    "تنظیمات صفحه‌کلید و ماوس ذخیره شد؛ زبان در ورود بعدی کامل اعمال می‌شود.": "Keyboard and mouse settings saved; the language is fully applied at next sign-in.",
})

ENGLISH_NORMALIZED = {key.replace('\u200c', ''): value for key, value in ENGLISH.items()}


def language():
    try:
        settings = json.loads(SETTINGS.read_text(encoding="utf-8"))
        if settings.get("setup_complete") and settings.get("language") in ("fa", "en"):
            return settings["language"]
    except (OSError, ValueError, TypeError):
        pass
    return "en" if os.environ.get("LANG", "").startswith("en") else "fa"


def tr(text):
    if not isinstance(text, str) or language() != "en":
        return text
    key = text.replace("\u200c", "")
    return ENGLISH_NORMALIZED.get(key, ENGLISH.get(text, text))


def is_rtl():
    return language() == "fa"

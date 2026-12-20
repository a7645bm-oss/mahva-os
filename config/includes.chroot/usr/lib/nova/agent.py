#!/usr/bin/python3
"""MAHVA OS local Persian agent: typed read-only tools, no shell execution."""
import json
import os
import platform
import shutil
import urllib.error
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from i18n import tr

LLM_URL = "http://127.0.0.1:8088/v1/chat/completions"
HEALTH_URL = "http://127.0.0.1:8088/health"
MODEL_NAME = "mahva-qwen3.5-0.8b"
HOST = "127.0.0.1"
PORT = 8765
MAX_BODY = 24 * 1024
API_KEY_FILE = Path(os.environ.get("NOVA_LLM_API_KEY_FILE", "/etc/nova/llm-api-key"))
PREFERENCES_FILE = Path("/var/lib/mahva/settings.json")

try:
    API_KEY = API_KEY_FILE.read_text(encoding="utf-8").strip()
except OSError:
    API_KEY = ""

def load_preferences():
    try:
        value = json.loads(PREFERENCES_FILE.read_text(encoding="utf-8"))
        return value if isinstance(value, dict) else {}
    except (OSError, ValueError, TypeError):
        return {}


def save_preferences(value):
    if not isinstance(value, dict):
        raise ValueError("preferences must be an object")
    current = load_preferences()
    validators = {
        "language": lambda v: v in ("fa", "en"),
        "keyboard_layout": lambda v: v in ("us", "ir", "us,ir"),
        "mouse_left_handed": lambda v: isinstance(v, bool),
        "mouse_speed": lambda v: isinstance(v, (int, float)) and not isinstance(v, bool) and -1 <= float(v) <= 1,
        "model_autostart": lambda v: isinstance(v, bool),
        "model_style": lambda v: v in ("concise", "balanced", "detailed"),
        "model_language": lambda v: v in ("auto", "fa", "en"),
        "appearance": lambda v: v in ("auto", "light", "dark"),
        "wallpaper_style": lambda v: v in ("orbit", "pastel"),
        "animations": lambda v: isinstance(v, bool),
        "setup_complete": lambda v: isinstance(v, bool),
    }
    for key, validator in validators.items():
        if key in value and validator(value[key]):
            current[key] = value[key]
    PREFERENCES_FILE.parent.mkdir(parents=True, exist_ok=True)
    temporary = PREFERENCES_FILE.with_suffix(".tmp")
    temporary.write_text(json.dumps(current, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    os.chmod(temporary, 0o640)
    os.replace(temporary, PREFERENCES_FILE)
    return current


def system_prompt():
    prefs = load_preferences()
    reply_language = prefs.get("model_language", "auto")
    if reply_language == "en":
        prompt = """You are MAHVA, a helpful Linux desktop assistant. Reply in English.
Return only JSON matching the provided schema. For normal answers use type=message,
tool="", and arguments={}. Use type=tool_call only when a read-only tool is needed.
For live information use only get_system_info, get_memory_status, get_disk_status,
or list_home. Never execute shell commands or modify system settings, files,
permissions, packages, services, or partitions."""
    elif reply_language == "fa":
        prompt = """تو MAHVA، دستیار لینوکس هستی و به فارسی پاسخ می‌دهی. فقط JSON مطابق schema بده.
پاسخ عادی را با type=message، tool="" و arguments={} بده. فقط در صورت نیاز از type=tool_call و ابزارهای خواندنی مجاز استفاده کن.
هرگز شِل اجرا نکن و تنظیمات، فایل‌ها، مجوزها، بسته‌ها، سرویس‌ها یا پارتیشن‌ها را تغییر نده."""
    else:
        prompt = """You are MAHVA, a helpful Linux desktop assistant. Reply in the same language as the user's latest message.
Return only JSON matching the provided schema. For normal answers use type=message,
tool="", and arguments={}. Use type=tool_call only when needed, with a read-only
tool from this allowlist: get_system_info, get_memory_status, get_disk_status,
list_home. Never execute shell commands or modify files, settings, permissions,
packages, services, or partitions."""
    style = prefs.get("model_style", "balanced")
    style_rules = {
        "concise": "Keep answers concise and direct, usually one to three short sentences.",
        "detailed": "Give a clear, more detailed explanation with helpful steps when appropriate.",
        "balanced": "Use a balanced level of detail and explain unfamiliar terms briefly.",
    }
    return prompt + "\n" + style_rules.get(style, style_rules["balanced"])


RESPONSE_SCHEMA = {
    "type": "object",
    "properties": {
        "type": {"type": "string", "enum": ["message", "tool_call"]},
        "message": {"type": "string"},
        "tool": {
            "type": "string",
            "enum": ["", "get_system_info", "get_memory_status",
                     "get_disk_status", "list_home"]
        },
        "arguments": {
            "type": "object",
            "properties": {"path": {"type": "string"}},
            "additionalProperties": False
        }
    },
    "required": ["type", "message", "tool", "arguments"],
    "additionalProperties": False
}

def api_headers():
    headers = {"Content-Type": "application/json"}
    if API_KEY:
        headers["Authorization"] = "Bearer " + API_KEY
    return headers

def request_json(url, payload=None, timeout=30):
    if payload is None:
        request = urllib.request.Request(url, headers=api_headers(), method="GET")
    else:
        request = urllib.request.Request(
            url,
            data=json.dumps(payload, ensure_ascii=False).encode("utf-8"),
            headers=api_headers(),
            method="POST"
        )
    with urllib.request.urlopen(request, timeout=timeout) as response:
        return json.loads(response.read().decode("utf-8"))

def meminfo():
    values = {}
    try:
        for line in Path("/proc/meminfo").read_text().splitlines():
            key, rest = line.split(":", 1)
            parts = rest.strip().split()
            if parts:
                values[key] = int(parts[0]) * (1024 if len(parts) > 1 and parts[1] == "kB" else 1)
    except (OSError, ValueError):
        pass
    return values

def system_info(_args):
    distro = "Linux"
    try:
        for line in Path("/etc/os-release").read_text().splitlines():
            if line.startswith("PRETTY_NAME="):
                distro = line.split("=", 1)[1].strip().strip('"')
                break
    except OSError:
        pass
    seconds = 0
    try:
        seconds = int(float(Path("/proc/uptime").read_text().split()[0]))
    except (OSError, ValueError, IndexError):
        pass
    days, rem = divmod(seconds, 86400)
    hours = rem // 3600
    uptime = f"{days} روز و {hours} ساعت" if days else f"{hours} ساعت"
    return (
        f"سیستم‌عامل: {distro}\n"
        f"کرنل: {platform.release()}\n"
        f"معماری: {platform.machine()}\n"
        f"پردازنده منطقی: {os.cpu_count() or tr('نامشخص')}\n"
        f"مدت روشن بودن: {uptime}"
    )

def memory_status(_args):
    data = meminfo()
    total = data.get("MemTotal", 0)
    available = data.get("MemAvailable", data.get("MemFree", 0))
    swap_total = data.get("SwapTotal", 0)
    swap_free = data.get("SwapFree", 0)
    gib = 1024 ** 3
    return (
        f"RAM کل: {total / gib:.2f} گیگابایت\n"
        f"RAM در دسترس: {available / gib:.2f} گیگابایت\n"
        f"RAM مصرف‌شده: {max(0, total - available) / gib:.2f} گیگابایت\n"
        f"Swap مصرف‌شده: {(swap_total - swap_free) / gib:.2f} از {swap_total / gib:.2f} گیگابایت"
    )

def disk_status(_args):
    usage = shutil.disk_usage("/")
    gib = 1024 ** 3
    return (
        f"فضای ریشه (/):\n"
        f"کل: {usage.total / gib:.1f} گیگابایت\n"
        f"استفاده‌شده: {usage.used / gib:.1f} گیگابایت\n"
        f"آزاد: {usage.free / gib:.1f} گیگابایت"
    )

def list_home(args):
    home = Path.home().resolve()
    rel = args.get("path") or "."
    if not isinstance(rel, str) or len(rel) > 180 or "\x00" in rel:
        return tr('مسیر درخواست\u200cشده معتبر نیست.')
    target = (home / rel).resolve()
    if target != home and home not in target.parents:
        return tr('دسترسی به مسیر خارج از پوشه شخصی مجاز نیست.')
    if not target.is_dir():
        return tr('این مسیر یک پوشه قابل\u200cنمایش نیست.')
    try:
        entries = sorted(target.iterdir(), key=lambda p: (not p.is_dir(), p.name.lower()))[:40]
    except OSError:
        return tr('خواندن این پوشه امکان\u200cپذیر نیست.')
    if not entries:
        return tr('این پوشه خالی است.')
    lines = [(tr('پوشه') if item.is_dir() else tr('فایل')) + ": " + item.name for item in entries]
    return tr('محتویات پوشه:\n') + "\n".join(lines)

TOOLS = {
    "get_system_info": system_info,
    "get_memory_status": memory_status,
    "get_disk_status": disk_status,
    "list_home": list_home
}

def model_answer(messages):
    payload = {
        "model": MODEL_NAME,
        "messages": [{"role": "system", "content": system_prompt()}] + messages[-6:],
        "chat_template_kwargs": {"enable_thinking": False},
        "response_format": {
            "type": "json_schema",
            "json_schema": {
                "name": "nova_action",
                "strict": True,
                "schema": RESPONSE_SCHEMA
            }
        },
        "temperature": 0.1,
        "top_p": 0.8,
        "max_tokens": {"concise": 96, "balanced": 128, "detailed": 192}.get(load_preferences().get("model_style", "balanced"), 128),
        "stream": False
    }
    result = request_json(LLM_URL, payload, timeout=210)
    choices = result.get("choices", [])
    if not choices:
        raise ValueError("empty model response")
    content = choices[0].get("message", {}).get("content", "")
    if not isinstance(content, str):
        raise ValueError("invalid model response")
    return json.loads(content)

def handle_chat(messages):
    if not isinstance(messages, list):
        return tr('ساختار پیام معتبر نیست.')
    clean = []
    for item in messages[-8:]:
        if not isinstance(item, dict):
            continue
        role, content = item.get("role"), item.get("content")
        if role in ("user", "assistant") and isinstance(content, str):
            clean.append({"role": role, "content": content[:1000]})
    if not clean or clean[-1]["role"] != "user":
        return tr('پیام کاربر دریافت نشد.')

    result = model_answer(clean)
    kind = result.get("type")
    if kind == "message":
        message = result.get("message", "")
        return message[:2400] if isinstance(message, str) and message else tr('متوجه درخواستت نشدم؛ دوباره ساده\u200cتر بپرس.')
    if kind != "tool_call":
        return tr('پاسخ مدل قابل تشخیص نبود.')

    name = result.get("tool")
    args = result.get("arguments", {})
    if name not in TOOLS or not isinstance(args, dict):
        return tr('این عملیات در نسخه آزمایشی فعال نیست.')
    try:
        output = TOOLS[name](args)
    except Exception:
        return tr('ابزار خواندنی با خطا روبه\u200cرو شد.')
    titles = {
        "get_system_info": tr('مشخصات سیستم'),
        "get_memory_status": tr('وضعیت حافظه'),
        "get_disk_status": tr('وضعیت دیسک'),
        "list_home": tr('فهرست پوشه شخصی')
    }
    return titles.get(name, tr('نتیجه')) + ":\n" + str(output)[:2600]

def json_reply(handler, status, payload):
    raw = json.dumps(payload, ensure_ascii=False).encode("utf-8")
    handler.send_response(status)
    handler.send_header("Content-Type", "application/json; charset=utf-8")
    handler.send_header("Content-Length", str(len(raw)))
    handler.send_header("Cache-Control", "no-store")
    handler.end_headers()
    handler.wfile.write(raw)

class Handler(BaseHTTPRequestHandler):
    server_version = "MAHVAAgent/0.7"

    def log_message(self, fmt, *args):
        return

    def do_GET(self):
        if self.path != "/health":
            json_reply(self, 404, {"ok": False})
            return
        ready = False
        try:
            request_json(HEALTH_URL, timeout=2)
            ready = True
        except Exception:
            pass
        json_reply(self, 200, {"ok": True, "model_ready": ready, "model": MODEL_NAME})

    def do_POST(self):
        if self.path not in ("/chat", "/preferences"):
            json_reply(self, 404, {"ok": False, "error": "not found"})
            return
        if self.path == "/preferences":
            content_type = self.headers.get("Content-Type", "").split(";", 1)[0].strip().lower()
            origin = self.headers.get("Origin")
            if content_type != "application/json" or origin not in (None, "null", "http://127.0.0.1", "http://localhost"):
                json_reply(self, 403, {"ok": False, "error": "local application request required"})
                return
        try:
            length = int(self.headers.get("Content-Length", "0"))
            if length <= 0 or length > MAX_BODY:
                json_reply(self, 413, {"ok": False, "error": "request too large"})
                return
            body = json.loads(self.rfile.read(length).decode("utf-8"))
            if self.path == "/preferences":
                save_preferences(body)
                json_reply(self, 200, {"ok": True, "saved": True})
                return
            answer = handle_chat(body.get("messages", []))
            json_reply(self, 200, {"ok": True, "text": answer})
        except (urllib.error.URLError, TimeoutError):
            json_reply(self, 503, {"ok": False, "error": tr('مدل هنوز آماده نیست؛ چند لحظه بعد دوباره امتحان کن.')})
        except (ValueError, KeyError, TypeError):
            json_reply(self, 502, {"ok": False, "error": tr('پاسخ مدل قابل پردازش نبود؛ دوباره امتحان کن.')})
        except Exception:
            json_reply(self, 500, {"ok": False, "error": tr('ارتباط محلی دستیار با خطا روبه\u200cرو شد.')})

if __name__ == "__main__":
    ThreadingHTTPServer((HOST, PORT), Handler).serve_forever()

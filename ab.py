# ==============================================================================
# MXMOINFF_AI_ATO_BET - CENTRAL MANAGER NODE (আপডেটেড ও সুরক্ষিত ম্যানেজার কোড)
# ==============================================================================
# Architecture & Enhancements:
# - Streamlined Dual-Platform Engine: Amar Club, DK Win & Tigro Club
# - Shortened Clean Typography: WINGO 30S VIP
# - Anti-Flood Rate-Limiter: Protects Telegram UI Buttons from disappearing
# - Zero-Drop Persistent Control Dashboard (SHOT, BAL, STATS, STOP + STEP WebApp)
# - Ultra-Fast Instant Balance Telemetry on 'BAL' tap (Zero-lag popup)
# - Full Admin Fleet Control with Complete Number & Password Display (/data, /device)
# - Handles 24/7 Continuous Trading & Auto-Target Stop without UI glitches
# ==============================================================================

from __future__ import annotations
import os
import sys

# Ensure python_libs directory is in sys.path
libs_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "python_libs"))
if not os.path.exists(libs_dir):
    libs_dir = "/app/applet/python_libs"
if os.path.exists(libs_dir) and libs_dir not in sys.path:
    sys.path.insert(0, libs_dir)

import subprocess
import time


import threading
import json
import socket
import urllib.request
import urllib.error
import uuid
import base64
import io
import logging

# ==============================================================================
# LOGGING CONFIGURATION
# ==============================================================================
logging.basicConfig(
    level=logging.INFO,
    format='[%(asctime)s] [MANAGER] [%(levelname)s] %(message)s',
    datefmt='%Y-%m-%d %H:%M:%S'
)
logger = logging.getLogger("MANAGER_NODE")

# ==============================================================================
# AUTOMATIC DEPENDENCY BOOTSTRAP
# ==============================================================================
def ensure_dependencies():
    packages = [
        ("pyTelegramBotAPI", "telebot"),
        ("psutil", "psutil"),
        ("requests", "requests"),
        ("urllib3", "urllib3")
    ]
    for pkg_name, import_name in packages:
        try:
            __import__(import_name)
        except ImportError:
            logger.warning(f"Installing missing dependency: {pkg_name}...")

ensure_dependencies()

import telebot
from telebot.types import InlineKeyboardMarkup, InlineKeyboardButton, WebAppInfo, InputMediaPhoto
from telebot.apihelper import ApiTelegramException

# ==============================================================================
# CENTRALIZED UNICODE STYLING & TYPOGRAPHY SYSTEM
# ==============================================================================
VIP_ALPHA_MAP = {
    c: v for c, v in zip("ABCDEFGHIJKLMNOPQRSTUVWXYZ", "𝐀𝐁𝐂𝐃𝐄𝐅𝐆𝐇𝐈𝐉𝐊𝐋𝐌𝐍𝐎𝐏𝐐𝐑𝐒𝐓𝐔𝐕𝐖𝐗𝐘𝐙")
}
BOLD_DIGIT_MAP = {d: v for d, v in zip("0123456789", "𝟎𝟏𝟐𝟑𝟒𝟓𝟔𝟕𝟖𝟗")}
SUBSCRIPT_DIGIT_MAP = {d: v for d, v in zip("0123456789", "₀₁₂₃₄₅₆₇₈₉")}

def to_vip_text(text: str) -> str:
    """Converts standard A-Z characters to VIP bold font."""
    return "".join(VIP_ALPHA_MAP.get(c.upper(), c) if c.isalpha() else c for c in str(text))

def to_bold_digits(val) -> str:
    """Converts integers/numbers to bold VIP digits."""
    return "".join(BOLD_DIGIT_MAP.get(d, d) for d in str(val))

def to_subscript_digits(val) -> str:
    """Converts integers/numbers to subscript digits."""
    return "".join(SUBSCRIPT_DIGIT_MAP.get(d, d) for d in str(val))

def format_progress_bar(percent: int) -> str:
    """Generates visual progress filler with subscript digits: ▰▰▰▰▱▱▱▱▱▱ ₄₀%"""
    clamped = max(0, min(100, percent))
    filled = clamped // 10
    empty = 10 - filled
    bar = ("▰" * filled) + ("▱" * empty)
    pct_sub = to_subscript_digits(clamped) + "%"
    return f"{bar} {pct_sub}"

def format_bdt_balance(val) -> str:
    """Formats live balance with exact decimals/paisa: e.g. ৳ 369.34 BDT"""
    try:
        f = float(val)
        return f"৳ {f:.2f} BDT"
    except Exception:
        return f"৳ {val} BDT"

def format_bdt_target(val) -> str:
    """Formats target balance: e.g. ৳ 500 BDT"""
    try:
        f = float(val)
        return f"৳ {int(f)} BDT"
    except Exception:
        return f"৳ {val} BDT"

# ==============================================================================
# CONFIGURATION & CONSTANTS
# ==============================================================================
TOKEN = os.environ.get("BOT_TOKEN", "").strip()  # fix48 token শুধু env/prompt থেকে
if not TOKEN:
    raise SystemExit("BOT_TOKEN env required; run_bot.py দিয়ে চালাও")
bot = telebot.TeleBot(TOKEN, parse_mode="HTML")

CHANNEL_USERNAME = os.environ.get("CHANNEL_USERNAME", "@mxmoinff")
CHANNEL_URL = os.environ.get("CHANNEL_URL", "https://t.me/mxmoinff")
SUPER_ADMIN_ID = int(os.environ.get("SUPER_ADMIN_ID", 7984412790))
OWNER_USERNAME = os.environ.get("OWNER_USERNAME", "@mxmoinff")

FIREBASE_RTDB_URL = os.environ.get("FIREBASE_RTDB_URL", "https://mxmoi-7c3c4-default-rtdb.firebaseio.com")
# fix103 web Admin Panel sync (env-only; secret code/chat-এ নয়)
ADMIN_PANEL_URL = os.environ.get("ADMIN_PANEL_URL", "https://mxmoinff-ai-wingo-30s-1.ai.studio").strip().rstrip("/")
BOT_SYNC_SECRET = os.environ.get("BOT_SYNC_SECRET", "").strip()
PREDICTION_API_URL = os.environ.get("PREDICTION_API_URL", "https://wingo-30s-signal-engine.ai.studio/pid.json")  # fix75 manager pid
STEP_WEBAPP_URL = "https://medieval-pink-yqnjxslo-dpigvbtrsg8t.edgeone.dev/"

NODE_ID = f"mgr_{socket.gethostname()}_{os.getpid()}_{uuid.uuid4().hex[:6]}"

SPINNER_FRAMES = ["◴", "◷", "◶", "◵"]

user_sessions = {}
active_sessions = {}
_fix86_stopped_sids = set()  # fix86

PLATFORMS = {
    "site_amarclub": {
        "name": "Amar Club",
        "login": "https://amarclub1.com/#/login",
        "wingo": "https://amarclub1.com/#/saasLottery/WinGo?gameCode=WinGo_30S&lottery=WinGo"
    },
    "site_dkwin": {
        "name": "DK Win",
        "login": "https://dkwin6.com/#/login",
        "wingo": "https://dkwin6.com/#/saasLottery/WinGo?gameCode=WinGo_30S&lottery=WinGo"
    },
    "site_tigroclub": {
        "name": "Tigro Club",
        "login": "https://www.tigro999.com/#/login",
        "wingo": "https://www.tigro999.com/#/saasLottery/WinGo?gameCode=WinGo_30S&lottery=WinGo"
    }
}

# ==============================================================================
# HELPER UTILITIES & ANTI-FLOOD UI EDITORS
# ==============================================================================
def safe_delete_message(chat_id, message_id):
    if not message_id:
        return
    try:
        bot.delete_message(chat_id=chat_id, message_id=message_id)
    except Exception:
        pass

def safe_edit_dashboard(chat_id, message_id, text, reply_markup=None, sid=None):
    if not message_id:
        return None

    sess = active_sessions.get(sid, {}) if sid else {}
    now = time.time()
    
    if sess.get("last_rendered_text") == text:
        return message_id

    if now - sess.get("last_edit_time", 0) < 1.2:
        return message_id

    try:
        bot.edit_message_text(
            text=text,
            chat_id=chat_id,
            message_id=message_id,
            reply_markup=reply_markup
        )
        if sess:
            sess["last_edit_time"] = now
            sess["last_rendered_text"] = text
        return message_id
    except ApiTelegramException as e:
        err_text = str(e).lower()
        if "message is not modified" in err_text:
            return message_id
        elif "too many requests" in err_text or "flood" in err_text:
            logger.warning(f"Telegram flood limit active for {chat_id}. Holding edit.")
            return message_id
        elif "message to edit not found" in err_text or "message can't be edited" in err_text:
            try:
                new_msg = bot.send_message(chat_id, text, reply_markup=reply_markup)
                if sess:
                    sess["last_dashboard_msg_id"] = new_msg.message_id
                    sess["last_edit_time"] = now
                    sess["last_rendered_text"] = text
                return new_msg.message_id
            except Exception:
                pass
    except Exception as ex:
        logger.debug(f"Dashboard edit exception: {ex}")
    return message_id

# ==============================================================================
# FIREBASE RESILIENT SYNCHRONIZER
# ==============================================================================
def firebase_sync_http(path: str, method: str = "GET", payload=None, timeout: float = 3.5):
    url = f"{FIREBASE_RTDB_URL.rstrip('/')}/{path.strip('/')}.json"
    raw_data = None
    headers = {"Content-Type": "application/json"}
    if payload is not None:
        raw_data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(url, data=raw_data, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as response:
            res_content = response.read()
            if res_content:
                return json.loads(res_content.decode("utf-8"))
            return None
    except Exception:
        return None


# ==============================================================================
# fix103 WEB ADMIN PANEL SYNC (masked account only; password কখনো নয়)
# Panel unreachable হলে fail-open: log শুধু, bot চলবে। Explicit blocked/stop
# response এলেই কেবল login/trading বন্ধ হবে।
# ==============================================================================
def _panel_sync_http(path, method="GET", payload=None, timeout=2.5):
    """Admin Panel API call; X-Bot-Secret header. ব্যর্থ হলে None (fail-open)।"""
    if not ADMIN_PANEL_URL or not BOT_SYNC_SECRET:
        return None
    url = ADMIN_PANEL_URL + "/" + str(path).lstrip("/")
    raw_data = None
    headers = {"Content-Type": "application/json",
               "X-Bot-Secret": BOT_SYNC_SECRET}
    if payload is not None:
        raw_data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(url, data=raw_data, headers=headers,
                                 method=method)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as response:
            res_content = response.read()
            if res_content:
                return json.loads(res_content.decode("utf-8"))
            return {}
    except Exception as ex:
        print(f"[MANAGER] fix103 panel sync fail-open path={path} err={type(ex).__name__}",
              flush=True)
        return None


def _panel_control(chat_id, session_id=None):
    """GET /api/bot/control; unreachable হলে {} (fail-open, blocked নয়)।"""
    path = f"/api/bot/control?chatId={chat_id}"
    if session_id:
        path += f"&sessionId={session_id}"
    data = _panel_sync_http(path, "GET")
    return data if isinstance(data, dict) else {}


def _panel_is_blocked(chat_id):
    if is_admin(chat_id):
        return False
    ctrl = _panel_control(chat_id)
    return bool(ctrl.get("isBlocked") or ctrl.get("blocked"))


def _panel_session_payload(chat_id, sid, sess, ev_data, ev_type):
    """LIVE SESSION DETAILS payload; accountMasked ছাড়া নম্বর/password নয়।"""
    sess = sess or {}
    ev_data = ev_data or {}
    profile = user_sessions.get(chat_id, {}) if chat_id is not None else {}
    status_map = {
        "LOGIN_SUCCESS": "ONLINE", "WINGO_READY": "ONLINE",
        "LIVE_TELEMETRY": "TRADING",
        "BALANCE_RESPONSE": "TRADING" if sess.get("is_trading") else "ONLINE",
        "TARGET_ACHIEVED": "STOPPED", "STOP_LOSS": "STOPPED",
    }
    status = status_map.get(ev_type, "ONLINE")
    def _num(*values, default=0.0):
        for value in values:
            try:
                if value is not None:
                    return float(value)
            except (TypeError, ValueError):
                pass
        return default
    balance = _num(ev_data.get("live_balance"),
                   ev_data.get("current_balance"),
                   ev_data.get("final_balance"),
                   sess.get("current_balance"), sess.get("cur_bal"))
    return {
        "sessionId": str(sid or ""),
        "chatId": chat_id,
        "telegramId": profile.get("telegram_id") or chat_id,
        "name": profile.get("name") or sess.get("name") or "",
        "username": profile.get("username") or sess.get("username") or "",
        "platform": ev_data.get("site_name") or sess.get("site_name") or "",
        "status": status,
        "accountMasked": _fix48_mask_phone(
            ev_data.get("phone") or sess.get("phone")),
        "balance": balance,
        "targetProfit": _num(ev_data.get("target_profit"),
                             sess.get("target_profit")),
        "currentStep": int(_num(ev_data.get("step"),
                                ev_data.get("current_step"),
                                sess.get("current_step"), default=1) or 1),
        "totalSteps": int(_num(ev_data.get("total_steps"),
                               sess.get("total_steps"), default=5) or 5),
        "wins": int(_num(ev_data.get("wins"), sess.get("wins"))),
        "losses": int(_num(ev_data.get("losses"), sess.get("losses"))),
        "worker": ev_data.get("worker_id") or sess.get("assigned_worker") or "",
        "startedAt": sess.get("created_at") or time.time(),
        "lastActiveAt": time.time(),
        "online": status != "STOPPED",
    }


def _panel_post_session(chat_id, sid, sess, ev_data, ev_type):
    payload = _panel_session_payload(chat_id, sid, sess, ev_data, ev_type)
    resp = _panel_sync_http("/api/bot/session", "POST", payload)
    if isinstance(resp, dict) and sess is not None:
        worker_id = sess.get("assigned_worker")
        if worker_id and (resp.get("blocked") or resp.get("isBlocked")):
            relay_action_to_worker(worker_id, {
                "kind": "CANCEL_SESSION", "session_id": sid,
                "chat_id": chat_id})
            print("[MANAGER] fix103 panel blocked -> CANCEL_SESSION", flush=True)
        elif worker_id and (resp.get("stopTrading")
                            or resp.get("stop_trading")):
            relay_action_to_worker(worker_id, {
                "kind": "STOP_TRADING", "session_id": sid,
                "chat_id": chat_id})
            sess["is_trading"] = False
            print("[MANAGER] fix103 panel stopTrading -> STOP_TRADING",
                  flush=True)
    return resp


def _panel_sync_event_async(chat_id, sid, sess, ev_data, ev_type):
    if not ADMIN_PANEL_URL or not BOT_SYNC_SECRET:
        return
    threading.Thread(
        target=_panel_post_session,
        args=(chat_id, sid, dict(sess or {}), dict(ev_data or {}), ev_type),
        daemon=True).start()

# =============================================================================
# fix48 ADMIN PANEL SETTINGS & ACCESS CONTROL
# =============================================================================
_LEGACY_ADMIN_IDS = {7984412790, 8707571669}
_ADMIN_SETTINGS_CACHE = {"data": None, "ts": 0.0}
_USER_ACCESS_CACHE = {}


def _fix48_escape(value):
    return (str(value or "").replace("&", "&amp;")
            .replace("<", "&lt;").replace(">", "&gt;"))


def _fix48_mask_phone(phone):
    text = str(phone or "").strip()
    if not text or text == "N/A":
        return "N/A"
    if "*" in text:
        return text
    if len(text) >= 6:
        return text[:3] + "****" + text[-3:]
    return "****"


def _fix48_default_settings():
    return {
        "passkey_required": True,
        "passkey_hours": 24,
        "passkey_single_use": False,
        "channel_required": True,
        "channel_username": CHANNEL_USERNAME,
        "channel_url": CHANNEL_URL,
        "owner_username": OWNER_USERNAME,
        "maintenance": False,
        "maintenance_text": "Bot maintenance চলছে। কিছুক্ষণ পরে আবার চেষ্টা করো।",
        "welcome_text": "Welcome to high-frequency automated trading.\nPlease select your target trading platform to proceed:",
        "access_message": "An active passkey is required to access the engine.\nContact the administrator to obtain an authorized passkey.",
        "platforms": {key: True for key in PLATFORMS},
        "admin_ids": [],
    }


def get_admin_settings(force=False):
    now_ts = time.time()
    cached = _ADMIN_SETTINGS_CACHE.get("data")
    if cached and not force and now_ts - float(_ADMIN_SETTINGS_CACHE.get("ts") or 0) < 10:
        return json.loads(json.dumps(cached))
    settings = _fix48_default_settings()
    data = firebase_sync_http("admin_settings", "GET", timeout=5.0)
    if isinstance(data, dict):
        for key, value in data.items():
            if key == "platforms" and isinstance(value, dict):
                for platform_key in settings["platforms"]:
                    if platform_key in value:
                        settings["platforms"][platform_key] = bool(value[platform_key])
            elif key == "admin_ids":
                raw_ids = value.values() if isinstance(value, dict) else value
                try:
                    settings["admin_ids"] = sorted({int(x) for x in raw_ids})
                except Exception:
                    settings["admin_ids"] = []
            elif key in settings:
                settings[key] = value
    elif cached:
        settings = json.loads(json.dumps(cached))
    try:
        settings["passkey_hours"] = max(1, min(720, int(settings.get("passkey_hours") or 24)))
    except Exception:
        settings["passkey_hours"] = 24
    for key in ("passkey_required", "passkey_single_use", "channel_required", "maintenance"):
        settings[key] = bool(settings.get(key))
    _ADMIN_SETTINGS_CACHE["data"] = json.loads(json.dumps(settings))
    _ADMIN_SETTINGS_CACHE["ts"] = now_ts
    return json.loads(json.dumps(settings))


def save_admin_settings(settings):
    result = firebase_sync_http("admin_settings", "PUT", settings, timeout=10.0)
    if result is None:
        print("[MANAGER] fix48 admin settings save FAILED", flush=True)
        return False
    _ADMIN_SETTINGS_CACHE["data"] = json.loads(json.dumps(settings))
    _ADMIN_SETTINGS_CACHE["ts"] = time.time()
    print("[MANAGER] fix48 admin settings saved", flush=True)
    return True


def _fix48_update_setting(key, value):
    settings = get_admin_settings(force=True)
    settings[key] = value
    return save_admin_settings(settings)


def is_admin(chat_id):
    try:
        chat_id = int(chat_id)
    except Exception:
        return False
    if chat_id == SUPER_ADMIN_ID or chat_id in _LEGACY_ADMIN_IDS:
        return True
    return chat_id in get_admin_settings().get("admin_ids", [])


def generate_passkey(hours=None, created_by=None):
    settings = get_admin_settings()
    try:
        valid_hours = int(hours or settings.get("passkey_hours") or 24)
    except Exception:
        valid_hours = 24
    valid_hours = max(1, min(720, valid_hours))
    token_str = "KEY-" + uuid.uuid4().hex[:10].upper()
    now_ts = time.time()
    payload = {
        "created_at": now_ts,
        "expires_at": now_ts + valid_hours * 3600,
        "valid_hours": valid_hours,
        "status": "active",
        "created_by": created_by,
    }
    firebase_sync_http(f"passkeys/{token_str}", "PUT", payload, timeout=10.0)
    return token_str


def _fix48_validate_passkey(text):
    key = str(text or "").strip()
    if not key.startswith("KEY-"):
        return None
    key_data = firebase_sync_http(f"passkeys/{key}", "GET", timeout=5.0)
    if not isinstance(key_data, dict) or key_data.get("status") == "revoked":
        return None
    try:
        expires_at = float(key_data.get("expires_at") or 0)
    except Exception:
        return None
    return expires_at if expires_at > time.time() else None


def _fix48_grant_user_access(target_id, hours=None, granted_by=None):
    target_id = int(target_id)
    settings = get_admin_settings()
    try:
        valid_hours = int(hours or settings.get("passkey_hours") or 24)
    except Exception:
        valid_hours = 24
    valid_hours = max(1, min(720, valid_hours))
    expires_at = time.time() + valid_hours * 3600
    firebase_sync_http(
        f"user_access/{target_id}", "PUT",
        {"expires_at": expires_at, "granted_by": granted_by,
         "updated_at": time.time()},
        timeout=10.0)
    user_sessions.setdefault(target_id, {})["pass_expiry"] = expires_at
    _USER_ACCESS_CACHE[target_id] = (time.time(), expires_at)
    return expires_at


def _fix48_revoke_user_access(target_id):
    target_id = int(target_id)
    firebase_sync_http(f"user_access/{target_id}", "DELETE", timeout=10.0)
    if target_id in user_sessions:
        user_sessions[target_id]["pass_expiry"] = 0
    _USER_ACCESS_CACHE[target_id] = (time.time(), 0)
    return True


_BOT_USER_WRITE_CACHE = {}
_BLOCKED_USER_CACHE = {}


def _fix51_admin_ids():
    settings = get_admin_settings()
    return sorted({SUPER_ADMIN_ID} | set(_LEGACY_ADMIN_IDS) |
                  set(settings.get("admin_ids", [])))


def _fix51_register_user(chat_id, telegram_id=None, username=None,
                         first_name=None, last_name=None):
    # fix51 bot user registry; profile text log হবে না
    try:
        chat_id = int(chat_id)
    except Exception:
        return False
    now_ts = time.time()
    if now_ts - float(_BOT_USER_WRITE_CACHE.get(chat_id) or 0) < 60:
        return True
    _BOT_USER_WRITE_CACHE[chat_id] = now_ts
    profile = {
        "chat_id": chat_id,
        "telegram_id": int(telegram_id or chat_id),
        "username": username or "",
        "first_name": first_name or "",
        "last_name": last_name or "",
        "last_seen": now_ts,
    }
    existing = firebase_sync_http(f"bot_users/{chat_id}", "GET", timeout=5.0)
    if isinstance(existing, dict):
        firebase_sync_http(f"bot_users/{chat_id}", "PATCH", profile, timeout=5.0)
    else:
        profile["first_seen"] = now_ts
        profile["blocked"] = False
        firebase_sync_http(f"bot_users/{chat_id}", "PUT", profile, timeout=5.0)
    return True


def _fix51_register_from_user(chat_id, from_user):
    if from_user is not None:  # fix103 panel payload-এর name/username
        _prof = user_sessions.setdefault(chat_id, {})
        _prof["telegram_id"] = getattr(from_user, "id", chat_id)
        _prof["username"] = getattr(from_user, "username", None) or ""
        _prof["name"] = " ".join(
            x for x in (getattr(from_user, "first_name", None),
                        getattr(from_user, "last_name", None)) if x)
    if from_user is None:
        return _fix51_register_user(chat_id)
    return _fix51_register_user(
        chat_id,
        telegram_id=getattr(from_user, "id", chat_id),
        username=getattr(from_user, "username", None),
        first_name=getattr(from_user, "first_name", None),
        last_name=getattr(from_user, "last_name", None),
    )


def _fix51_get_bot_users():
    users = {}
    data = firebase_sync_http("bot_users", "GET", timeout=10.0)
    if isinstance(data, dict):
        for key, value in data.items():
            if isinstance(value, dict):
                record = dict(value)
                record.setdefault("chat_id", int(key) if str(key).lstrip("-").isdigit() else key)
                record.setdefault("telegram_id", record["chat_id"])
                users[str(key)] = record
    access = firebase_sync_http("user_access", "GET", timeout=10.0)
    if isinstance(access, dict):
        for key, value in access.items():
            record = users.setdefault(str(key), {
                "chat_id": int(key) if str(key).lstrip("-").isdigit() else key,
                "telegram_id": int(key) if str(key).lstrip("-").isdigit() else key,
                "blocked": False,
            })
            if isinstance(value, dict):
                record["access_expiry"] = value.get("expires_at")
    sessions = firebase_sync_http("sessions", "GET", timeout=10.0)
    if isinstance(sessions, dict):
        for value in sessions.values():
            if isinstance(value, dict) and value.get("chat_id") is not None:
                key = str(value["chat_id"])
                record = users.setdefault(key, {
                    "chat_id": value["chat_id"],
                    "telegram_id": value["chat_id"],
                    "blocked": False,
                })
                record.setdefault("last_seen", value.get("assigned_at"))
                record["last_platform"] = value.get("site_name")
    for sid, sess in list(active_sessions.items()):
        chat_id = sess.get("chat_id")
        if chat_id is not None:
            record = users.setdefault(str(chat_id), {
                "chat_id": chat_id, "telegram_id": chat_id, "blocked": False})
            record["active_platform"] = sess.get("site_name")
            record["active_balance"] = sess.get("current_balance")
    return users


def _fix51_is_blocked(chat_id):
    if is_admin(chat_id):
        return False
    cached_at, blocked = _BLOCKED_USER_CACHE.get(chat_id, (0, False))
    if time.time() - cached_at < 30:
        return bool(blocked)
    data = firebase_sync_http(f"bot_users/{chat_id}", "GET", timeout=5.0)
    blocked = bool(data.get("blocked")) if isinstance(data, dict) else False
    _BLOCKED_USER_CACHE[chat_id] = (time.time(), blocked)
    return blocked


def _fix51_set_blocked(target_id, blocked, admin_id=None):
    target_id = int(target_id)
    if blocked and is_admin(target_id):
        return False
    existing = firebase_sync_http(f"bot_users/{target_id}", "GET", timeout=5.0)
    if isinstance(existing, dict):
        firebase_sync_http(
            f"bot_users/{target_id}", "PATCH",
            {"blocked": bool(blocked), "blocked_by": admin_id,
             "blocked_at": time.time() if blocked else None},
            timeout=10.0)
    else:
        firebase_sync_http(
            f"bot_users/{target_id}", "PUT",
            {"chat_id": target_id, "telegram_id": target_id,
             "first_seen": time.time(), "last_seen": time.time(),
             "blocked": bool(blocked), "blocked_by": admin_id,
             "blocked_at": time.time() if blocked else None},
            timeout=10.0)
    _BLOCKED_USER_CACHE[target_id] = (time.time(), bool(blocked))
    if blocked:
        _fix48_revoke_user_access(target_id)
    print(f"[MANAGER] fix51 user blocked={bool(blocked)}", flush=True)
    return True


def _fix51_format_ts(ts):
    try:
        ts = float(ts or 0)
    except Exception:
        return "N/A"
    if ts <= 0:
        return "N/A"
    return time.strftime("%Y-%m-%d %H:%M", time.localtime(ts))


def _fix50_set_custom_passkey(text, admin_id):
    # fix50 admin custom passkey; key value log হবে না
    raw = str(text or "").strip().upper().replace(" ", "")
    if raw.startswith("KEY-"):
        raw = raw[4:]
    if not 4 <= len(raw) <= 32:
        return False, "Custom passkey 4 থেকে 32 character দাও।"
    if not all(c.isalnum() or c in "-_" for c in raw):
        return False, "Custom passkey-তে শুধু letter, number, - আর _ ব্যবহার করো।"
    key = "KEY-" + raw
    settings = get_admin_settings()
    valid_hours = int(settings.get("passkey_hours") or 24)
    now_ts = time.time()
    result = firebase_sync_http(
        f"passkeys/{key}", "PUT",
        {"created_at": now_ts,
         "expires_at": now_ts + valid_hours * 3600,
         "valid_hours": valid_hours,
         "status": "active",
         "created_by": admin_id,
         "custom": True},
        timeout=10.0)
    if result is None:
        return False, "Custom passkey save failed। Firebase check করো।"
    print("[MANAGER] fix50 custom passkey saved", flush=True)
    return True, key


def _fix49_activate_passkey(chat_id, key):
    # fix49 direct passkey activation; key value log হবে না
    if _fix51_is_blocked(chat_id):
        return False
    expires_at = _fix48_validate_passkey(key)
    if not expires_at:
        return False
    u = user_sessions.setdefault(chat_id, {})
    u["pass_expiry"] = expires_at
    u["input_mode"] = None
    u["step"] = "CHOOSE_SITE"
    firebase_sync_http(
        f"user_access/{chat_id}", "PUT",
        {"expires_at": expires_at, "updated_at": time.time()},
        timeout=10.0)
    _USER_ACCESS_CACHE[chat_id] = (time.time(), expires_at)
    if get_admin_settings().get("passkey_single_use"):
        revoke_passkey(str(key).strip())
    print("[MANAGER] fix49 passkey activated", flush=True)
    return True


def _fix48_apply_admin_input(mode, text, admin_id):
    value = str(text or "").strip()
    settings = get_admin_settings(force=True)
    if mode == "WAITING_ADMIN_CUSTOM_PASSKEY":
        ok, result = _fix50_set_custom_passkey(value, admin_id)
        if not ok:
            return False, result
        return True, (
            f"Custom passkey set হয়েছে: {result}\n"
            f"Duration: {settings['passkey_hours']} hours")
    if mode == "WAITING_ADMIN_PASSKEY_HOURS":
        try:
            hours = int(value)
        except Exception:
            return False, "Passkey hours 1 থেকে 720-এর মধ্যে সংখ্যা দাও।"
        if not 1 <= hours <= 720:
            return False, "Passkey hours 1 থেকে 720-এর মধ্যে সংখ্যা দাও।"
        settings["passkey_hours"] = hours
        return save_admin_settings(settings), f"Passkey duration এখন {hours} hours।"
    if mode in ("WAITING_ADMIN_GRANT_USER", "WAITING_ADMIN_REVOKE_USER",
                "WAITING_ADMIN_ADD_ADMIN", "WAITING_ADMIN_REMOVE_ADMIN"):
        if not value.isdigit():
            return False, "শুধু numeric Telegram chat ID দাও।"
        target_id = int(value)
        if mode == "WAITING_ADMIN_GRANT_USER":
            _fix48_grant_user_access(target_id, granted_by=admin_id)
            return True, f"User {target_id}-কে {settings['passkey_hours']} hours access দেওয়া হয়েছে।"
        if mode == "WAITING_ADMIN_REVOKE_USER":
            _fix48_revoke_user_access(target_id)
            return True, f"User {target_id}-এর access বন্ধ করা হয়েছে।"
        if mode == "WAITING_ADMIN_ADD_ADMIN":
            admin_ids = sorted(set(settings.get("admin_ids", [])) | {target_id})
            settings["admin_ids"] = admin_ids
            return save_admin_settings(settings), f"User {target_id} এখন admin।"
        if target_id in _LEGACY_ADMIN_IDS or target_id == SUPER_ADMIN_ID:
            return False, "Built-in super admin remove করা যাবে না।"
        if target_id not in settings.get("admin_ids", []):
            return False, "এই ID extra admin list-এ নেই।"
        settings["admin_ids"] = [x for x in settings["admin_ids"] if x != target_id]
        return save_admin_settings(settings), f"User {target_id}-এর admin access বন্ধ করা হয়েছে।"
    if mode in ("WAITING_ADMIN_CHANNEL_USERNAME", "WAITING_ADMIN_OWNER_USERNAME"):
        username = value.lstrip("@")
        if len(username) < 5 or not all(c.isalnum() or c == "_" for c in username):
            return False, "সঠিক Telegram username দাও, যেমন @channelname।"
        key = "channel_username" if mode.endswith("CHANNEL_USERNAME") else "owner_username"
        settings[key] = "@" + username
        return save_admin_settings(settings), f"{key} এখন @{username}।"
    if mode == "WAITING_ADMIN_CHANNEL_URL":
        if not value.startswith("https://t.me/") or len(value) <= len("https://t.me/"):
            return False, "Channel URL https://t.me/... আকারে দাও।"
        settings["channel_url"] = value
        return save_admin_settings(settings), "Channel URL update হয়েছে।"
    if mode in ("WAITING_ADMIN_WELCOME_TEXT", "WAITING_ADMIN_ACCESS_MESSAGE"):
        if not 1 <= len(value) <= 500:
            return False, "Text 1 থেকে 500 character-এর মধ্যে দাও।"
        key = "welcome_text" if mode.endswith("WELCOME_TEXT") else "access_message"
        settings[key] = value
        return save_admin_settings(settings), "Text update হয়েছে।"
    return False, "Unknown admin input mode।"


def _fix48_admin_home_text():
    settings = get_admin_settings()
    platforms_on = [
        PLATFORMS[key]["name"]
        for key, enabled in settings.get("platforms", {}).items()
        if enabled and key in PLATFORMS
    ]
    return (
        f"<b>﴾ ֎ {to_vip_text('ADMIN PANEL')} ֎ ﴿</b>\n\n"
        f"Passkey: <b>{'ON' if settings['passkey_required'] else 'OFF'}</b> "
        f"({settings['passkey_hours']}h)\n"
        f"Channel Join: <b>{'ON' if settings['channel_required'] else 'OFF'}</b> "
        f"{_fix48_escape(settings['channel_username'])}\n"
        f"Maintenance: <b>{'ON' if settings['maintenance'] else 'OFF'}</b>\n"
        f"Platforms: <b>{_fix48_escape(', '.join(platforms_on) or 'NONE')}</b>\n"
        f"Admins: <b>{len(_fix51_admin_ids())}</b> "
        f"(Extra: {len(settings.get('admin_ids', []))})\n\n"
        "নিচের button থেকে সব setting পরিবর্তন করো:"
    )


def measure_network_latency(url: str, timeout: float = 3.5) -> float:
    try:
        start_ts = time.time()
        req = urllib.request.Request(
            url,
            headers={"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"}
        )
        with urllib.request.urlopen(req, timeout=timeout) as response:
            response.read(256)
        return round((time.time() - start_ts) * 1000, 2)
    except Exception:
        return 9999.0

# ==============================================================================
# PASSKEY REPOSITORY & ACCESS VERIFICATION
# ==============================================================================
def generate_24h_passkey() -> str:
    return generate_passkey(24)  # fix48 compatibility wrapper

def revoke_passkey(key_str: str):
    firebase_sync_http(f"passkeys/{key_str}", "DELETE")

def get_all_passkeys() -> dict:
    data = firebase_sync_http("passkeys", "GET")
    if not data or not isinstance(data, dict):
        return {}
    now_ts = time.time()
    valid_keys = {}
    for k, v in list(data.items()):
        if isinstance(v, dict):
            exp = float(v.get("expires_at", 0))
            if exp > now_ts:
                valid_keys[k] = v
            else:
                revoke_passkey(k)
    return valid_keys

def check_channel_membership(user_id):
    if is_admin(user_id):
        return True
    settings = get_admin_settings()
    if not settings.get("channel_required"):
        return True
    try:
        member = bot.get_chat_member(settings["channel_username"], user_id)
        return member.status in ['creator', 'administrator', 'member']
    except Exception:
        return True

def is_user_pass_valid(chat_id):
    if is_admin(chat_id):
        return True
    if _fix51_is_blocked(chat_id):
        return False
    settings = get_admin_settings()
    if settings.get("maintenance"):
        return False
    if not settings.get("passkey_required"):
        return True
    u = user_sessions.setdefault(chat_id, {})
    if time.time() < float(u.get("pass_expiry") or 0):
        return True
    cached_at, cached_expiry = _USER_ACCESS_CACHE.get(chat_id, (0, 0))
    if time.time() - cached_at < 30:
        return time.time() < cached_expiry
    data = firebase_sync_http(f"user_access/{chat_id}", "GET", timeout=5.0)
    expires_at = float(data.get("expires_at") or 0) if isinstance(data, dict) else 0
    _USER_ACCESS_CACHE[chat_id] = (time.time(), expires_at)
    if time.time() < expires_at:
        u["pass_expiry"] = expires_at
        return True
    return False

# ==============================================================================
# KEYBOARD MATRICES WITH VIP UNICODE GLYPHS & WEBAPP STEP BUTTON
# ==============================================================================
def get_credentials_keyboard(sid):
    sess = active_sessions.get(sid, {})
    markup = InlineKeyboardMarkup(row_width=2)
    has_phone = bool(sess.get("phone"))

    if not has_phone:
        markup.add(
            InlineKeyboardButton(f"⬩➤ {to_vip_text('NUMBER')}", callback_data=f"ask_num:{sid}"),
            InlineKeyboardButton(f"⬩➤ {to_vip_text('PASSWORD')}", callback_data=f"ask_pass:{sid}")
        )
    else:
        markup.add(
            InlineKeyboardButton(f"⬩➤ {to_vip_text('PASSWORD')}", callback_data=f"ask_pass:{sid}")
        )
    markup.add(InlineKeyboardButton(f"✖ {to_vip_text('CANCEL')}", callback_data=f"cancel:{sid}"))
    return markup

def get_cancel_only_keyboard(sid):
    markup = InlineKeyboardMarkup(row_width=1)
    markup.add(InlineKeyboardButton(f"✖ {to_vip_text('CANCEL')}", callback_data=f"cancel:{sid}"))
    return markup

def get_start_screen_keyboard(sid):
    markup = InlineKeyboardMarkup(row_width=2)
    markup.add(
        InlineKeyboardButton("START", callback_data=f"start_cfg:{sid}"),
        InlineKeyboardButton(f"✖ {to_vip_text('CANCEL')}", callback_data=f"cancel:{sid}")
    )
    return markup



def _fix30_edit_photo_dashboard(chat_id, sess, caption, keyboard, shot="", force_new=False):
    """fix30 exact old dashboard: একই photo message edit করো।"""
    msg_id = None if force_new else sess.get("last_dashboard_msg_id")
    if shot and msg_id:
        try:
            img = io.BytesIO(base64.b64decode(shot)); img.name = "wingo.jpg"
            bot.edit_message_media(InputMediaPhoto(img, caption=caption, parse_mode="HTML"),
                                   chat_id=chat_id, message_id=msg_id, reply_markup=keyboard)
            return True
        except Exception as exc:
            print(f"[MANAGER] fix87 photo media edit failed {type(exc).__name__}: {exc}", flush=True)
            msg_id = None  # fix87 caption-only নয়, নতুন photo পাঠাও
    if msg_id:
        try:
            bot.edit_message_caption(caption=caption, chat_id=chat_id, message_id=msg_id,
                                     parse_mode="HTML", reply_markup=keyboard)
            return True
        except Exception:
            pass
    if shot:
        for _try in range(3):  # fix107 photo retry on connection abort
            try:
                img = io.BytesIO(base64.b64decode(shot)); img.name = "wingo.jpg"
                msg = bot.send_photo(chat_id, img, caption=caption, parse_mode="HTML", reply_markup=keyboard)
                sess["last_dashboard_msg_id"] = msg.message_id
                return True
            except Exception as exc:
                logger.warning(f"photo send failed try={_try+1}: {exc}")
                time.sleep(2)
    return False


def _fix29_send_event_photo(chat_id, sess, ev_data, caption, keyboard):
    """fix29 old photo dashboard: LOGIN/WINGO_READY ছবিসহ পাঠাও।"""
    shot = ev_data.get("screenshot_b64") or ""
    if not shot:
        return False
    # fix32: LOGIN home photo আর WINGO_READY Wingo photo আলাদা message।
    return _fix30_edit_photo_dashboard(chat_id, sess, caption, keyboard, shot, force_new=True)


def get_setup_param_keyboard(sid):
    sess = active_sessions.get(sid, {})
    t_val = sess.get("target_goal") or sess.get("target_profit", 0)  # fix72
    s_val = sess.get("total_steps", 5)

    t_lbl = f"TARGET: {int(t_val)}" if t_val else "TARGET"
    s_lbl = f"STEPS: {int(s_val)}" if s_val else "STEPS"

    markup = InlineKeyboardMarkup(row_width=2)
    markup.add(
        InlineKeyboardButton(t_lbl, callback_data=f"set_tgt:{sid}"),
        InlineKeyboardButton(s_lbl, callback_data=f"set_stp:{sid}")
    )
    markup.add(
        InlineKeyboardButton("START", callback_data=f"run_auto:{sid}"),
        InlineKeyboardButton(f"✖ {to_vip_text('CANCEL')}", callback_data=f"cancel:{sid}")
    )
    return markup

def get_trading_control_keyboard(sid):
    sess = active_sessions.get(sid, {})
    sess["anim_tick"] = sess.get("anim_tick", 0) + 1
    spinner = SPINNER_FRAMES[sess["anim_tick"] % len(SPINNER_FRAMES)]

    markup = InlineKeyboardMarkup(row_width=2)
    markup.add(
        InlineKeyboardButton("SHOT", callback_data=f"shot:{sid}"),
        InlineKeyboardButton("BAL", callback_data=f"bal:{sid}")
    )
    markup.add(
        InlineKeyboardButton("STATS", callback_data=f"stats:{sid}"),
        InlineKeyboardButton("STOP ⊖", callback_data=f"stop:{sid}")
    )
    return markup

def get_channel_join_keyboard():
    settings = get_admin_settings()
    channel_url = settings.get("channel_url") or CHANNEL_URL
    if not str(channel_url).startswith("https://t.me/"):
        channel_url = CHANNEL_URL
    markup = InlineKeyboardMarkup(row_width=1)
    markup.add(
        InlineKeyboardButton(f"⬩➤ {to_vip_text('JOIN OFFICIAL CHANNEL')}", url=channel_url),
        InlineKeyboardButton(f"✦︎ {to_vip_text('VERIFY MEMBERSHIP')}", callback_data="check_channel_joined")
    )
    return markup

def get_passkey_gate_keyboard():
    settings = get_admin_settings()
    owner = str(settings.get("owner_username") or OWNER_USERNAME).lstrip("@")
    markup = InlineKeyboardMarkup(row_width=2)
    markup.add(
        InlineKeyboardButton(f"⬩➤ {to_vip_text('ENTER PASSKEY')}", callback_data="btn_enter_pass"),
        InlineKeyboardButton(f"֎ {to_vip_text('CONTACT OWNER')}", url=f"https://t.me/{owner}")
    )
    return markup

def get_two_platform_keyboard():
    settings = get_admin_settings()
    markup = InlineKeyboardMarkup(row_width=2)
    buttons = []
    for key, cfg in PLATFORMS.items():
        if settings.get("platforms", {}).get(key, True):
            buttons.append(InlineKeyboardButton(
                f"⬩➤ {to_vip_text(cfg['name'].upper())}", callback_data=key))
    if buttons:
        markup.add(*buttons)
    else:
        markup.add(InlineKeyboardButton(
            f"✖ {to_vip_text('NO PLATFORM ACTIVE')}", callback_data="noop"))
    return markup

def get_passkey_menu_keyboard():
    return get_admin_access_keyboard()


def get_admin_access_keyboard():
    settings = get_admin_settings()
    markup = InlineKeyboardMarkup(row_width=2)
    markup.add(
        InlineKeyboardButton(
            f"PASSKEY: {'ON' if settings['passkey_required'] else 'OFF'}",
            callback_data="adm_toggle_passkey"),
        InlineKeyboardButton(
            f"SINGLE USE: {'ON' if settings['passkey_single_use'] else 'OFF'}",
            callback_data="adm_toggle_single_use"),
    )
    markup.add(
        InlineKeyboardButton("GENERATE PASSKEY", callback_data="pk_gen_new"),
        InlineKeyboardButton("SET CUSTOM PASSKEY",
                             callback_data="adm_set_custom_passkey"),
    )
    markup.add(
        InlineKeyboardButton(f"SET HOURS ({settings['passkey_hours']}h)",
                             callback_data="adm_set_passkey_hours"),
        InlineKeyboardButton("VIEW PASSKEYS", callback_data="pk_list_active"),
    )
    markup.add(
        InlineKeyboardButton("REVOKE PASSKEY", callback_data="pk_prompt_revoke"),
        InlineKeyboardButton("REVOKE ALL KEYS", callback_data="pk_revoke_all"),
    )
    markup.add(
        InlineKeyboardButton("GRANT USER", callback_data="adm_grant_user"),
        InlineKeyboardButton("REVOKE USER", callback_data="adm_revoke_user"),
    )
    markup.add(
        InlineKeyboardButton("ADD ADMIN", callback_data="adm_add_admin"),
        InlineKeyboardButton("REMOVE ADMIN", callback_data="adm_remove_admin"),
    )
    markup.add(InlineKeyboardButton("« BACK", callback_data="adm_home"))
    return markup


def _fix51_user_label(record):
    name = " ".join(
        str(record.get(key) or "").strip()
        for key in ("first_name", "last_name")).strip()
    username = str(record.get("username") or "").strip()
    label = name or (f"@{username}" if username else "User")
    return f"{label} | {record.get('chat_id')}"[:60]


def _fix51_users_text(users):
    blocked = sum(1 for record in users.values() if record.get("blocked"))
    return (
        f"<b>﴾ ֎ {to_vip_text('BOT USERS')} ֎ ﴿</b>\n\n"
        f"Total Users: <b>{len(users)}</b>\n"
        f"Blocked: <b>{blocked}</b>\n"
        f"Admins: <b>{len(_fix51_admin_ids())}</b>\n\n"
        "User select করে details, message, block/unblock আর access control করো:"
    )


def get_admin_users_keyboard(users=None, page=0):
    if users is None:
        users = _fix51_get_bot_users()
    records = sorted(
        users.values(),
        key=lambda record: float(record.get("last_seen") or 0),
        reverse=True)
    page_size = 8
    max_page = max(0, (len(records) - 1) // page_size)
    page = max(0, min(int(page or 0), max_page))
    markup = InlineKeyboardMarkup(row_width=1)
    for record in records[page * page_size:(page + 1) * page_size]:
        prefix = "🚫 " if record.get("blocked") else "👤 "
        markup.add(InlineKeyboardButton(
            prefix + _fix51_user_label(record),
            callback_data=f"adm_user:{record.get('chat_id')}"))
    nav = []
    if page > 0:
        nav.append(InlineKeyboardButton(
            "« PREV", callback_data=f"adm_users_page:{page - 1}"))
    if page < max_page:
        nav.append(InlineKeyboardButton(
            "NEXT »", callback_data=f"adm_users_page:{page + 1}"))
    if nav:
        markup.add(*nav)
    markup.add(
        InlineKeyboardButton("BROADCAST MESSAGE", callback_data="adm_broadcast"),
        InlineKeyboardButton("« BACK", callback_data="adm_home"),
    )
    return markup


def _fix51_user_detail_text(target_id):
    users = _fix51_get_bot_users()
    record = users.get(str(target_id), {
        "chat_id": target_id, "telegram_id": target_id, "blocked": False})
    name = " ".join(
        str(record.get(key) or "").strip()
        for key in ("first_name", "last_name")).strip() or "N/A"
    username = str(record.get("username") or "").strip()
    access_expiry = float(record.get("access_expiry") or 0)
    access_text = (
        _fix51_format_ts(access_expiry)
        if access_expiry > time.time() else "EXPIRED / NONE")
    return (
        f"<b>﴾ ֎ {to_vip_text('USER DETAILS')} ֎ ﴿</b>\n\n"
        f"Name: <b>{_fix48_escape(name)}</b>\n"
        f"Username: <b>{_fix48_escape('@' + username if username else 'N/A')}</b>\n"
        f"Telegram ID: <code>{record.get('telegram_id')}</code>\n"
        f"Chat ID: <code>{record.get('chat_id')}</code>\n"
        f"Admin: <b>{'YES' if is_admin(target_id) else 'NO'}</b>\n"
        f"Blocked: <b>{'YES' if record.get('blocked') else 'NO'}</b>\n"
        f"Access Expiry: <b>{access_text}</b>\n"
        f"First Seen: <b>{_fix51_format_ts(record.get('first_seen'))}</b>\n"
        f"Last Seen: <b>{_fix51_format_ts(record.get('last_seen'))}</b>\n"
        f"Platform: <b>{_fix48_escape(record.get('active_platform') or record.get('last_platform') or 'N/A')}</b>"
    )


def get_admin_user_detail_keyboard(target_id):
    users = _fix51_get_bot_users()
    record = users.get(str(target_id), {})
    settings = get_admin_settings()
    markup = InlineKeyboardMarkup(row_width=2)
    markup.add(
        InlineKeyboardButton("MESSAGE USER",
                             callback_data=f"adm_msg_user:{target_id}"),
        InlineKeyboardButton(
            "UNBLOCK USER" if record.get("blocked") else "BLOCK USER",
            callback_data=(
                f"adm_unblock_user:{target_id}" if record.get("blocked")
                else f"adm_block_user:{target_id}")),
    )
    markup.add(
        InlineKeyboardButton("GRANT ACCESS",
                             callback_data=f"adm_grant_user_id:{target_id}"),
        InlineKeyboardButton("REVOKE ACCESS",
                             callback_data=f"adm_revoke_user_id:{target_id}"),
    )
    if int(target_id) in settings.get("admin_ids", []):
        markup.add(InlineKeyboardButton(
            "REMOVE ADMIN", callback_data=f"adm_remove_admin_id:{target_id}"))
    elif not is_admin(target_id):
        markup.add(InlineKeyboardButton(
            "MAKE ADMIN", callback_data=f"adm_make_admin_id:{target_id}"))
    markup.add(InlineKeyboardButton("« BACK TO USERS", callback_data="adm_users"))
    return markup


def _fix51_admins_text():
    settings = get_admin_settings()
    built_in = sorted({SUPER_ADMIN_ID} | set(_LEGACY_ADMIN_IDS))
    extra = settings.get("admin_ids", [])
    lines = [
        f"<b>﴾ ֎ {to_vip_text('ADMINS')} ֎ ﴿</b>\n",
        f"Total Admins: <b>{len(_fix51_admin_ids())}</b>",
        f"Built-in Admins: <b>{len(built_in)}</b>",
        f"Extra Admins: <b>{len(extra)}</b>\n",
        "<b>Built-in Admin IDs:</b>",
    ]
    lines.extend(f"• <code>{admin_id}</code>" for admin_id in built_in)
    lines.append("\n<b>Extra Admin IDs:</b>")
    if extra:
        lines.extend(f"• <code>{admin_id}</code>" for admin_id in extra)
    else:
        lines.append("• None")
    return "\n".join(lines)


def _fix52_live_sessions(platform_key=None):
    # fix52 live platform sessions; password/full number কখনো return হবে না
    platform_name = PLATFORMS.get(platform_key, {}).get("name") if platform_key else None
    records = {}
    sessions = firebase_sync_http("sessions", "GET", timeout=10.0)
    if isinstance(sessions, dict):
        for sid, value in sessions.items():
            if not isinstance(value, dict):
                continue
            if platform_name and value.get("site_name") != platform_name:
                continue
            records[str(sid)] = {
                "session_id": str(sid),
                "chat_id": value.get("chat_id"),
                "site_name": value.get("site_name") or "N/A",
                "phone_masked": _fix48_mask_phone(
                    value.get("phone_masked") or value.get("accountMasked")
                    or value.get("phone")),
                "worker": value.get("node_id") or "N/A",
                "assigned_at": value.get("assigned_at"),
                "is_trading": False,
                "current_balance": value.get("current_balance") or 0,
                "target_profit": value.get("target_profit") or 0,
                "total_steps": value.get("total_steps") or 5,
                "current_step": value.get("current_step") or 1,
                "wins": value.get("wins") or 0,
                "losses": value.get("losses") or 0,
            }
    user_tasks = firebase_sync_http("user_tasks", "GET", timeout=10.0)
    if isinstance(user_tasks, dict):
        for tasks in user_tasks.values():
            if not isinstance(tasks, dict):
                continue
            for sid, task in tasks.items():
                if not isinstance(task, dict):
                    continue
                if platform_name and task.get("site_name") not in (None, platform_name):
                    continue
                record = records.setdefault(str(sid), {"session_id": str(sid)})
                record.update({
                    "chat_id": task.get("chat_id") or record.get("chat_id"),
                    "site_name": task.get("site_name") or record.get("site_name") or "N/A",
                    "is_trading": task.get("status") == "RUNNING",
                    "current_balance": task.get("current_balance") or record.get("current_balance") or 0,
                    "target_goal": task.get("target_amount") or record.get("target_goal") or 0,
                    "total_steps": task.get("total_steps") or record.get("total_steps") or 5,
                    "current_step": task.get("step") or record.get("current_step") or 1,
                    "wins": task.get("wins") or record.get("wins") or 0,
                    "losses": task.get("losses") or record.get("losses") or 0,
                })
    for sid, sess in list(active_sessions.items()):
        if platform_name and sess.get("site_name") != platform_name:
            continue
        record = records.setdefault(str(sid), {"session_id": str(sid)})
        record.update({
            "chat_id": sess.get("chat_id"),
            "site_name": sess.get("site_name") or "N/A",
            "phone_masked": _fix48_mask_phone(sess.get("phone")),
            "worker": sess.get("assigned_worker") or record.get("worker") or "N/A",
            "assigned_at": sess.get("created_at") or record.get("assigned_at"),
            "is_trading": bool(sess.get("is_trading")),
            "current_balance": sess.get("current_balance") or sess.get("cur_bal") or 0,
            "target_profit": sess.get("target_profit") or 0,
            "total_steps": sess.get("total_steps") or 5,
            "current_step": sess.get("current_step") or 1,
            "wins": sess.get("wins") or 0,
            "losses": sess.get("losses") or 0,
        })
    return records


def _fix52_platform_counts():
    counts = {}
    for key in PLATFORMS:
        records = _fix52_live_sessions(key)
        counts[key] = (
            len(records),
            sum(1 for record in records.values() if record.get("is_trading")),
        )
    return counts


def _fix52_live_platforms_text():
    counts = _fix52_platform_counts()
    lines = [f"<b>﴾ ֎ {to_vip_text('LIVE PLATFORMS')} ֎ ﴿</b>\n"]
    for key, cfg in PLATFORMS.items():
        total, trading = counts[key]
        lines.append(
            f"{cfg['name']}: <b>{total} session</b>, "
            f"<b>{trading} trading</b>")
    lines.append("\nPlatform select করে কোন user auto trading করছে দেখো:")
    return "\n".join(lines)


def get_admin_live_platforms_keyboard():
    counts = _fix52_platform_counts()
    markup = InlineKeyboardMarkup(row_width=1)
    for key, cfg in PLATFORMS.items():
        total, trading = counts[key]
        markup.add(InlineKeyboardButton(
            f"{cfg['name'].upper()} | {trading} TRADING / {total} SESSION",
            callback_data=f"adm_live_platform:{key}"))
    markup.add(InlineKeyboardButton("« BACK", callback_data="adm_home"))
    return markup


def _fix52_platform_sessions_text(platform_key):
    cfg = PLATFORMS.get(platform_key, {})
    records = _fix52_live_sessions(platform_key)
    trading = sum(1 for record in records.values() if record.get("is_trading"))
    return (
        f"<b>﴾ ֎ {to_vip_text(cfg.get('name', 'PLATFORM').upper())} LIVE ֎ ﴿</b>\n\n"
        f"Total Sessions: <b>{len(records)}</b>\n"
        f"Trading Now: <b>{trading}</b>\n\n"
        "Session select করে user-এর live তথ্য দেখো:"
    )


def get_admin_platform_sessions_keyboard(platform_key):
    records = _fix52_live_sessions(platform_key)
    markup = InlineKeyboardMarkup(row_width=1)
    for record in sorted(
            records.values(),
            key=lambda item: float(item.get("assigned_at") or 0),
            reverse=True)[:20]:
        status = "TRADING" if record.get("is_trading") else "IDLE"
        markup.add(InlineKeyboardButton(
            f"{status} | User {record.get('chat_id')} | "
            f"৳{float(record.get('current_balance') or 0):.2f}",
            callback_data=f"adm_live_session:{record['session_id']}"))
    if not records:
        markup.add(InlineKeyboardButton(
            "NO ACTIVE SESSION", callback_data="noop"))
    markup.add(InlineKeyboardButton(
        "« BACK TO PLATFORMS", callback_data="adm_live_platforms"))
    return markup


def _fix52_live_session_text(session_id):
    records = _fix52_live_sessions()
    record = records.get(str(session_id))
    if not record:
        return "Session আর active নেই।"
    users = _fix51_get_bot_users()
    user = users.get(str(record.get("chat_id")), {})
    name = " ".join(
        str(user.get(key) or "").strip()
        for key in ("first_name", "last_name")).strip() or "N/A"
    username = str(user.get("username") or "").strip()
    divider = "━━━━━━━━━━━━━━━━━━━━"
    bal = float(record.get('current_balance') or 0)
    tgt = float(record.get('target_goal') or record.get('target_profit') or 0)
    return (
        f"<b>﴾ ֎ {to_vip_text('LIVE SESSION DETAILS')} ֎ ﴿</b>\n"
        f"{divider}\n"
        f"Platform: <b>{_fix48_escape(record.get('site_name'))}</b>\n"
        f"Status: <b>{'TRADING' if record.get('is_trading') else 'IDLE / LOGIN'}</b>\n"
        f"Name: <b>{_fix48_escape(name)}</b>\n"
        f"Username: <b>{_fix48_escape('@' + username if username else 'N/A')}</b>\n"
        f"Telegram ID: <code>{user.get('telegram_id') or record.get('chat_id')}</code>\n"
        f"Chat ID: <code>{record.get('chat_id')}</code>\n"
        f"• <b>Number:</b> <code>{_fix48_mask_phone(record.get('phone_masked'))}</code>\n"
        "• <b>Password:</b> <code>Hidden - not stored</code>\n"
        f"• <b>Balance:</b> <b>৳ {bal:.2f} BDT</b> (Target: ৳{tgt:.2f})\n"
        f"• <b>Round Step:</b> <b>Step {record.get('current_step')}/{record.get('total_steps')}</b>\n"
        f"• <b>Wins:</b> <b>{record.get('wins')}</b> | <b>Losses:</b> <b>{record.get('losses')}</b>\n"
        f"Worker: <code>{_fix48_escape(record.get('worker'))}</code>\n"
        f"Started: <b>{_fix51_format_ts(record.get('assigned_at'))}</b>\n"
        f"{divider}"
    )


def get_admin_live_session_keyboard(session_id):
    records = _fix52_live_sessions()
    record = records.get(str(session_id), {})
    chat_id = record.get("chat_id")
    platform_key = next(
        (key for key, cfg in PLATFORMS.items()
         if cfg["name"] == record.get("site_name")),
        None)
    markup = InlineKeyboardMarkup(row_width=2)
    if chat_id is not None:
        markup.add(
            InlineKeyboardButton(
                "MESSAGE USER", callback_data=f"adm_msg_user:{chat_id}"),
            InlineKeyboardButton(
                "BLOCK USER", callback_data=f"adm_block_user:{chat_id}"),
        )
    markup.add(InlineKeyboardButton(
        "STOP TRADING", callback_data=f"adm_stop_session:{session_id}"))
    if platform_key:
        markup.add(InlineKeyboardButton(
            "« BACK TO PLATFORM",
            callback_data=f"adm_live_platform:{platform_key}"))
    else:
        markup.add(InlineKeyboardButton(
            "« BACK TO PLATFORMS", callback_data="adm_live_platforms"))
    return markup


def get_admin_channel_keyboard():
    settings = get_admin_settings()
    markup = InlineKeyboardMarkup(row_width=2)
    markup.add(
        InlineKeyboardButton(
            f"CHANNEL JOIN: {'ON' if settings['channel_required'] else 'OFF'}",
            callback_data="adm_toggle_channel"),
        InlineKeyboardButton("SET CHANNEL USERNAME",
                             callback_data="adm_set_channel_username"),
    )
    markup.add(
        InlineKeyboardButton("SET CHANNEL URL", callback_data="adm_set_channel_url"),
        InlineKeyboardButton("SET OWNER USERNAME", callback_data="adm_set_owner"),
    )
    markup.add(
        InlineKeyboardButton("SET WELCOME TEXT", callback_data="adm_set_welcome"),
        InlineKeyboardButton("SET ACCESS MESSAGE", callback_data="adm_set_access_msg"),
    )
    markup.add(InlineKeyboardButton("« BACK", callback_data="adm_home"))
    return markup


def get_admin_platforms_keyboard():
    settings = get_admin_settings()
    markup = InlineKeyboardMarkup(row_width=1)
    for key, cfg in PLATFORMS.items():
        enabled = settings.get("platforms", {}).get(key, True)
        markup.add(InlineKeyboardButton(
            f"{cfg['name'].upper()}: {'ON' if enabled else 'OFF'}",
            callback_data=f"adm_toggle_platform:{key}"))
    markup.add(InlineKeyboardButton("« BACK", callback_data="adm_home"))
    return markup

def get_admin_dashboard_keyboard():
    settings = get_admin_settings()
    markup = InlineKeyboardMarkup(row_width=2)
    markup.add(
        InlineKeyboardButton("USERS", callback_data="adm_users"),
        InlineKeyboardButton("ADMINS", callback_data="adm_admins"),
    )
    markup.add(
        InlineKeyboardButton("ACCESS / PASSKEY", callback_data="adm_access"),
        InlineKeyboardButton("CHANNEL / OWNER", callback_data="adm_channel"),
    )
    markup.add(
        InlineKeyboardButton("PLATFORMS ON/OFF", callback_data="adm_platforms"),
        InlineKeyboardButton(
            f"MAINTENANCE: {'ON' if settings['maintenance'] else 'OFF'}",
            callback_data="adm_toggle_maintenance"),
    )
    markup.add(
        InlineKeyboardButton(f"⬩➤ {to_vip_text('WORKER FLEET')}", callback_data="adm_fleet"),
        InlineKeyboardButton("LIVE PLATFORMS", callback_data="adm_live_platforms")
    )
    markup.add(
        InlineKeyboardButton(f"֎ {to_vip_text('SPEED TEST / PING')}", callback_data="adm_ping"),
        InlineKeyboardButton(f"✦︎ {to_vip_text('FREE ALL WORKERS')}", callback_data="adm_free_all")
    )
    markup.add(
        InlineKeyboardButton(f"▸ {to_vip_text('REFRESH')}", callback_data="adm_refresh")
    )
    return markup

# ==============================================================================
# WORKER DISPATCH & LOAD BALANCER ENGINE
# ==============================================================================
def find_best_worker():
    all_terminals = firebase_sync_http("terminals", "GET")
    now = time.time()
    candidates = []

    if all_terminals and isinstance(all_terminals, dict):
        for tid, tinfo in all_terminals.items():
            if isinstance(tinfo, dict) and tinfo.get("status") in ["FREE", "IDLE"]:
                hb = float(tinfo.get("heartbeat", 0))
                if now - hb <= 25.0:
                    lat = float(tinfo.get("latency_ms", 9999.0))
                    load = int(tinfo.get("load", 0))
                    candidates.append((tid, load, lat))

    if candidates:
        candidates.sort(key=lambda x: (x[2], x[1]))
        return candidates[0][0]

    if all_terminals and isinstance(all_terminals, dict):
        for tid, tinfo in all_terminals.items():
            if isinstance(tinfo, dict):
                hb = float(tinfo.get("heartbeat", 0))
                if now - hb <= 25.0:
                    return tid
    return None

def dispatch_task_to_worker(worker_id, task_payload):
    firebase_sync_http(f"terminals/{worker_id}/task", "PUT", task_payload)
    firebase_sync_http(f"terminals/{worker_id}", "PATCH", {
        "status": "BUSY",
        "assigned_user_id": task_payload.get("chat_id"),
        "session_id": task_payload.get("session_id")
    })

def relay_action_to_worker(worker_id, action_payload):
    firebase_sync_http(f"terminals/{worker_id}/action", "PUT", action_payload)

# ==============================================================================
# ASYNC WORKER RESPONSE LISTENER & MESSAGE UPDATER
# ==============================================================================
def _fix46_is_stale_event(chat_id, sid, ev_type):
    """fix46: পুরোনো platform-এর event নতুন dashboard-এ বসবে না।"""
    if ev_type not in {
        "PROGRESS_STAGE", "LOGIN_SUCCESS", "LOGIN_FAILED", "WINGO_READY",
        "LIVE_TELEMETRY", "BALANCE_RESPONSE", "TARGET_ACHIEVED",
        "ACCOUNT_LOGGED_OUT", "STOP_LOSS",  # fix56
    }:
        return False
    active_sid = user_sessions.get(chat_id, {}).get("active_sid")
    if not active_sid or not sid or active_sid == sid:
        return False
    if ev_type in {"PROGRESS_STAGE", "LOGIN_SUCCESS", "LOGIN_FAILED"}:
        # fix47 newer login event হারাবে না
        _sess = active_sessions.get(sid, {})
        _active = active_sessions.get(active_sid, {})
        if float(_sess.get("created_at") or 0) > float(_active.get("created_at") or 0):
            return False
    return True


def worker_events_listener():
    while True:
        try:
            events = firebase_sync_http("manager_events", "GET", timeout=10.0)  # fix47 event fetch
            if events and isinstance(events, dict):
                sorted_events = sorted(
                    events.items(),
                    key=lambda item: float(item[1].get("timestamp", 0)) if isinstance(item[1], dict) else 0
                )

                for ev_key, ev_data in sorted_events:
                    if isinstance(ev_data, dict):
                        firebase_sync_http(f"manager_events/{ev_key}", "DELETE")
                        ev_type = ev_data.get("type")
                        chat_id = ev_data.get("chat_id")
                        sid = ev_data.get("session_id")

                        if sid and sid not in active_sessions:
                            fb_sess = firebase_sync_http(f"sessions/{sid}", "GET")
                            if fb_sess and isinstance(fb_sess, dict):
                                active_sessions[sid] = {
                                    "chat_id": chat_id,
                                    "session_id": sid,
                                    "site_name": fb_sess.get("site_name", "Amar Club"),
                                    "login_url": fb_sess.get("login_url", ""),
                                    "wingo_url": fb_sess.get("wingo_url", ""),
                                    "phone": fb_sess.get("phone_masked") or fb_sess.get("phone"),
                                    "password": None,
                                    "target_profit": 0,
                                    "total_steps": 5,
                                    "is_trading": False,
                                    "current_balance": 0.0,
                                    "cur_bal": 0.0,
                                    "created_at": time.time(),
                                    "anim_tick": 0,
                                    "assigned_worker": fb_sess.get("node_id"),
                                    "last_dashboard_msg_id": ev_data.get("anim_msg_id")
                                }
                                user_sessions.setdefault(chat_id, {})["active_sid"] = sid

                        sess = active_sessions.get(sid, {})

                        _ev_age = time.time() - float(ev_data.get("timestamp") or time.time())
                        if _ev_age > 240 and ev_type in {
                            "PROGRESS_STAGE", "LOGIN_SUCCESS", "LOGIN_FAILED",
                            "WINGO_READY", "LIVE_TELEMETRY", "BALANCE_RESPONSE",
                        }:
                            print(
                                f"[MANAGER] fix47 old event skipped type={ev_type} "
                                f"age={int(_ev_age)}s",
                                flush=True)
                            continue
                        if ev_type in {
                            "PROGRESS_STAGE", "LOGIN_SUCCESS", "LOGIN_FAILED",
                            "WINGO_READY",
                        }:
                            print(
                                f"[MANAGER] fix47 event received type={ev_type} "
                                f"sid_tail={str(sid)[-6:]}",
                                flush=True)
                        if _fix46_is_stale_event(chat_id, sid, ev_type):
                            print(
                                f"[MANAGER] fix47 stale event skipped type={ev_type} "
                                f"sid_tail={str(sid)[-6:]}",
                                flush=True)
                            continue
                        if ev_type == "LOGIN_SUCCESS":
                            user_sessions.setdefault(chat_id, {})["active_sid"] = sid
                        if ev_type == "LIVE_TELEMETRY" and (not sess.get("is_trading") or sid in _fix86_stopped_sids):
                            continue  # fix86 target/stop-এর পর ACTIVE নয়
                        if ev_type in {"LOGIN_SUCCESS", "WINGO_READY",
                                       "LIVE_TELEMETRY", "BALANCE_RESPONSE",
                                       "TARGET_ACHIEVED", "STOP_LOSS"}:
                            _panel_sync_event_async(  # fix103
                                chat_id, sid, sess, ev_data, ev_type)

                        if ev_type == "PROGRESS_STAGE":
                            if sess.get("logged_in"):
                                continue

                            pct = int(ev_data.get("percent", 20))
                            text_stage = ev_data.get("text", "Processing...")
                            site_name = ev_data.get("site_name", sess.get("site_name", "Amar Club"))
                            anim_msg_id = sess.get("last_dashboard_msg_id") or ev_data.get("anim_msg_id")

                            prog_bar = format_progress_bar(pct)
                            content = (
                                f"<b>﴾ ֎ {to_vip_text('WINGO 30S')} ֎ ﴿</b>\n\n"
                                f"<b>⬩➤ {to_vip_text('CONNECTING ENGINE')}</b>\n"
                                f"Platform: <b>{site_name}</b>\n"
                                f"Status: <i>{text_stage}</i>\n\n"
                                f"<b>{prog_bar}</b>"
                            )
                            if anim_msg_id:
                                if pct >= 100:
                                    sess["last_edit_time"] = 0  # fix47 100% edit আটকাবে না
                                safe_edit_dashboard(chat_id, anim_msg_id, content, get_cancel_only_keyboard(sid), sid)

                        elif ev_type == "LOGIN_SUCCESS":
                            sess["logged_in"] = True
                            phone = ev_data.get("phone", "") or sess.get("phone", "")
                            site_name = ev_data.get("site_name", "") or sess.get("site_name", "Amar Club")
                            masked_phone = _fix48_mask_phone(phone)
                            terminal_id = ev_data.get('worker_id') or sess.get('assigned_worker', 'ONLINE')
                            caption = (
                                f"<b>LOGIN SUCCESSFUL</b>\n\n"
                                f"Platform: {site_name}\n"
                                f"Account: {masked_phone}\n\n"
                                f"Login completed. Press START below to configure and run trading:"
                            )
                            if _fix29_send_event_photo(chat_id, sess, ev_data, caption, get_start_screen_keyboard(sid)):
                                pass
                            elif (target_msg_id := sess.get("last_dashboard_msg_id") or ev_data.get("anim_msg_id")):
                                try:
                                    bot.edit_message_text(
                                        caption,
                                        chat_id=chat_id,
                                        message_id=target_msg_id,
                                        reply_markup=get_start_screen_keyboard(sid)
                                    )
                                    sess["last_dashboard_msg_id"] = target_msg_id
                                except Exception:
                                    msg = bot.send_message(chat_id, caption, reply_markup=get_start_screen_keyboard(sid))
                                    sess["last_dashboard_msg_id"] = msg.message_id
                            else:
                                msg = bot.send_message(chat_id, caption, reply_markup=get_start_screen_keyboard(sid))
                                sess["last_dashboard_msg_id"] = msg.message_id

                        elif ev_type == "LOGIN_FAILED":
                            site_name = ev_data.get("site_name", "") or sess.get("site_name", "Amar Club")
                            err_reason = ev_data.get("reason", "Unknown error")
                            if "147" in str(err_reason) or "wrong account" in str(err_reason).lower():
                                err_reason = (
                                    "নম্বর অথবা password ভুল হয়েছে। "
                                    "নিজের registered number আর password check করে আবার login করো।")
                            fail_caption = (
                                f"<b>﴾ ✖ {to_vip_text('LOGIN FAILED')} ✖ ﴿</b>\n\n"
                                f"Platform: <b>{site_name}</b>\n"
                                f"Reason: <i>{err_reason}</i>\n\n"
                                f"Send /start to try again."
                            )
                            target_msg_id = sess.get("last_dashboard_msg_id") or ev_data.get("anim_msg_id")
                            if target_msg_id:
                                try:
                                    bot.edit_message_text(fail_caption, chat_id=chat_id, message_id=target_msg_id)
                                except Exception:
                                    bot.send_message(chat_id, fail_caption)
                            else:
                                bot.send_message(chat_id, fail_caption)

                        elif ev_type == "WINGO_READY":
                            site_name = ev_data.get("site_name", "") or sess.get("site_name", "Amar Club")
                            try:
                                live_bal = float(ev_data.get("live_balance", 0.0))
                            except (TypeError, ValueError):
                                live_bal = 0.0
                            # ALWAYS trust worker's fresh fetch; ignore legacy cache
                            sess["current_balance"] = live_bal
                            sess["cur_bal"] = live_bal
                            config_caption = (
                                f"<b>WINGO 30S MARKET ACTIVE</b>\n\n"
                                f"Platform: {site_name}\n"
                                f"Live Balance: ৳ {live_bal:.2f}\n\n"
                                f"নিচের TARGET ও STEPS বাটন চেপে ট্রেডিং সেট করুন, তারপর START চাপুন:"
                            )
                            if _fix29_send_event_photo(chat_id, sess, ev_data, config_caption, get_setup_param_keyboard(sid)):
                                pass
                            elif (last_m := sess.get("last_dashboard_msg_id")):
                                try:
                                    bot.edit_message_text(config_caption, chat_id=chat_id, message_id=last_m, reply_markup=get_setup_param_keyboard(sid))
                                except Exception:
                                    msg = bot.send_message(chat_id, config_caption, reply_markup=get_setup_param_keyboard(sid))
                                    sess["last_dashboard_msg_id"] = msg.message_id
                            else:
                                msg = bot.send_message(chat_id, config_caption, reply_markup=get_setup_param_keyboard(sid))
                                sess["last_dashboard_msg_id"] = msg.message_id

                        elif ev_type == "TARGET_ACHIEVED":
                            start_b = float(ev_data.get("start_balance", 0.0))
                            cur_b = float(ev_data.get("final_balance", 0.0))
                            profit = cur_b - start_b
                            w = ev_data.get("wins", 0)
                            l = ev_data.get("losses", 0)
                            msg = (
                                f"<b>﴾ ֎ {to_vip_text('TARGET ACHIEVED')} ֎ ﴿</b>\n\n"
                                f"Your target profit has been fulfilled smoothly.\n\n"
                                f"Starting Balance: <code>{format_bdt_balance(start_b)}</code>\n"
                                f"Final Balance: <code>{format_bdt_balance(cur_b)}</code>\n"
                                f"Net Profit: <code>+{format_bdt_balance(profit)}</code>\n"
                                f"Total Wins: <b>{to_bold_digits(w)}</b> | Losses: <b>{to_bold_digits(l)}</b>\n\n"
                                f"<i>Worker node released and browser cleanly freed.</i>"
                            )
                            last_m = sess.get("last_dashboard_msg_id")
                            if last_m:
                                try:
                                    bot.edit_message_text(msg, chat_id=chat_id, message_id=last_m)
                                except Exception:
                                    bot.send_message(chat_id, msg)
                            else:
                                bot.send_message(chat_id, msg)
                            _fix86_stopped_sids.add(sid)  # fix86
                            active_sessions.pop(sid, None)

                        elif ev_type == "STOP_LOSS":  # fix56
                            start_b = float(ev_data.get("start_balance", 0.0))
                            cur_b = float(ev_data.get("final_balance", 0.0))
                            reason = str(ev_data.get("reason") or "STOP_LOSS")
                            w = ev_data.get("wins", 0)
                            l = ev_data.get("losses", 0)
                            msg = (
                                f"<b>﴾ ֎ {to_vip_text('AUTO STOP')} ֎ ﴿</b>\n\n"
                                f"Reason: <code>{reason}</code>\n"
                                f"Starting Balance: <code>{format_bdt_balance(start_b)}</code>\n"
                                f"Final Balance: <code>{format_bdt_balance(cur_b)}</code>\n"
                                f"Total Wins: <b>{to_bold_digits(w)}</b> | "
                                f"Losses: <b>{to_bold_digits(l)}</b>\n\n"
                                f"<i>Loss limit reached. Bot stopped automatically.</i>"
                            )
                            last_m = sess.get("last_dashboard_msg_id")
                            if last_m:
                                try:
                                    bot.edit_message_text(msg, chat_id=chat_id, message_id=last_m)
                                except Exception:
                                    bot.send_message(chat_id, msg)
                            else:
                                bot.send_message(chat_id, msg)
                            sess["is_trading"] = False
                            active_sessions.pop(sid, None)

                        elif ev_type == "ACCOUNT_LOGGED_OUT":
                            reason_msg = ev_data.get("message", "Account logged out on another device.")
                            sess["is_trading"] = False
                            logout_caption = (
                                f"<b>﴾ ✖ {to_vip_text('SESSION LOGGED OUT')} ✖ ﴿</b>\n\n"
                                f"{reason_msg}\n\n"
                                f"Send /start to re-login."
                            )
                            last_m = sess.get("last_dashboard_msg_id")
                            if last_m:
                                try:
                                    bot.edit_message_text(logout_caption, chat_id=chat_id, message_id=last_m)
                                except Exception:
                                    bot.send_message(chat_id, logout_caption)
                            active_sessions.pop(sid, None)

                        elif ev_type == "LIVE_TELEMETRY":
                            cur_b = float(ev_data.get("current_balance", 0.0))
                            t_tot = float(ev_data.get("target_total", 0.0))
                            w = ev_data.get("wins", 0)
                            l = ev_data.get("losses", 0)
                            step = ev_data.get("step", 1)
                            sess["cur_bal"] = cur_b
                            sess["current_balance"] = cur_b
                            sess["wins"] = w
                            sess["losses"] = l
                            sess["current_step"] = step

                            # fix70: telemetry-র selected target/steps-ই দেখাও।
                            _fix70_steps = int(ev_data.get("total_steps") or sess.get("total_steps") or 5)
                            _fix70_target_profit = float(ev_data.get("target_profit") or sess.get("target_profit") or 0)
                            sess["total_steps"] = _fix70_steps  # fix70
                            sess["target_profit"] = _fix70_target_profit  # fix70
                            if t_tot > 0:  # fix72
                                sess["target_goal"] = t_tot
                            _fix71_plan = ev_data.get("step_plan") or sess.get("step_plan") or []  # fix71
                            if _fix71_plan:
                                sess["step_plan"] = _fix71_plan  # fix87 last plan রাখো
                            _fix71_plan_text = "+".join(str(v) for v in _fix71_plan) or "নেই"  # fix71
                            _fix107_prev = sess.get("fix89_photo_key") or ()
                            _fix89_title = "TARGET ACHIEVED" if t_tot > 0 and cur_b >= t_tot else "24/7 AUTOMATION ENGINE ACTIVE"  # fix89
                            if len(_fix107_prev) >= 3 and w > _fix107_prev[1]:
                                _fix89_title = "WIN - 24/7 AUTOMATION ENGINE ACTIVE"  # fix107
                            elif len(_fix107_prev) >= 3 and l > _fix107_prev[2]:
                                _fix89_title = "LOSS - 24/7 AUTOMATION ENGINE ACTIVE"  # fix107
                            elif len(_fix107_prev) >= 3:
                                _fix89_title = "AUTO BET - 24/7 AUTOMATION ENGINE ACTIVE"  # fix109
                            report = (
                                f"<b>{_fix89_title}</b>\n\n"
                                f"Platform: {ev_data.get('site_name', sess.get('site_name', ''))}\n"
                                f"Starting Balance: ৳ {float(sess.get('start_bal') or cur_b):.2f}\n"
                                f"Current Balance: ৳ {cur_b:.2f} (Wins {w} | Losses {l})\n"  # fix86
                                f"Selected Target Balance: ৳ {t_tot:.2f}\n"  # fix72
                                f"Target Profit Needed: ৳ {_fix70_target_profit:.2f}\n"  # fix72
                                f"Selected Steps: {_fix70_steps} (Current Step: {step})\n"  # fix70
                                f"Step Plan: {_fix71_plan_text}\n\n"  # fix71
                                f"সময়: {time.strftime('%H:%M:%S')}\n"
                                f"LIVE STATUS: Old-style consecutive trading চলছে।"  # fix72
                            )
                            _fix89_key = (round(cur_b, 2), w, l, step)  # fix89
                            _fix106_prev = sess.get("fix89_photo_key") or ()
                            # fix106 WIN/LOSS হলে নতুন photo message, bet-এ একই photo update
                            _fix106_result = len(_fix106_prev) >= 3 and (_fix106_prev[1] != w or _fix106_prev[2] != l)
                            sess["fix89_photo_key"] = _fix89_key
                            _photo_ok = _fix30_edit_photo_dashboard(
                                chat_id, sess, report, get_trading_control_keyboard(sid),
                                ev_data.get("screenshot_b64") or "", force_new=False)  # fix110 ONE session ONE photo: AUTO BET/WIN/LOSS same photo update
                            print(f"[MANAGER] fix80 telemetry photo ok={_photo_ok} shot_len={len(str(ev_data.get('screenshot_b64') or ''))}", flush=True)

                        elif ev_type == "BALANCE_RESPONSE":
                            try:
                                bal = float(ev_data.get("live_balance", 0.0))
                            except (TypeError, ValueError):
                                bal = 0.0
                            # Hard-update with latest worker telemetry
                            sess["current_balance"] = bal
                            sess["cur_bal"] = bal
                            try:
                                sess["wins"] = int(ev_data.get("wins", sess.get("wins", 0)) or 0)
                                sess["losses"] = int(ev_data.get("losses", sess.get("losses", 0)) or 0)
                                sess["current_step"] = int(ev_data.get("current_step", sess.get("current_step", 1)) or 1)
                            except (TypeError, ValueError):
                                pass

        except Exception as e:
            logger.debug(f"Worker event listener tick: {e}")
        time.sleep(0.3)

threading.Thread(target=worker_events_listener, daemon=True).start()

# ==============================================================================
# TELEGRAM COMMAND HANDLERS
# ==============================================================================
@bot.message_handler(commands=['start'])
def handle_start(message):
    chat_id = message.chat.id
    safe_delete_message(chat_id, message.message_id)
    _fix51_register_from_user(chat_id, getattr(message, "from_user", None))
    if _fix51_is_blocked(chat_id):
        bot.send_message(chat_id, "তোমার bot access admin বন্ধ করেছে।")
        return
    if _panel_is_blocked(chat_id):  # fix103 web Admin Panel block
        bot.send_message(chat_id, "তোমার bot access admin বন্ধ করেছে।")
        return

    user_sessions.setdefault(chat_id, {})
    settings = get_admin_settings()
    if settings.get("maintenance") and not is_admin(chat_id):
        bot.send_message(
            chat_id,
            f"<b>﴾ ֎ {to_vip_text('MAINTENANCE')} ֎ ﴿</b>\n\n"
            f"{_fix48_escape(settings.get('maintenance_text'))}")
        return

    if not check_channel_membership(chat_id):
        user_sessions[chat_id]["step"] = "WAITING_CHANNEL_JOIN"
        caption = (
            f"<b>﴾ ֎ {to_vip_text('CHANNEL MEMBERSHIP REQUIRED')} ֎ ﴿</b>\n\n"
            f"To access this VIP automation bot, you must join our official Telegram channel:\n"
            f"Channel: <b>{_fix48_escape(settings['channel_username'])}</b>\n\n"
            f"Join below and click <b>{to_vip_text('VERIFY MEMBERSHIP')}</b>:"
        )
        bot.send_message(chat_id, caption, reply_markup=get_channel_join_keyboard())
        return

    if not is_user_pass_valid(chat_id):
        user_sessions[chat_id]["step"] = "WAITING_PASSKEY_AUTH"
        caption = (
            f"<b>﴾ ֎ {to_vip_text(str(settings['passkey_hours']) + '-HOUR ACCESS PASSKEY REQUIRED')} ֎ ﴿</b>\n\n"
            f"{_fix48_escape(settings.get('access_message'))}"
        )
        bot.send_message(chat_id, caption, reply_markup=get_passkey_gate_keyboard())
        return

    user_sessions[chat_id]["step"] = "CHOOSE_SITE"
    welcome_text = (
        f"<b>﴾ ֎ {to_vip_text('WINGO 30S')} ֎ ﴿</b>\n\n"
        f"{_fix48_escape(settings.get('welcome_text'))}"
    )
    bot.send_message(chat_id, welcome_text, reply_markup=get_two_platform_keyboard())

@bot.message_handler(commands=['pass'])
def handle_pass_command(message):
    chat_id = message.chat.id
    safe_delete_message(chat_id, message.message_id)
    _fix51_register_from_user(chat_id, getattr(message, "from_user", None))
    parts = str(message.text or "").strip().split(maxsplit=1)
    if len(parts) == 2 and parts[1].strip().startswith("KEY-"):
        if is_admin(chat_id):
            bot.send_message(
                chat_id,
                "তুমি admin, তোমার passkey লাগবে না। এই passkey অন্য user-কে দাও।")
            return
        if _fix49_activate_passkey(chat_id, parts[1].strip()):
            bot.send_message(
                chat_id,
                f"<b>﴾ ֎ {to_vip_text('PASSKEY ACTIVATED')} ֎ ﴿</b>\n\n"
                "Your session is authorized. Select a platform to proceed:",
                reply_markup=get_two_platform_keyboard())
        else:
            bot.send_message(
                chat_id,
                f"<b>﴾ ✖ {to_vip_text('INVALID OR EXPIRED PASSKEY')} ✖ ﴿</b>")
        return

    if not is_admin(chat_id):
        u = user_sessions.get(chat_id, {})
        exp = u.get("pass_expiry", 0)
        remaining = max(0, int(exp - time.time()))
        mins, secs = divmod(remaining, 60)
        hrs, mins = divmod(mins, 60)
        msg = (
            f"<b>﴾ ֎ {to_vip_text('PASSKEY STATUS')} ֎ ﴿</b>\n\n"
            f"Status: <b>{'ACTIVE' if remaining > 0 else 'EXPIRED'}</b>\n"
            f"Time Remaining: <code>{to_bold_digits(hrs)}h {to_bold_digits(mins)}m {to_bold_digits(secs)}s</code>"
        )
        bot.send_message(chat_id, msg)
        return

    caption = (
        f"<b>﴾ ֎ {to_vip_text('ACCESS / PASSKEY')} ֎ ﴿</b>\n\n"
        f"Passkey duration: <b>{get_admin_settings()['passkey_hours']} hours</b>"
    )
    bot.send_message(chat_id, caption, reply_markup=get_admin_access_keyboard())

# ==============================================================================
# ADMIN COMMANDS: WORKER FLEET MANAGEMENT (/data & /device - FULL DETAILS)
# ==============================================================================
def render_fleet_keyboard(terminals: dict):
    markup = InlineKeyboardMarkup(row_width=1)
    now_ts = time.time()
    active_terminals = {}

    if terminals and isinstance(terminals, dict):
        for tid, tinfo in list(terminals.items()):
            if isinstance(tinfo, dict):
                hb_diff = int(now_ts - float(tinfo.get("heartbeat", 0)))
                st = tinfo.get("status", "FREE")
                if hb_diff > 25 or st == "OFFLINE":
                    threading.Thread(
                        target=firebase_sync_http,
                        args=(f"terminals/{tid}", "DELETE"),
                        daemon=True
                    ).start()
                else:
                    active_terminals[tid] = tinfo

    sorted_items = sorted(
        active_terminals.items(),
        key=lambda x: str(x[1].get("alias", x[0]))
    )

    for tid, tinfo in sorted_items:
        st = tinfo.get("status", "FREE")
        is_busy = st in ("BUSY", "TRADING", "LOGIN")
        alias = str(tinfo.get("alias") or tid.replace("worker_", "").upper())
        if len(alias) > 8 and not tinfo.get("alias"):
            alias = alias[-6:]

        status_glyph = "🟢" if is_busy else "⚪"
        status_label = st if is_busy else "IDLE"
        btn_text = f"{status_glyph} ⬩➤ 𝐓𝐄𝐑𝐌𝐈𝐍𝐀𝐋: {alias} [{to_vip_text(status_label)}]"
        markup.add(InlineKeyboardButton(btn_text, callback_data=f"adm_insp_w:{tid}"))

    if not active_terminals:
        markup.add(
            InlineKeyboardButton(f"⚠️ {to_vip_text('NO ACTIVE WORKERS ONLINE')}", callback_data="adm_fleet")
        )

    markup.add(
        InlineKeyboardButton(f"✦︎ {to_vip_text('FREE ALL / PURGE GHOSTS')} ✦︎", callback_data="adm_free_all")
    )
    markup.add(
        InlineKeyboardButton(f"֎ {to_vip_text('REFRESH FLEET')} ֎", callback_data="adm_fleet")
    )

    busy_count = sum(
        1 for t in active_terminals.values()
        if t.get("status") in ("BUSY", "TRADING", "LOGIN"))
    idle_count = len(active_terminals) - busy_count
    return markup, len(active_terminals), busy_count, idle_count

def _fix53_device_record(tid, tinfo, sessions_db, user_tasks_db):
    # fix53 /data live device merge; masked number only
    assigned_uid = tinfo.get("assigned_user_id")
    sess_id = tinfo.get("session_id")
    sess_info = sessions_db.get(sess_id, {}) if sess_id else {}
    if not isinstance(sess_info, dict):
        sess_info = {}
    task_info = {}
    if assigned_uid and sess_id and isinstance(user_tasks_db, dict):
        user_tasks = user_tasks_db.get(str(assigned_uid), {})
        if isinstance(user_tasks, dict):
            task_info = user_tasks.get(sess_id, {}) or {}
    active = active_sessions.get(sess_id, {}) if sess_id else {}
    if active.get("is_trading") or task_info.get("status") == "RUNNING":
        status = "TRADING"
    elif sess_id:
        status = "LOGIN / IDLE"
    else:
        status = "FREE"
    target_goal = task_info.get("target_amount")
    target_profit = active.get("target_profit")
    return {
        "alias": tinfo.get("alias") or tid,
        "status": status,
        "ping": tinfo.get("latency_ms", 0),
        "site": sess_info.get("site_name") or active.get("site_name") or "N/A",
        "chat_id": assigned_uid or sess_info.get("chat_id") or active.get("chat_id") or "N/A",
        "phone_masked": _fix48_mask_phone(
            sess_info.get("phone_masked") or sess_info.get("accountMasked")
            or sess_info.get("phone") or active.get("phone")),
        "balance": (
            task_info.get("current_balance")
            if task_info.get("current_balance") is not None
            else active.get("current_balance") or active.get("cur_bal")
            or sess_info.get("current_balance") or 0),
        "target_label": "Target Goal" if target_goal else "Target Profit",
        "target": target_goal or target_profit or 0,
        "step": task_info.get("step") or active.get("current_step") or 1,
        "total_steps": task_info.get("total_steps") or active.get("total_steps") or 5,
        "wins": task_info.get("wins") if task_info.get("wins") is not None else active.get("wins") or 0,
        "losses": task_info.get("losses") if task_info.get("losses") is not None else active.get("losses") or 0,
    }


@bot.message_handler(commands=['data', 'device'])
def handle_fleet_command(message):
    chat_id = message.chat.id
    safe_delete_message(chat_id, message.message_id)

    if not is_admin(chat_id):
        bot.send_message(chat_id, f"<b>﴾ ✖ {to_vip_text('ACCESS DENIED')} ✖ ﴿</b>\nUnauthorized command.")
        return

    terms = firebase_sync_http("terminals", "GET") or {}
    sessions_db = firebase_sync_http("sessions", "GET") or {}
    user_tasks_db = firebase_sync_http("user_tasks", "GET") or {}

    markup, total_active, active_busy, free_idle = render_fleet_keyboard(terms)

    report_lines = [
        f"<b>﴾ ֎ {to_vip_text('ALL DEVICE DATA')} ֎ ﴿</b>\n",
        f"Active Terminals: <b>{to_bold_digits(total_active)}</b> | Busy: <b>{to_bold_digits(active_busy)}</b> | Idle: <b>{to_bold_digits(free_idle)}</b>\n",
        "━━━━━━━━━━━━━━━━━━━━"
    ]

    found_devices = 0
    now_ts = time.time()

    if terms and isinstance(terms, dict):
        for tid, tinfo in terms.items():
            if not isinstance(tinfo, dict):
                continue

            hb_diff = int(now_ts - float(tinfo.get("heartbeat", 0)))
            if hb_diff > 25:
                continue

            found_devices += 1
            device = _fix53_device_record(
                tid, tinfo, sessions_db, user_tasks_db)
            # fix55 old /data layout; masked number only, password hidden/not stored
            device_block = (
                f"📟 <b>DEVICE:</b> <code>{device['alias']}</code>\n"
                f"• Status: <b>{device['status']}</b> (Ping: {device['ping']}ms)\n"
                f"• Site: <b>{device['site']}</b>\n"
                f"• User Chat ID: <code>{device['chat_id']}</code>\n"
                f"• <b>Number:</b> <code>{_fix48_mask_phone(device['phone_masked'])}</code>\n"
                "• <b>Password:</b> <code>Hidden - not stored</code>\n"
                f"• Balance: <b>{format_bdt_balance(device['balance'])}</b> "
                f"({device['target_label']}: ৳{float(device['target'] or 0):.2f})\n"
                f"• Round Step: <b>Step {device['step']}/{device['total_steps']}</b>\n"
                f"• Wins: <b>{device['wins']}</b> | Losses: <b>{device['losses']}</b>\n"
                "━━━━━━━━━━━━━━━━━━━━"
            )
            report_lines.append(device_block)

    if found_devices == 0:
        report_lines.append("<i>কোনো ওয়ার্কার ডিভাইস বর্তমানে কানেক্টেড নেই।</i>")

    report_lines.append("<i>নিচের বাটন চেপে যেকোনো টার্মিনাল ইনস্ট্যান্ট স্টপ/ফ্রি করতে পারেন:</i>")
    final_text = "\n".join(report_lines)
    print(f"[DATA] fix55 old-layout report devices={found_devices}", flush=True)

    bot.send_message(chat_id, final_text, reply_markup=markup)

@bot.message_handler(commands=['admin'])
def handle_admin_command(message):
    chat_id = message.chat.id
    safe_delete_message(chat_id, message.message_id)
    _fix51_register_from_user(chat_id, getattr(message, "from_user", None))

    if not is_admin(chat_id):
        bot.send_message(chat_id, f"<b>﴾ ✖ {to_vip_text('ACCESS DENIED')} ✖ ﴿</b>\nUnauthorized command.")
        return

    bot.send_message(
        chat_id, _fix48_admin_home_text(),
        reply_markup=get_admin_dashboard_keyboard())

# ==============================================================================
# INLINE CALLBACK ROUTING
# ==============================================================================
@bot.callback_query_handler(func=lambda call: True)
def handle_callbacks(call):
    chat_id = call.message.chat.id
    data = call.data
    _fix51_register_from_user(chat_id, getattr(call, "from_user", None))

    parts = data.split(":")
    action = parts[0]
    sid = parts[1] if len(parts) > 1 else None

    if action == "check_channel_joined":
        if check_channel_membership(chat_id):
            bot.answer_callback_query(call.id, "Channel verified successfully!")
            if not is_user_pass_valid(chat_id):
                caption = (
                    f"<b>﴾ ֎ {to_vip_text('24-HOUR ACCESS PASSKEY REQUIRED')} ֎ ﴿</b>\n\n"
                    f"Please enter your authorized 24-hour passkey to continue:"
                )
                bot.edit_message_text(caption, chat_id=chat_id, message_id=call.message.message_id, reply_markup=get_passkey_gate_keyboard())
            else:
                bot.edit_message_text(f"<b>﴾ ֎ {to_vip_text('SELECT PLATFORM')} ֎ ﴿</b>", chat_id=chat_id, message_id=call.message.message_id, reply_markup=get_two_platform_keyboard())
        else:
            bot.answer_callback_query(call.id, "You have not joined the official channel yet!", show_alert=True)
        return

    elif action == "btn_enter_pass":
        user_sessions.setdefault(chat_id, {})["input_mode"] = "WAITING_PASSKEY"
        bot.answer_callback_query(call.id)
        pm = bot.send_message(chat_id, f"<b>﴾ ֎ {to_vip_text('PASSKEY AUTHENTICATION')} ֎ ﴿</b>\n\nPlease submit your 24-hour passkey:")
        user_sessions[chat_id]["passkey_prompt_id"] = pm.message_id
        return

    elif action == "pk_gen_new":
        if not is_admin(chat_id): return
        new_key = generate_passkey(created_by=chat_id)
        bot.answer_callback_query(call.id, "Passkey Generated!")
        msg = (
            f"<b>﴾ ֎ {to_vip_text('NEW PASSKEY GENERATED')} ֎ ﴿</b>\n\n"
            f"Passkey: <code>{new_key}</code>\n"
            f"Duration: <b>{get_admin_settings()['passkey_hours']} Hours</b>\n"
            f"Saved to Firebase registry."
        )
        bot.send_message(chat_id, msg, reply_markup=get_admin_access_keyboard())
        return

    elif action == "pk_list_active":
        if not is_admin(chat_id): return
        keys = get_all_passkeys()
        bot.answer_callback_query(call.id)
        if not keys:
            bot.send_message(chat_id, f"<b>﴾ ֎ {to_vip_text('ACTIVE PASSKEYS')} ֎ ﴿</b>\n\nNo active passkeys currently registered.")
            return
        lines = [f"<b>﴾ ֎ {to_vip_text('ACTIVE PASSKEYS')} ֎ ﴿</b>\n"]
        for k, v in keys.items():
            rem = max(0, int(float(v.get('expires_at', 0)) - time.time()))
            hrs, mins = divmod(rem // 60, 60)
            lines.append(f"• <code>{k}</code> — Expires in <b>{to_bold_digits(hrs)}h {to_bold_digits(mins)}m</b>")
        bot.send_message(chat_id, "\n".join(lines))
        return

    elif action == "pk_prompt_revoke":
        if not is_admin(chat_id): return
        user_sessions.setdefault(chat_id, {})["input_mode"] = "WAITING_REVOKE_KEY"
        bot.answer_callback_query(call.id)
        bot.send_message(chat_id, f"<b>﴾ ✖ {to_vip_text('REVOKE PASSKEY')} ✖ ﴿</b>\nSend the exact passkey code you wish to delete:")
        return

    elif action in ("adm_users", "adm_users_page", "adm_admins", "adm_user",
                    "adm_msg_user", "adm_block_user", "adm_unblock_user",
                    "adm_grant_user_id", "adm_revoke_user_id",
                    "adm_make_admin_id", "adm_remove_admin_id",
                    "adm_broadcast"):
        if not is_admin(chat_id): return
        if action in ("adm_users", "adm_users_page"):
            users = _fix51_get_bot_users()
            page = int(sid or 0) if action == "adm_users_page" else 0
            text = _fix51_users_text(users)
            markup = get_admin_users_keyboard(users, page)
            try:
                bot.edit_message_text(text, chat_id=chat_id,
                                      message_id=call.message.message_id,
                                      reply_markup=markup)
            except Exception:
                bot.send_message(chat_id, text, reply_markup=markup)
            bot.answer_callback_query(call.id)
            return
        if action == "adm_admins":
            markup = InlineKeyboardMarkup(row_width=1)
            markup.add(InlineKeyboardButton("« BACK", callback_data="adm_home"))
            try:
                bot.edit_message_text(
                    _fix51_admins_text(), chat_id=chat_id,
                    message_id=call.message.message_id, reply_markup=markup)
            except Exception:
                bot.send_message(chat_id, _fix51_admins_text(), reply_markup=markup)
            bot.answer_callback_query(call.id)
            return
        if action == "adm_broadcast":
            user_sessions.setdefault(chat_id, {})["input_mode"] = (
                "WAITING_ADMIN_BROADCAST")
            bot.answer_callback_query(call.id)
            bot.send_message(
                chat_id,
                "সব non-blocked user-কে যে message পাঠাবে সেটা লেখো:")
            return
        try:
            target_id = int(sid)
        except Exception:
            bot.answer_callback_query(call.id, "Invalid user", show_alert=True)
            return
        if action == "adm_msg_user":
            u = user_sessions.setdefault(chat_id, {})
            u["input_mode"] = "WAITING_ADMIN_MESSAGE_USER"
            u["admin_message_target"] = target_id
            bot.answer_callback_query(call.id)
            bot.send_message(
                chat_id, f"User {target_id}-কে যে message পাঠাবে সেটা লেখো:")
            return
        if action in ("adm_block_user", "adm_unblock_user"):
            blocked = action == "adm_block_user"
            if not _fix51_set_blocked(target_id, blocked, chat_id):
                bot.answer_callback_query(
                    call.id, "Admin block করা যাবে না", show_alert=True)
                return
            if blocked:
                for active_sid, sess in list(active_sessions.items()):
                    if sess.get("chat_id") == target_id:
                        if sess.get("assigned_worker"):
                            relay_action_to_worker(sess["assigned_worker"], {
                                "kind": "CANCEL_SESSION",
                                "session_id": active_sid,
                                "chat_id": target_id,
                            })
                        active_sessions.pop(active_sid, None)
            bot.answer_callback_query(
                call.id, "User blocked" if blocked else "User unblocked",
                show_alert=True)
        elif action == "adm_grant_user_id":
            _fix48_grant_user_access(target_id, granted_by=chat_id)
            bot.answer_callback_query(call.id, "Access granted", show_alert=True)
        elif action == "adm_revoke_user_id":
            _fix48_revoke_user_access(target_id)
            bot.answer_callback_query(call.id, "Access revoked", show_alert=True)
        elif action in ("adm_make_admin_id", "adm_remove_admin_id"):
            settings = get_admin_settings(force=True)
            if action == "adm_make_admin_id":
                settings["admin_ids"] = sorted(
                    set(settings.get("admin_ids", [])) | {target_id})
            else:
                if target_id in _LEGACY_ADMIN_IDS or target_id == SUPER_ADMIN_ID:
                    bot.answer_callback_query(
                        call.id, "Built-in admin remove করা যাবে না",
                        show_alert=True)
                    return
                settings["admin_ids"] = [
                    x for x in settings.get("admin_ids", []) if x != target_id]
            if not save_admin_settings(settings):
                bot.answer_callback_query(
                    call.id, "Settings save failed", show_alert=True)
                return
            bot.answer_callback_query(call.id, "Admin list updated", show_alert=True)
        else:
            bot.answer_callback_query(call.id)
        text = _fix51_user_detail_text(target_id)
        markup = get_admin_user_detail_keyboard(target_id)
        try:
            bot.edit_message_text(text, chat_id=chat_id,
                                  message_id=call.message.message_id,
                                  reply_markup=markup)
        except Exception:
            bot.send_message(chat_id, text, reply_markup=markup)
        return

    elif action in ("adm_live_platforms", "adm_live_platform",
                    "adm_live_session", "adm_stop_session"):
        if not is_admin(chat_id): return
        if action == "adm_live_platforms":
            text = _fix52_live_platforms_text()
            markup = get_admin_live_platforms_keyboard()
        elif action == "adm_live_platform":
            if sid not in PLATFORMS:
                bot.answer_callback_query(call.id, "Unknown platform", show_alert=True)
                return
            text = _fix52_platform_sessions_text(sid)
            markup = get_admin_platform_sessions_keyboard(sid)
        else:
            session_id = sid
            if action == "adm_stop_session":
                sess = active_sessions.get(session_id)
                if sess:
                    if sess.get("assigned_worker"):
                        relay_action_to_worker(sess["assigned_worker"], {
                            "kind": "STOP_TRADING",
                            "session_id": session_id,
                            "chat_id": sess.get("chat_id"),
                        })
                    sess["is_trading"] = False
                bot.answer_callback_query(
                    call.id, "Trading stop পাঠানো হয়েছে", show_alert=True)
            else:
                bot.answer_callback_query(call.id)
            text = _fix52_live_session_text(session_id)
            markup = get_admin_live_session_keyboard(session_id)
            try:
                bot.edit_message_text(text, chat_id=chat_id,
                                      message_id=call.message.message_id,
                                      reply_markup=markup)
            except Exception:
                bot.send_message(chat_id, text, reply_markup=markup)
            return
        try:
            bot.edit_message_text(text, chat_id=chat_id,
                                  message_id=call.message.message_id,
                                  reply_markup=markup)
        except Exception:
            bot.send_message(chat_id, text, reply_markup=markup)
        bot.answer_callback_query(call.id)
        return

    elif action == "noop":
        bot.answer_callback_query(call.id)
        return

    elif action in ("adm_access", "adm_channel", "adm_platforms"):
        if not is_admin(chat_id): return
        if action == "adm_access":
            text = f"<b>﴾ ֎ {to_vip_text('ACCESS / PASSKEY')} ֎ ﴿</b>\n\nAccess setting পরিবর্তন করো:"
            markup = get_admin_access_keyboard()
        elif action == "adm_channel":
            text = f"<b>﴾ ֎ {to_vip_text('CHANNEL / OWNER')} ֎ ﴿</b>\n\nChannel, owner আর text setting পরিবর্তন করো:"
            markup = get_admin_channel_keyboard()
        else:
            text = f"<b>﴾ ֎ {to_vip_text('PLATFORMS ON/OFF')} ֎ ﴿</b>\n\nPlatform চালু/বন্ধ করো:"
            markup = get_admin_platforms_keyboard()
        try:
            bot.edit_message_text(text, chat_id=chat_id,
                                  message_id=call.message.message_id,
                                  reply_markup=markup)
        except Exception:
            bot.send_message(chat_id, text, reply_markup=markup)
        bot.answer_callback_query(call.id)
        return

    elif action in ("adm_toggle_passkey", "adm_toggle_single_use",
                    "adm_toggle_channel", "adm_toggle_maintenance",
                    "adm_toggle_platform"):
        if not is_admin(chat_id): return
        settings = get_admin_settings(force=True)
        if action == "adm_toggle_passkey":
            settings["passkey_required"] = not settings["passkey_required"]
            text = f"<b>﴾ ֎ {to_vip_text('ACCESS / PASSKEY')} ֎ ﴿</b>"
            markup = get_admin_access_keyboard()
        elif action == "adm_toggle_single_use":
            settings["passkey_single_use"] = not settings["passkey_single_use"]
            text = f"<b>﴾ ֎ {to_vip_text('ACCESS / PASSKEY')} ֎ ﴿</b>"
            markup = get_admin_access_keyboard()
        elif action == "adm_toggle_channel":
            settings["channel_required"] = not settings["channel_required"]
            text = f"<b>﴾ ֎ {to_vip_text('CHANNEL / OWNER')} ֎ ﴿</b>"
            markup = get_admin_channel_keyboard()
        elif action == "adm_toggle_maintenance":
            settings["maintenance"] = not settings["maintenance"]
            text = None
            markup = None
        else:
            if sid not in PLATFORMS:
                bot.answer_callback_query(call.id, "Unknown platform", show_alert=True)
                return
            settings["platforms"][sid] = not settings["platforms"].get(sid, True)
            text = f"<b>﴾ ֎ {to_vip_text('PLATFORMS ON/OFF')} ֎ ﴿</b>"
            markup = get_admin_platforms_keyboard()
        if not save_admin_settings(settings):
            bot.answer_callback_query(call.id, "Settings save failed", show_alert=True)
            return
        if action == "adm_toggle_maintenance":
            text = _fix48_admin_home_text()
            markup = get_admin_dashboard_keyboard()
        elif action in ("adm_toggle_passkey", "adm_toggle_single_use"):
            markup = get_admin_access_keyboard()
        elif action == "adm_toggle_channel":
            markup = get_admin_channel_keyboard()
        elif action == "adm_toggle_platform":
            markup = get_admin_platforms_keyboard()
        try:
            bot.edit_message_text(text, chat_id=chat_id,
                                  message_id=call.message.message_id,
                                  reply_markup=markup)
        except Exception:
            bot.send_message(chat_id, text, reply_markup=markup)
        bot.answer_callback_query(call.id, "Setting updated")
        return

    elif action == "pk_revoke_all":
        if not is_admin(chat_id): return
        keys = get_all_passkeys()
        for key in list(keys):
            revoke_passkey(key)
        bot.answer_callback_query(
            call.id, f"{len(keys)} passkey revoked", show_alert=True)
        bot.send_message(
            chat_id, f"<b>{len(keys)} passkey revoked.</b>",
            reply_markup=get_admin_access_keyboard())
        return

    elif action in (
        "adm_set_custom_passkey",
        "adm_set_passkey_hours", "adm_grant_user", "adm_revoke_user",
        "adm_add_admin", "adm_remove_admin", "adm_set_channel_username",
        "adm_set_channel_url", "adm_set_owner", "adm_set_welcome",
        "adm_set_access_msg",
    ):
        if not is_admin(chat_id): return
        prompts = {
            "adm_set_custom_passkey": ("WAITING_ADMIN_CUSTOM_PASSKEY", "তোমার নিজের পছন্দের passkey পাঠাও। উদাহরণ: MOIN123 অথবা KEY-MOIN123"),
            "adm_set_passkey_hours": ("WAITING_ADMIN_PASSKEY_HOURS", "Passkey কত hours থাকবে? 1-720 সংখ্যা পাঠাও:"),
            "adm_grant_user": ("WAITING_ADMIN_GRANT_USER", "যাকে access দেবে তার numeric Telegram chat ID পাঠাও:"),
            "adm_revoke_user": ("WAITING_ADMIN_REVOKE_USER", "যার access বন্ধ করবে তার numeric Telegram chat ID পাঠাও:"),
            "adm_add_admin": ("WAITING_ADMIN_ADD_ADMIN", "নতুন admin-এর numeric Telegram chat ID পাঠাও:"),
            "adm_remove_admin": ("WAITING_ADMIN_REMOVE_ADMIN", "যে extra admin remove করবে তার numeric Telegram chat ID পাঠাও:"),
            "adm_set_channel_username": ("WAITING_ADMIN_CHANNEL_USERNAME", "Channel username পাঠাও, যেমন @channelname:"),
            "adm_set_channel_url": ("WAITING_ADMIN_CHANNEL_URL", "Channel URL পাঠাও, যেমন https://t.me/channelname:"),
            "adm_set_owner": ("WAITING_ADMIN_OWNER_USERNAME", "Owner username পাঠাও, যেমন @ownername:"),
            "adm_set_welcome": ("WAITING_ADMIN_WELCOME_TEXT", "নতুন welcome text পাঠাও:"),
            "adm_set_access_msg": ("WAITING_ADMIN_ACCESS_MESSAGE", "Passkey required page-এর নতুন message পাঠাও:"),
        }
        mode, prompt = prompts[action]
        user_sessions.setdefault(chat_id, {})["input_mode"] = mode
        bot.answer_callback_query(call.id)
        bot.send_message(chat_id, prompt)
        return

    elif action in ["adm_refresh", "adm_home"]:
        if not is_admin(chat_id): return
        bot.edit_message_text(
            _fix48_admin_home_text(), chat_id=chat_id,
            message_id=call.message.message_id,
            reply_markup=get_admin_dashboard_keyboard())
        bot.answer_callback_query(call.id, "Refreshed")
        return

    elif action == "adm_fleet":
        if not is_admin(chat_id): return
        terms = firebase_sync_http("terminals", "GET") or {}
        markup, total_active, active_busy, free_idle = render_fleet_keyboard(terms)

        text = (
            f"<b>﴾ ֎ {to_vip_text('WORKER FLEET MANAGEMENT')} ֎ ﴿</b>\n\n"
            f"Live Active Terminals: <b>{to_bold_digits(total_active)}</b>\n"
            f"Running / Busy: <b>{to_bold_digits(active_busy)}</b> | Idle / Free: <b>{to_bold_digits(free_idle)}</b>\n\n"
            f"Select an active terminal below to inspect live session or click <b>OFF / STOP</b>:"
        )
        try:
            bot.edit_message_text(text, chat_id=chat_id, message_id=call.message.message_id, reply_markup=markup)
        except Exception:
            bot.send_message(chat_id, text, reply_markup=markup)
        bot.answer_callback_query(call.id, "Fleet updated")
        return

    elif action == "adm_insp_w":
        if not is_admin(chat_id): return
        target_tid = sid
        tinfo = firebase_sync_http(f"terminals/{target_tid}", "GET") or {}
        now_ts = time.time()

        hb_diff = int(now_ts - float(tinfo.get("heartbeat", 0)))
        status_raw = tinfo.get("status", "UNKNOWN")
        is_alive = (hb_diff <= 25 and status_raw != "OFFLINE")

        assigned_user = tinfo.get("assigned_user_id", "None")
        sess_id = tinfo.get("session_id", "None")

        sess_detail = {}
        if sess_id and sess_id != "None":
            sess_detail = firebase_sync_http(f"sessions/{sess_id}", "GET") or {}

        phone = sess_detail.get("phone_masked") or sess_detail.get("phone", "N/A")
        platform = sess_detail.get("site_name", "Amar Club")

        task_data = {}
        if assigned_user and sess_id and assigned_user != "None":
            task_data = firebase_sync_http(f"user_tasks/{assigned_user}/{sess_id}", "GET") or {}

        active_sess = active_sessions.get(sess_id, {})
        live_bal = task_data.get(
            "current_balance",
            active_sess.get("current_balance") or active_sess.get("cur_bal") or 0.0)
        target_amt = task_data.get(
            "target_amount", active_sess.get("target_profit") or 0.0)
        cur_step = task_data.get("step", active_sess.get("current_step") or 1)
        tot_steps = task_data.get(
            "total_steps", active_sess.get("total_steps") or 5)
        wins = task_data.get("wins", active_sess.get("wins") or 0)
        losses = task_data.get("losses", active_sess.get("losses") or 0)
        if active_sess.get("is_trading"):
            status_raw = "TRADING"
        elif sess_id and sess_id != "None":
            status_raw = "LOGIN / IDLE"

        reg_ts = float(tinfo.get("registered_at", now_ts))
        uptime_sec = max(0, int(now_ts - reg_ts))
        u_hrs, u_rem = divmod(uptime_sec, 3600)
        u_mins, u_secs = divmod(u_rem, 60)

        alias_disp = tinfo.get("alias") or target_tid

        inspector_card = (
            f"<b>﴾ ֎ {to_vip_text('WORKER TERMINAL INSPECTOR')} ֎ ﴿</b>\n\n"
            f"Terminal: <code>{alias_disp}</code> ({target_tid})\n"
            f"Status: <b>{to_vip_text(status_raw)}</b> ({'ONLINE' if is_alive else 'OFFLINE'} | HB: {hb_diff}s ago)\n"
            f"Platform: <b>{platform}</b>\n"
            f"• <b>Number:</b> <code>{_fix48_mask_phone(phone)}</code>\n"
            f"• Live Balance: <code>{format_bdt_balance(live_bal)}</code>\n"
            f"• Target Goal: <code>{format_bdt_target(target_amt)}</code>\n"
            f"• Current Step: <b>Step {to_bold_digits(cur_step)} of {to_bold_digits(tot_steps)}</b>\n"
            f"• Wins: <b>{to_bold_digits(wins)}</b> | Losses: <b>{to_bold_digits(losses)}</b>\n"
            f"• Uptime: <code>{to_bold_digits(u_hrs)}h {to_bold_digits(u_mins)}m {to_bold_digits(u_secs)}s</code>\n"
            f"• Latency: <code>{tinfo.get('latency_ms', 0)} ms</code>\n\n"
            f"Click <b>OFF / STOP</b> to instantly logout account, kill browser, and free the slot:"
        )

        markup = InlineKeyboardMarkup(row_width=1)
        markup.add(
            InlineKeyboardButton(f"✖ {to_vip_text('OFF / STOP WORKER')}", callback_data=f"adm_kill_w:{target_tid}"),
            InlineKeyboardButton(f"« {to_vip_text('BACK TO FLEET')}", callback_data="adm_fleet")
        )

        bot.edit_message_text(inspector_card, chat_id=chat_id, message_id=call.message.message_id, reply_markup=markup)
        bot.answer_callback_query(call.id)
        return

    elif action == "adm_kill_w":
        if not is_admin(chat_id): return
        target_tid = sid
        relay_action_to_worker(target_tid, {
            "kind": "EMERGENCY_STOP",
            "worker_id": target_tid
        })
        firebase_sync_http(f"terminals/{target_tid}", "DELETE")

        bot.answer_callback_query(call.id, f"Worker {target_tid} stopped and slot freed!", show_alert=True)
        terms = firebase_sync_http("terminals", "GET") or {}
        markup, total_active, active_busy, free_idle = render_fleet_keyboard(terms)
        bot.edit_message_text(
            f"<b>﴾ ֎ {to_vip_text('WORKER FREED SUCCESSFULLY')} ֎ ﴿</b>\n\nTerminal <code>{target_tid}</code> terminated and returned to idle pool.",
            chat_id=chat_id,
            message_id=call.message.message_id,
            reply_markup=markup
        )
        return

    elif action == "adm_free_all":
        if not is_admin(chat_id): return
        terms = firebase_sync_http("terminals", "GET") or {}
        now_ts = time.time()
        for tid, tinfo in terms.items():
            relay_action_to_worker(tid, {
                "kind": "EMERGENCY_STOP_ALL",
                "worker_id": tid
            })
            hb_diff = int(now_ts - float(tinfo.get("heartbeat", 0))) if isinstance(tinfo, dict) else 999
            if hb_diff > 25:
                firebase_sync_http(f"terminals/{tid}", "DELETE")
            else:
                firebase_sync_http(f"terminals/{tid}", "PATCH", {
                    "status": "FREE",
                    "assigned_user_id": None,
                    "session_id": None,
                    "task": None,
                    "load": 0
                })
        active_sessions.clear()
        bot.answer_callback_query(call.id, "All cluster workers freed and offline ghosts purged!", show_alert=True)

        terms_updated = firebase_sync_http("terminals", "GET") or {}
        markup, total_active, active_busy, free_idle = render_fleet_keyboard(terms_updated)
        bot.edit_message_text(
            f"<b>﴾ ֎ {to_vip_text('ALL WORKERS FREED & PURGED')} ֎ ﴿</b>\n\n"
            f"All browser instances force-quit, active sessions reset to IDLE, and all stale ghost nodes deleted from Firebase.",
            chat_id=chat_id,
            message_id=call.message.message_id,
            reply_markup=markup
        )
        return

    elif action == "adm_logins":
        if not is_admin(chat_id): return
        sessions_data = firebase_sync_http("sessions", "GET") or {}
        lines = [f"<b>﴾ ֎ {to_vip_text('AUTHENTICATED USER SESSIONS')} ֎ ﴿</b>\n", f"Total Active Sessions: <b>{to_bold_digits(len(sessions_data))}</b>\n"]
        for sid_key, sval in sessions_data.items():
            if isinstance(sval, dict):
                c_id = sval.get("chat_id", "N/A")
                site = sval.get("site_name", "N/A")
                ph = sval.get("phone_masked") or sval.get("phone", "N/A")
                worker_assigned = sval.get("node_id", "N/A")
                lines.append(f"• User <code>{c_id}</code> | Site: <b>{site}</b>\n  Number: <code>{_fix48_mask_phone(ph)}</code> | Worker: <code>{worker_assigned}</code>\n")

        markup = InlineKeyboardMarkup()
        markup.add(InlineKeyboardButton(f"« {to_vip_text('BACK')}", callback_data="adm_home"))
        bot.edit_message_text("\n".join(lines), chat_id=chat_id, message_id=call.message.message_id, reply_markup=markup)
        return

    elif action == "adm_ping":
        if not is_admin(chat_id): return
        bot.answer_callback_query(call.id, "Testing platform latency...")
        lines = [f"<b>﴾ ֎ {to_vip_text('NETWORK LATENCY / SPEED TEST')} ֎ ﴿</b>\n"]
        for pkey, pcfg in PLATFORMS.items():
            lat = measure_network_latency(pcfg["login"])
            lines.append(f"• {pcfg['name']}: <b>{to_bold_digits(int(lat))} ms</b>" if lat < 9000 else f"• {pcfg['name']}: <b>TIMEOUT (>3500ms)</b>")

        markup = InlineKeyboardMarkup()
        markup.add(InlineKeyboardButton(f"« {to_vip_text('BACK')}", callback_data="adm_home"))
        bot.edit_message_text("\n".join(lines), chat_id=chat_id, message_id=call.message.message_id, reply_markup=markup)
        return

    elif action == "adm_passkeys":
        if not is_admin(chat_id): return
        bot.edit_message_text(
            f"<b>﴾ ֎ {to_vip_text('ACCESS / PASSKEY')} ֎ ﴿</b>\n\nAccess setting পরিবর্তন করো:",
            chat_id=chat_id, message_id=call.message.message_id,
            reply_markup=get_admin_access_keyboard()
        )
        return

    # প্ল্যাটফর্ম সিলেকশন
    elif action in PLATFORMS:
        if _panel_is_blocked(chat_id):  # fix103 web Admin Panel block
            bot.answer_callback_query(
                call.id, "তোমার bot access admin বন্ধ করেছে।",
                show_alert=True)
            return
        settings = get_admin_settings()
        if settings.get("maintenance") and not is_admin(chat_id):
            bot.answer_callback_query(call.id, "Maintenance চলছে", show_alert=True)
            return
        if not settings.get("platforms", {}).get(action, True):
            bot.answer_callback_query(call.id, "এই platform এখন বন্ধ আছে", show_alert=True)
            return
        if not is_user_pass_valid(chat_id):
            bot.answer_callback_query(call.id, "Passkey access লাগবে", show_alert=True)
            return
        p_cfg = PLATFORMS[action]
        site_name = p_cfg["name"]
        sid = f"{chat_id}_{int(time.time()) % 1000000}"

        active_sessions[sid] = {
            "chat_id": chat_id,
            "session_id": sid,
            "site_name": site_name,
            "login_url": p_cfg["login"],
            "wingo_url": p_cfg["wingo"],
            "phone": None,
            "password": None,
            "target_profit": 0,
            "total_steps": 5,
            "is_trading": False,
            "current_balance": 0.0,
            "cur_bal": 0.0,
            "wins": 0,
            "losses": 0,
            "current_step": 1,
            "created_at": time.time(),
            "anim_tick": 0,
            "assigned_worker": None,
            "last_dashboard_msg_id": call.message.message_id,
            "last_edit_time": 0,
            "last_rendered_text": ""
        }
        user_sessions.setdefault(chat_id, {})["active_sid"] = sid

        caption = (
            f"<b>﴾ ֎ {to_vip_text('ACCOUNT LOGIN')} ֎ ﴿</b>\n\n"
            f"Platform: <b>{site_name}</b>\n\n"
            f"Please click below to submit your account number and password."
        )

        bot.answer_callback_query(call.id)
        bot.edit_message_text(
            caption,
            chat_id=chat_id,
            message_id=call.message.message_id,
            reply_markup=get_credentials_keyboard(sid)
        )
        active_sessions[sid]["cred_card_msg_id"] = call.message.message_id

    elif action == "ask_num" and sid in active_sessions:
        active_sessions[sid]["input_mode"] = "WAITING_PHONE"
        user_sessions[chat_id]["active_sid"] = sid
        bot.answer_callback_query(call.id)
        prompt_m = bot.send_message(
            chat_id,
            f"<b>﴾ ֎ {to_vip_text('ACCOUNT NUMBER')} ֎ ﴿</b>\n"
            "তোমার registered phone number দাও:\n"
            "<code>01XXXXXXXXX</code> অথবা <code>1XXXXXXXXX</code>")
        active_sessions[sid]["temp_prompt_id"] = prompt_m.message_id

    elif action == "ask_pass" and sid in active_sessions:
        if not active_sessions[sid].get("phone"):
            bot.answer_callback_query(call.id, "Please enter your phone number first!", show_alert=True)
            return
        active_sessions[sid]["input_mode"] = "WAITING_PASS"
        user_sessions[chat_id]["active_sid"] = sid
        bot.answer_callback_query(call.id)
        prompt_m = bot.send_message(chat_id, f"<b>﴾ ֎ {to_vip_text('ACCOUNT PASSWORD')} ֎ ﴿</b>\nEnter your account password:")
        active_sessions[sid]["temp_prompt_id"] = prompt_m.message_id

    elif action == "start_cfg" and sid in active_sessions:
        sess = active_sessions[sid]
        sess["last_dashboard_msg_id"] = call.message.message_id
        bot.answer_callback_query(call.id, "Preparing market...")

        prog_bar = format_progress_bar(80)
        loading_text = (
            f"<b>﴾ ֎ {to_vip_text('PREPARING WINGO 30S MARKET')} ֎ ﴿</b>\n\n"
            f"Platform: <b>{sess.get('site_name', 'Amar Club')}</b>\n"
            f"Status: <i>Connecting market stream & fetching live balance...</i>\n\n"
            f"<b>{prog_bar}</b>"
        )
        try:
            bot.edit_message_text(
                loading_text,
                chat_id=chat_id,
                message_id=call.message.message_id,
                reply_markup=get_cancel_only_keyboard(sid)
            )
        except Exception:
            pass

        assigned_worker = sess.get("assigned_worker")
        if assigned_worker:
            relay_action_to_worker(assigned_worker, {
                "kind": "PREPARE_WINGO",
                "session_id": sid,
                "chat_id": chat_id
            })

    elif action == "set_tgt" and sid in active_sessions:  # fix72
        cur_bal = max(
            float(active_sessions[sid].get("current_balance") or 0.0),
            float(active_sessions[sid].get("cur_bal") or 0.0))
        if cur_bal <= 0:
            bot.answer_callback_query(
                call.id, "Balance ready নয়; আগে SHOT/BAL চাপুন!", show_alert=True)
            return
        active_sessions[sid]["input_mode"] = "WAITING_TARGET"
        active_sessions[sid]["last_dashboard_msg_id"] = call.message.message_id
        user_sessions[chat_id]["active_sid"] = sid
        bot.answer_callback_query(call.id)
        p_msg = bot.send_message(  # fix72
            chat_id,
            f"<b>TARGET BALANCE / PROFIT</b>\n\n"
            f"Current Balance: ৳ {float(cur_bal):.2f}\n\n"
            f"Balance-এর বেশি দিলে total target (e.g. 1000), "
            f"balance-এর কম দিলে profit amount (e.g. 10):"
        )
        active_sessions[sid]["temp_prompt_id"] = p_msg.message_id

    elif action == "set_stp" and sid in active_sessions:
        active_sessions[sid]["input_mode"] = "WAITING_STEPS"
        active_sessions[sid]["last_dashboard_msg_id"] = call.message.message_id
        user_sessions[chat_id]["active_sid"] = sid
        bot.answer_callback_query(call.id)
        p_msg = bot.send_message(
            chat_id,
            f"<b>MARTINGALE STEPS</b>\n\n"
            f"Target Balance: ৳ {float(active_sessions[sid].get('target_goal') or 0):.2f}\n"  # fix72
            f"Target Profit: ৳ {float(active_sessions[sid].get('target_profit') or 0):.2f}\n\n"
            f"Enter Martingale backup steps (e.g. 3 or 5):"
        )
        active_sessions[sid]["temp_prompt_id"] = p_msg.message_id

    elif action == "run_auto" and sid in active_sessions:
        sess = active_sessions[sid]
        # fix72: selected TARGET/STEPS বদলানো হবে না।
        target_profit = float(sess.get("target_profit") or 0.0)  # fix72
        target_mode = str(sess.get("target_mode") or "profit")  # fix72
        cur_b = max(  # fix72
            float(sess.get("current_balance", 0.0) or 0.0),
            float(sess.get("cur_bal", 0.0) or 0.0))
        if target_mode == "total":  # fix72
            target_goal = float(sess.get("target_goal") or 0.0)
            target_profit = round(target_goal - cur_b, 2)
        else:  # fix72
            target_goal = round(cur_b + target_profit, 2) if cur_b > 0 else 0.0
        if target_profit <= 0 or target_goal <= cur_b:  # fix72
            bot.answer_callback_query(
                call.id, "আগে balance-এর বেশি TARGET সেট করুন!", show_alert=True)
            return
        bot.answer_callback_query(call.id, "Starting background automation...")
        assigned_worker = sess.get("assigned_worker")
        total_steps = max(2, min(10, int(sess.get("total_steps") or 5)))  # fix70
        sess["target_profit"] = target_profit  # fix72
        sess["target_goal"] = target_goal  # fix72
        sess["target_mode"] = target_mode  # fix72
        sess["total_steps"] = total_steps  # fix70

        if assigned_worker:
            relay_action_to_worker(assigned_worker, {
                "kind": "START_TRADING",
                "session_id": sid,
                "chat_id": chat_id,
                "target_goal": float(target_goal),
                "target_profit": float(target_profit),  # fix41 overlay sync
                "target_mode": target_mode,  # fix72
                "start_bal": float(cur_b),
                "total_steps": int(sess["total_steps"]),
                "prediction_api_url": PREDICTION_API_URL
            })

        sess["is_trading"] = True
        sess["start_bal"] = cur_b
        sess["target_goal"] = target_goal

        dashboard_caption = (
            f"<b>24/7 AUTOMATION ENGINE ACTIVE</b>\n\n"
            f"Platform: {sess.get('site_name', '')}\n"
            f"Starting Balance: ৳ {float(cur_b):.2f}\n"
            f"Selected Target Balance: ৳ {float(target_goal):.2f}\n"  # fix72
            f"Target Profit Needed: ৳ {float(target_profit):.2f}\n"  # fix72
            f"Selected Steps: {sess['total_steps']}\n\n"  # fix70
            f"Trading automatically in background 24/7.\n"
            f"LIVE STATUS: Old-style consecutive trading চলছে।"  # fix72
        )
        sess["last_dashboard_msg_id"] = call.message.message_id or sess.get("last_dashboard_msg_id")
        if not _fix30_edit_photo_dashboard(chat_id, sess, dashboard_caption, get_trading_control_keyboard(sid)):
            m2 = bot.send_message(chat_id, dashboard_caption, reply_markup=get_trading_control_keyboard(sid))
            sess["last_dashboard_msg_id"] = m2.message_id
        # fix85 START_TRADING overwrite হবে না; monitor নিজে telemetry পাঠাবে

    elif action == "shot" and sid in active_sessions:
        sess = active_sessions[sid]
        sess["last_dashboard_msg_id"] = call.message.message_id
        bot.answer_callback_query(call.id, "Fetching live telemetry...")
        assigned_worker = sess.get("assigned_worker")
        if assigned_worker:
            relay_action_to_worker(assigned_worker, {
                "kind": "REQUEST_TELEMETRY",
                "session_id": sid,
                "chat_id": chat_id
            })

    # ==========================================================================
    # ULTRA-FAST BALANCE CHECK WITH DETAILED POPUP ALERT (AS SEEN IN VIDEO)
    # ==========================================================================
    elif action == "bal" and sid in active_sessions:
        sess = active_sessions[sid]

        # Ask worker for FRESH balance BEFORE showing popup
        assigned_worker = sess.get("assigned_worker")
        if assigned_worker:
            relay_action_to_worker(assigned_worker, {
                "kind": "REQUEST_BALANCE",
                "session_id": sid,
                "chat_id": chat_id
            })

        fast_bal = sess.get("current_balance") or sess.get("cur_bal", 0.0)
        fast_step = sess.get("current_step", 1)
        fast_tot_steps = sess.get("total_steps", 5)
        fast_wins = sess.get("wins", 0)
        fast_losses = sess.get("losses", 0)

        instant_alert_text = (
            f"MXMOINFF_AI_ATO_BET\n\n"
            f"Live Balance: {format_bdt_balance(fast_bal)}\n"
            f"• Round Step: Step {fast_step}/{fast_tot_steps}\n"
            f"• Total Wins: {fast_wins} | Losses: {fast_losses}"
        )

        bot.answer_callback_query(call.id, instant_alert_text, show_alert=True)

    elif action == "stats" and sid in active_sessions:
        sess = active_sessions[sid]
        bot.answer_callback_query(call.id, "Fetching live stats...")
        assigned_worker = sess.get("assigned_worker")
        if assigned_worker:
            relay_action_to_worker(assigned_worker, {
                "kind": "REQUEST_STATS",
                "session_id": sid,
                "chat_id": chat_id
            })
        else:
            cur_b = sess.get("current_balance", 0.0)
            bot.send_message(chat_id, f"<b>﴾ ֎ {to_vip_text('LIVE STATS REPORT')} ֎ ﴿</b>\n\nBalance: <code>{format_bdt_balance(cur_b)}</code>\nStatus: <b>STANDBY</b>")

    elif action == "stop" and sid in active_sessions:
        sess = active_sessions[sid]
        sess["last_dashboard_msg_id"] = call.message.message_id
        assigned_worker = sess.get("assigned_worker")
        if assigned_worker:
            relay_action_to_worker(assigned_worker, {
                "kind": "STOP_TRADING",
                "session_id": sid,
                "chat_id": chat_id
            })
        sess["is_trading"] = False
        bot.answer_callback_query(call.id, "Trading paused cleanly", show_alert=True)
        stop_caption = (
            f"<b>﴾ ֎ {to_vip_text('TRADING PAUSED')} ֎ ﴿</b>\n\n"
            f"Platform: <b>{sess.get('site_name', '')}</b>\n"
            f"Automation paused cleanly. Send /start to resume or reconfigure."
        )
        try:
            bot.edit_message_text(stop_caption, chat_id=chat_id, message_id=call.message.message_id)
        except Exception:
            bot.send_message(chat_id, stop_caption)

    elif action == "cancel":
        target_sid = sid or user_sessions.get(chat_id, {}).get("active_sid")
        if target_sid and target_sid in active_sessions:
            assigned_worker = active_sessions[target_sid].get("assigned_worker")
            if assigned_worker:
                relay_action_to_worker(assigned_worker, {
                    "kind": "CANCEL_SESSION",
                    "session_id": target_sid,
                    "chat_id": chat_id
                })
            active_sessions.pop(target_sid, None)

        bot.answer_callback_query(call.id, "Session terminated cleanly")
        safe_delete_message(chat_id, call.message.message_id)
        bot.send_message(
            chat_id,
            f"<b>﴾ ✖ {to_vip_text('SESSION CANCELED')} ✖ ﴿</b>\n\n"
            f"Worker slot freed immediately.\n"
            f"Send /start to begin a new session."
        )

# ==============================================================================
# USER TEXT INPUT HANDLER
# ==============================================================================
def _fix54_normalize_phone(value):
    # fix54 ভুল/অসম্পূর্ণ নম্বর Worker login-এ যাবে না
    digits = "".join(ch for ch in str(value or "") if ch.isdigit())
    if digits.startswith("880") and len(digits) == 13:
        digits = digits[3:]
    if len(digits) == 11 and digits.startswith("01"):
        digits = digits[1:]
    if len(digits) == 10 and digits.startswith("1"):
        return digits
    return None


@bot.message_handler(func=lambda msg: True)
def handle_user_text(message):
    chat_id = message.chat.id
    text = message.text.strip()
    _fix51_register_from_user(chat_id, getattr(message, "from_user", None))
    u = user_sessions.get(chat_id, {})
    if _fix51_is_blocked(chat_id):
        bot.send_message(chat_id, "তোমার bot access admin বন্ধ করেছে।")
        return
    if _panel_is_blocked(chat_id):  # fix103 web Admin Panel block
        bot.send_message(chat_id, "তোমার bot access admin বন্ধ করেছে।")
        return

    if str(u.get("input_mode") or "").startswith("WAITING_ADMIN_"):
        mode = u.get("input_mode")
        safe_delete_message(chat_id, message.message_id)
        u["input_mode"] = None
        if not is_admin(chat_id):
            bot.send_message(chat_id, "Access denied.")
            return
        if mode == "WAITING_ADMIN_MESSAGE_USER":
            target_id = u.pop("admin_message_target", None)
            if not target_id:
                bot.send_message(chat_id, "Message target পাওয়া যায়নি।")
                return
            try:
                bot.send_message(
                    int(target_id),
                    f"<b>Admin Message:</b>\n{_fix48_escape(text)}")
                print("[MANAGER] fix51 admin message sent", flush=True)
                bot.send_message(
                    chat_id, f"Message user {target_id}-কে পাঠানো হয়েছে।",
                    reply_markup=get_admin_dashboard_keyboard())
            except Exception:
                bot.send_message(
                    chat_id,
                    "Message পাঠানো যায়নি। User হয়তো bot block করেছে।",
                    reply_markup=get_admin_dashboard_keyboard())
            return
        if mode == "WAITING_ADMIN_BROADCAST":
            users = _fix51_get_bot_users()
            sent = 0
            failed = 0
            for record in users.values():
                if record.get("blocked"):
                    continue
                try:
                    bot.send_message(
                        int(record["chat_id"]),
                        f"<b>Admin Message:</b>\n{_fix48_escape(text)}")
                    sent += 1
                except Exception:
                    failed += 1
            print(
                f"[MANAGER] fix51 broadcast sent={sent} failed={failed}",
                flush=True)
            bot.send_message(
                chat_id,
                f"Broadcast পাঠানো হয়েছে: {sent} user, failed: {failed}",
                reply_markup=get_admin_dashboard_keyboard())
            return
        ok, result_text = _fix48_apply_admin_input(mode, text, chat_id)
        print(f"[MANAGER] fix48 admin input mode={mode} ok={ok}", flush=True)
        bot.send_message(
            chat_id, _fix48_escape(result_text),
            reply_markup=get_admin_dashboard_keyboard())
        return

    _active_sess = active_sessions.get(u.get("active_sid"), {})
    _direct_passkey = (
        text.startswith("KEY-")
        and not u.get("input_mode")
        and not _active_sess.get("input_mode")
    )
    if u.get("input_mode") == "WAITING_PASSKEY" or _direct_passkey:
        safe_delete_message(chat_id, message.message_id)
        if u.get("passkey_prompt_id"):
            safe_delete_message(chat_id, u["passkey_prompt_id"])
            u["passkey_prompt_id"] = None
        if is_admin(chat_id):
            u["input_mode"] = None
            bot.send_message(
                chat_id,
                "তুমি admin, তোমার passkey লাগবে না। এই passkey অন্য user-কে দাও।")
            return
        if _fix49_activate_passkey(chat_id, text):
            bot.send_message(
                chat_id,
                f"<b>﴾ ֎ {to_vip_text('PASSKEY ACTIVATED')} ֎ ﴿</b>\n\nYour session is authorized. Select a platform to proceed:",
                reply_markup=get_two_platform_keyboard()
            )
        else:
            u["input_mode"] = "WAITING_PASSKEY"
            pm = bot.send_message(
                chat_id,
                f"<b>﴾ ✖ {to_vip_text('INVALID OR EXPIRED PASSKEY')} ✖ ﴿</b>\nPlease re-enter a valid passkey:"
            )
            u["passkey_prompt_id"] = pm.message_id
        return

    if u.get("input_mode") == "WAITING_REVOKE_KEY" and is_admin(chat_id):
        safe_delete_message(chat_id, message.message_id)
        u["input_mode"] = None
        revoke_passkey(text)
        bot.send_message(chat_id, f"<b>﴾ ✖ {to_vip_text('PASSKEY REVOKED')} ✖ ﴿</b>\nKey <code>{text}</code> has been deleted.")
        return

    sid = u.get("active_sid")
    if not sid or sid not in active_sessions:
        return

    sess = active_sessions[sid]
    input_mode = sess.get("input_mode")

    safe_delete_message(chat_id, message.message_id)
    if sess.get("temp_prompt_id"):
        safe_delete_message(chat_id, sess["temp_prompt_id"])
        sess["temp_prompt_id"] = None

    if input_mode == "WAITING_PHONE":
        normalized_phone = _fix54_normalize_phone(text)
        if not normalized_phone:
            sess["input_mode"] = "WAITING_PHONE"
            prompt_m = bot.send_message(
                chat_id,
                "<b>নম্বরটা ঠিক হয়নি।</b>\n"
                "পুরো registered number আবার দাও:\n"
                "<code>01XXXXXXXXX</code> অথবা <code>1XXXXXXXXX</code>")
            sess["temp_prompt_id"] = prompt_m.message_id
            return
        sess["phone"] = normalized_phone
        sess["input_mode"] = None

        if sess.get("cred_card_msg_id"):
            try:
                masked = text[:3] + "****" + text[-3:] if len(text) >= 6 else text
                updated_card_text = (
                    f"<b>﴾ ֎ {to_vip_text('ACCOUNT LOGIN')} ֎ ﴿</b>\n\n"
                    f"Platform: <b>{sess.get('site_name', '')}</b>\n"
                    f"Number: <code>{masked}</code> (Recorded)\n\n"
                    f"Now click <b>{to_vip_text('PASSWORD')}</b> to enter your login password:"
                )
                bot.edit_message_text(
                    updated_card_text,
                    chat_id=chat_id,
                    message_id=sess["cred_card_msg_id"],
                    reply_markup=get_credentials_keyboard(sid)
                )
            except Exception:
                pass

    elif input_mode == "WAITING_PASS":
        sess["password"] = text
        sess["input_mode"] = None

        cred_msg_id = sess.get("cred_card_msg_id")

        prog_bar = format_progress_bar(20)
        connecting_text = (
            f"<b>﴾ ֎ {to_vip_text('WINGO 30S')} ֎ ﴿</b>\n\n"
            f"<b>⬩➤ {to_vip_text('CONNECTING ENGINE')}</b>\n"
            f"Platform: <b>{sess.get('site_name', '')}</b>\n"
            f"Status: <i>Dispatching session to fastest worker node...</i>\n\n"
            f"<b>{prog_bar}</b>"
        )
        if cred_msg_id:
            try:
                bot.edit_message_text(connecting_text, chat_id=chat_id, message_id=cred_msg_id, reply_markup=get_cancel_only_keyboard(sid))
                sess["last_dashboard_msg_id"] = cred_msg_id
            except Exception:
                anim_msg = bot.send_message(chat_id, connecting_text, reply_markup=get_cancel_only_keyboard(sid))
                sess["last_dashboard_msg_id"] = anim_msg.message_id
        else:
            anim_msg = bot.send_message(chat_id, connecting_text, reply_markup=get_cancel_only_keyboard(sid))
            sess["last_dashboard_msg_id"] = anim_msg.message_id

        target_worker = find_best_worker()
        if not target_worker:
            bot.edit_message_text(
                f"<b>﴾ ✖ {to_vip_text('NO WORKERS AVAILABLE')} ✖ ﴿</b>\n\n"
                f"No active worker nodes found in cluster. Please ensure at least one <code>worker.py</code> instance is running.",
                chat_id=chat_id,
                message_id=sess["last_dashboard_msg_id"]
            )
            return

        sess["assigned_worker"] = target_worker

        # CRITICAL: Purge any stale user_tasks cache before new login
        try:
            firebase_sync_http(f"user_tasks/{chat_id}/{sid}", "DELETE")
            logger.info(f"Purged stale task cache for {sid}")
        except Exception:
            pass

        firebase_sync_http(f"sessions/{sid}", "PUT", {
            "node_id": target_worker,
            "chat_id": chat_id,
            "site_name": sess["site_name"],
            "login_url": sess["login_url"],
            "wingo_url": sess["wingo_url"],
            "phone_masked": _fix48_mask_phone(sess["phone"]),
            "assigned_at": time.time()
        })

        task_payload = {
            "type": "LOGIN_AND_PREPARE",
            "chat_id": chat_id,
            "session_id": sid,
            "site_name": sess["site_name"],
            "login_url": sess["login_url"],
            "wingo_url": sess["wingo_url"],
            "phone": sess["phone"],
            "password": sess["password"],
            "anim_msg_id": sess["last_dashboard_msg_id"],
            "dispatched_at": time.time()
        }
        dispatch_task_to_worker(target_worker, task_payload)

    elif input_mode == "WAITING_TARGET":
        try:
            val = float(text)  # fix72
            if val <= 0: raise ValueError()
            cur_bal = max(  # fix72
                float(sess.get("current_balance") or 0.0),
                float(sess.get("cur_bal") or 0.0))
            if cur_bal <= 0:  # fix72
                raise ValueError("balance not ready")
            if cur_bal > 0 and val > cur_bal:  # fix72
                target_mode = "total"
                target_goal = round(val, 2)
                target_profit = round(target_goal - cur_bal, 2)
            else:  # fix72
                target_mode = "profit"
                target_profit = round(val, 2)
                target_goal = round(cur_bal + target_profit, 2)
            sess["target_mode"] = target_mode  # fix72
            sess["target_goal"] = target_goal  # fix72
            sess["target_profit"] = target_profit  # fix72
            sess["input_mode"] = None
            if sess.get("assigned_worker"):
                relay_action_to_worker(sess["assigned_worker"], {
                    "kind": "UPDATE_CONFIG", "session_id": sid, "chat_id": chat_id,
                    "target_goal": float(target_goal),  # fix72
                    "target_profit": float(target_profit),  # fix72
                    "target_mode": target_mode,  # fix72
                    "total_steps": int(sess.get("total_steps") or 5),
                    "start_bal": float(cur_bal)})

            config_caption = (
                f"<b>WINGO 30S MARKET ACTIVE</b>\n\n"
                f"Platform: {sess.get('site_name', '')}\n"
                f"Live Balance: ৳ {float(cur_bal):.2f}\n"
                f"Selected Target Balance: ৳ {float(target_goal):.2f}\n"  # fix72
                f"Target Profit Needed: ৳ {float(target_profit):.2f}\n"  # fix72
                f"Selected Steps: {int(sess.get('total_steps') or 5)}\n\n"  # fix70
                f"প্যারামিটার সেট হয়েছে। ট্রেডিং চালু করতে START চাপুন:"
            )

            # fix32: TARGET/STEPS দিলেও একই Wingo photo থাকবে।
            if not _fix30_edit_photo_dashboard(chat_id, sess, config_caption, get_setup_param_keyboard(sid)):
                m = bot.send_message(chat_id, config_caption, reply_markup=get_setup_param_keyboard(sid))
                sess["last_dashboard_msg_id"] = m.message_id
        except ValueError:
            p_msg = bot.send_message(chat_id, "Please enter a valid TARGET (e.g. 1000 total or 10 profit):")  # fix72
            sess["temp_prompt_id"] = p_msg.message_id

    elif input_mode == "WAITING_STEPS":
        try:
            steps_val = int(text)
            if steps_val < 2 or steps_val > 10: raise ValueError()  # fix66 raise ValueError()  # fix65 raise ValueError()
            sess["total_steps"] = steps_val
            sess["input_mode"] = None
            if sess.get("assigned_worker"):
                relay_action_to_worker(sess["assigned_worker"], {
                    "kind": "UPDATE_CONFIG", "session_id": sid, "chat_id": chat_id,
                    "target_goal": float(sess.get("target_goal") or 0),  # fix72
                    "target_profit": float(sess.get("target_profit") or 0),
                    "target_mode": str(sess.get("target_mode") or "profit"),  # fix72
                    "total_steps": int(steps_val),
                    "start_bal": float(sess.get("current_balance") or 0)})

            cur_bal = sess.get("current_balance", 0.0)
            config_caption = (
                f"<b>WINGO 30S MARKET ACTIVE</b>\n\n"
                f"Platform: {sess.get('site_name', '')}\n"
                f"Live Balance: ৳ {float(cur_bal):.2f}\n"
                f"Selected Target Balance: ৳ {float(sess.get('target_goal') or 0):.2f}\n"  # fix72
                f"Target Profit Needed: ৳ {float(sess.get('target_profit') or 0):.2f}\n"  # fix72
                f"Selected Steps: {steps_val}\n\n"  # fix70
                f"প্যারামিটার সেট হয়েছে। ট্রেডিং চালু করতে START চাপুন:"
            )

            # fix32: TARGET/STEPS দিলেও একই Wingo photo থাকবে।
            if not _fix30_edit_photo_dashboard(chat_id, sess, config_caption, get_setup_param_keyboard(sid)):
                m = bot.send_message(chat_id, config_caption, reply_markup=get_setup_param_keyboard(sid))
                sess["last_dashboard_msg_id"] = m.message_id
        except ValueError:
            p_msg = bot.send_message(chat_id, "Please enter a valid integer for steps (e.g. 3, 5):")
            sess["temp_prompt_id"] = p_msg.message_id

# ==============================================================================
# ENTRY POINT (ROBUST 24/7 RECONNECTING POLLING LOOP)
# ==============================================================================
if __name__ == "__main__":
    print(f"[*] {to_vip_text('MXMOINFF_AI_ATO_BET MANAGER ACTIVE')} [{NODE_ID}]...")
    try:
        bot.remove_webhook(drop_pending_updates=True)
    except Exception:
        pass

    while True:
        try:
            bot.polling(non_stop=True, interval=1, timeout=20)
        except ApiTelegramException as ex:
            if ex.error_code == 409:
                print(f"[!] 409 Conflict: Another instance is polling. Waiting 3s to take over...")
                try:
                    bot.remove_webhook(drop_pending_updates=True)
                except Exception:
                    pass
                time.sleep(3)
            else:
                print(f"[!] Telegram API error {ex.error_code}: {ex.description}. Retrying in 5s...")
                time.sleep(5)
        except Exception as e:
            print(f"[!] Polling loop exception: {e}. Retrying in 5s...")
            time.sleep(5)

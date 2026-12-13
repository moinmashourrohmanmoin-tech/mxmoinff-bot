# =============================================================================
# MXMOINFF_AI_ATO_BET - ULTRA RESILIENT DYNAMIC WORKER NODE (512MB RAM ENGINE)
# ==============================================================================
# Architecture & Capabilities:
# - Advanced Compound Martingale Step Engine (100% Ported from HTML Calculator)
# - Immutable / Session-Locked Step Progression (Guaranteed 7/10/N Full Cycles)
# - Direct Market History Outcome Verifier (Strict BIG/SMALL Outcome Matcher)
# - High-Speed Micro-Cached Real-time Balance & Step Telemetry Engine
# - Pure Python-Driven API Prediction & Round Synchronizer (No Client-side Fetch)
# - Dynamic Bidirectional Trade Dispatcher (Full Support for both BIG & SMALL)
# - Anti-Double-Bet Period Locking Guard with Bangladesh Standard Time (BST/UTC+6)
# - Strict Single-Core Firefox Process Clamping (<160MB RAM Target Footprint)
# - Linux Malloc Arena Hardening to eradicate fragmentation on Cloud Containers
# - Non-Destructive Martingale Math Engine with Uninterrupted 24/7 Cycle Loops
# - Live API History Win/Loss Verification with Multi-Layer DOM & Balance Fallback
# - Smart State-Diff Telemetry Engine (Prevents Telegram UI Disappearance/FloodWait)
# - Aggressive Zombie Subprocess Sweeper & Active Kernel-Level Memory Cleaner
# ==============================================================================

import os
import sys
if sys.platform.startswith('android'): sys.platform = 'linux'

# Ensure python_libs directory is in sys.path
libs_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "python_libs"))
if not os.path.exists(libs_dir):
    libs_dir = "/app/applet/python_libs"
if os.path.exists(libs_dir) and libs_dir not in sys.path:
    sys.path.insert(0, libs_dir)

# ০.৫ জিবি র‍্যামে কার্নেল মেমরি ফ্র্যাগমেন্টেশন ও মাল্টি-প্রসেস মেমরি লিক বন্ধকরণ
os.environ["MALLOC_ARENA_MAX"] = "1"
os.environ["MOZ_FORCE_DISABLE_E10S"] = "1"
os.environ["MOZ_HEADLESS"] = "1"
os.environ["PYTHONUNBUFFERED"] = "1"

import html
import re
import subprocess
import time


import threading
import shutil
import json
import hashlib
import base64
import io
import random
import socket
import gc
import urllib.request
import urllib.error
import uuid
import logging
import signal
import math
from datetime import datetime, timezone, timedelta

# ==============================================================================
# BANGLADESH STANDARD TIME (BST / UTC+6) TIMEZONE CONFIGURATION
# ==============================================================================
BST_TZ = timezone(timedelta(hours=6))

def bst_now():
    """Returns current Bangladesh Standard Time."""
    return datetime.now(BST_TZ)

def bst_time_converter(*args):
    """Custom logging timestamp converter for BST."""
    return bst_now().timetuple()

logging.Formatter.converter = bst_time_converter

logging.basicConfig(
    level=logging.INFO,
    format='[%(asctime)s BST] [WORKER] [%(levelname)s] %(message)s',
    datefmt='%Y-%m-%d %H:%M:%S'
)
logger = logging.getLogger("WORKER_NODE")

# ==============================================================================
# AUTOMATIC DEPENDENCY BOOTSTRAPPER
# ==============================================================================
def ensure_dependencies():
    packages = [
        ("selenium", "selenium"),
        ("psutil", "psutil"),
        ("requests", "requests"),
        ("urllib3", "urllib3")
    ]
    for pkg_name, import_name in packages:
        try:
            __import__(import_name)
        except ImportError:
            logger.warning(f"Required package '{pkg_name}' missing.")

ensure_dependencies()

from selenium import webdriver
from seleniumbase import Driver
from selenium.webdriver.firefox.options import Options as FirefoxOptions
from selenium.webdriver.firefox.service import Service as FirefoxService
from selenium.webdriver.common.by import By  # fix40: By import ছিল না, UI route NameError-এ থামত
import psutil

# ==============================================================================
# UNICODE TYPOGRAPHY & VIP STYLING
# ==============================================================================
VIP_ALPHA_MAP = {
    c: v for c, v in zip("ABCDEFGHIJKLMNOPQRSTUVWXYZ", "𝐀𝐁𝐂𝐃𝐄𝐅𝐆𝐇𝐈𝐉𝐊𝐋𝐌𝐍𝐎𝐏𝐐𝐑𝐒𝐓𝐔𝐕𝐖𝐗𝐘𝐙")
}
BOLD_DIGIT_MAP = {d: v for d, v in zip("0123456789", "𝟎𝟏𝟐𝟑𝟒𝟓𝟔𝟕𝟖𝟗")}
SUBSCRIPT_DIGIT_MAP = {d: v for d, v in zip("0123456789", "₀₁₂₃₄₅₆₇₈₉")}

def to_vip_text(text: str) -> str:
    return "".join(VIP_ALPHA_MAP.get(c.upper(), c) if c.isalpha() else c for c in str(text))

def to_bold_digits(val) -> str:
    return "".join(BOLD_DIGIT_MAP.get(d, d) for d in str(val))

def to_subscript_digits(val) -> str:
    return "".join(SUBSCRIPT_DIGIT_MAP.get(d, d) for d in str(val))

# ==============================================================================
# GLOBAL RUNTIME CONFIGURATION (NEW API REPLACED & OLD PRESERVED)
# ==============================================================================
FIREBASE_RTDB_URL = os.environ.get("FIREBASE_RTDB_URL", "https://mxmoi-7c3c4-default-rtdb.firebaseio.com")
# fix103 web Admin Panel sync (env-only; secret code/chat-এ নয়)
ADMIN_PANEL_URL = os.environ.get("ADMIN_PANEL_URL", "https://mxmoinff-ai-wingo-30s-1.ai.studio").strip().rstrip("/")
BOT_SYNC_SECRET = os.environ.get("BOT_SYNC_SECRET", "").strip()

# --- নতুন সুপার-স্মুথ প্রেডিকশন এপিআই (সক্রিয়) ---
# fix75 preserved inactive: https://dark-killer-wingo-30s-signal-engine.ai.studio/top.json
PREDICTION_API_URL = os.environ.get("PREDICTION_API_URL", "https://wingo30-ato.ai.studio/apipid.json")  # fix75 worker active apipid

HEADLESS_MODE = os.environ.get("HEADLESS", "true").lower() == "true"

custom_arg = sys.argv[1].strip() if len(sys.argv) > 1 else ""
if custom_arg:
    if custom_arg.isdigit():
        WORKER_ALIAS = f"W-{int(custom_arg):02d}"
    else:
        WORKER_ALIAS = custom_arg.upper()
    NODE_ID = f"worker_{WORKER_ALIAS}_{uuid.uuid4().hex[:4]}"
else:
    WORKER_ALIAS = f"W-{uuid.uuid4().hex[:4].upper()}"
    NODE_ID = f"worker_{WORKER_ALIAS}_{os.getpid()}"

cached_latency = 45.0

PROFILES_BASE_DIR = os.path.expanduser("~/.ff_bot_profiles")
os.makedirs(PROFILES_BASE_DIR, exist_ok=True)

active_sessions = {}
WORKER_ACTIVE = True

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
# ADVANCED COMPOUND MARTINGALE ENGINE (100% PORTED FROM HTML STEP CALCULATOR)
# ==============================================================================
def _fix59_small_balance_plan(balance, steps, target_goal=0, step=1):
    """fix76: Step Maker allocation। Total Capital পুরোটা doubling
    weights-এ ভাগ হয়; target শুধু AUTO STOP-এর জন্য।"""
    balance = float(balance)
    steps = max(2, min(10, int(steps)))
    step = max(1, int(step or 1))
    if balance < 2:  # fix88 2 taka theke plan
        return []
    # fix105 recovery-positive plan: every win recovers prior losses + profit;
    # reserve stays unused instead of risking the whole balance.
    import math as _math
    budget = int(balance)
    best = []
    for first in range(max(1, budget // 2), 0, -1):
        plan = [first]; total = first
        for _ in range(steps - 1):
            stake = max(1, _math.ceil((total + 0.5) / 0.96))
            plan.append(stake); total += stake
        if total <= budget:
            best = plan; break
    if best:
        return best
    # fix105 fallback: recovery plan balance-এ না ধরলে আগের doubling plan
    weights = [2 ** i for i in range(steps)]
    unit = balance / sum(weights)
    plan = [max(1, int(round(w * unit))) for w in weights]
    while sum(plan) > budget and max(plan) > 1:
        plan[plan.index(max(plan))] -= 1
    while sum(plan) < budget:
        plan[-1] += 1
    return plan

def _fix71_min_required(steps):  # fix71
    steps = max(2, min(10, int(steps)))
    weights = [1]
    previous_total = 1
    for _ in range(steps - 1):
        stake = int(previous_total / 0.96) + 1
        weights.append(stake)
        previous_total += stake
    return sum(weights)  # fix71


def _fix71_max_steps(balance):  # fix71
    balance = float(balance)
    possible = 0
    for steps in range(2, 11):
        if balance >= 2 and _fix71_min_required(steps) <= balance:  # fix88
            possible = steps
    return possible  # fix71


def _fix71_cycle_profits(plan):  # fix71
    profits = []
    previous_total = 0
    for stake in plan or []:
        profits.append(round(float(stake) * 0.96 - previous_total, 2))
        previous_total += float(stake)
    return profits  # fix71


def calculate_html_martingale_steps(balance: float, steps_count: int, target_goal=0, step=1) -> dict:  # fix72
    bal = max(1.0, float(balance))
    count = max(2, min(10, int(steps_count)))
    _fix59_plan = _fix59_small_balance_plan(  # fix72
        bal, count, target_goal=target_goal, step=step)
    if _fix59_plan is not None:
        float_steps = [float(value) for value in _fix59_plan]
        int_steps = list(_fix59_plan)
        step_details = []
        for idx, (f_amt, i_amt) in enumerate(zip(float_steps, int_steps)):
            step_details.append({
                "step": idx + 1,
                "calculated_amount": f_amt,
                "stake": i_amt,
                "formatted": f"Step {idx + 1}: ৳{f_amt:.2f} (Bet: ৳{i_amt})"
            })
        return {
            "float_steps": float_steps,
            "int_steps": int_steps,
            "step_details": step_details,
            "step_summary_text": " | ".join(
                [f"S{s['step']}: ৳{s['stake']}" for s in step_details]),
            "total_allocated": round(sum(float_steps), 2),
            "total_stake": sum(int_steps)
        }
    
    sum_powers = math.pow(2, count) - 1
    # fix58 safe reserve plan: এক cycle-এ balance-এর সর্বোচ্চ 1% ঝুঁকি।
    cycle_budget = bal * 0.01
    first_step = cycle_budget / sum_powers
    
    float_steps = []
    running_total = 0.0
    for i in range(count):
        step_val = round(first_step * math.pow(2, i), 2)
        float_steps.append(step_val)
        running_total += step_val
        
    rounding_error = round((cycle_budget - running_total), 2)
    float_steps[-1] = round(float_steps[-1] + rounding_error, 2)
    
    # fix56: selected steps-এর জন্য balance যথেষ্ট না হলে bet নয়।
    if first_step < 0.5:
        int_steps = []
    else:
        int_steps = [max(1, int(round(s))) for s in float_steps]
    if int_steps and sum(int_steps) > cycle_budget:
        int_steps = []  # fix58 rounding-এও 1% budget পার হবে না
    
    # fix22: মোট stake কখনোই balance-এর বেশি হবে না।
    # আগের rounding-এ 18.68 balance-এ plan হতো 3+5+11=19।
    _fix22_max_total = int(bal // 1)
    if sum(int_steps) > _fix22_max_total:
        int_steps[-1] = max(1, _fix22_max_total - sum(int_steps[:-1]))
        
    step_details = []
    for idx, (f_amt, i_amt) in enumerate(zip(float_steps, int_steps)):
        step_details.append({
            "step": idx + 1,
            "calculated_amount": f_amt,
            "stake": i_amt,
            "formatted": f"Step {idx + 1}: ৳{f_amt:.2f} (Bet: ৳{i_amt})"
        })
        
    step_summary_text = " | ".join([f"S{s['step']}: ৳{s['stake']}" for s in step_details])
    
    return {
        "float_steps": float_steps,
        "int_steps": int_steps,
        "step_details": step_details,
        "step_summary_text": step_summary_text,
        "total_allocated": round(sum(float_steps), 2),
        "total_stake": sum(int_steps)
    }


def _fix56_stop_reason(start_balance, current_balance, cycle_bust=False,
                       plan=None, pending_bet=False):
    """fix72: সব selected step loss হলে AUTO STOP; cycle মাঝে low-balance stop নয়।"""
    if cycle_bust and not pending_bet:
        return "STOP_CYCLE_BUST"  # fix69
    if plan is not None and not plan:
        return "STOP_LOW_BALANCE"
    try:
        current = float(current_balance or 0)
    except Exception:
        return None
    if current < 1 and not pending_bet:  # fix72
        return "STOP_LOW_BALANCE"
    return None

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
def _panel_mask_phone(phone):
    text = str(phone or "").strip()
    if not text or text == "N/A":
        return "N/A"
    if "*" in text:
        return text
    if len(text) >= 6:
        return text[:3] + "****" + text[-3:]
    return "****"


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
        print(f"[WORKER] fix103 panel sync fail-open path={path} err={type(ex).__name__}",
              flush=True)
        return None


def _panel_control(chat_id, session_id=None):
    """GET /api/bot/control; unreachable হলে {} (fail-open, blocked নয়)।"""
    path = f"/api/bot/control?chatId={chat_id}"
    if session_id:
        path += f"&sessionId={session_id}"
    data = _panel_sync_http(path, "GET")
    return data if isinstance(data, dict) else {}


def _panel_session_payload(chat_id, sid, sess, site_name, state=None):
    """LIVE SESSION DETAILS payload; accountMasked ছাড়া নম্বর/password নয়।"""
    sess = sess or {}
    state = state or {}
    def _num(*values, default=0.0):
        for value in values:
            try:
                if value is not None:
                    return float(value)
            except (TypeError, ValueError):
                pass
        return default
    return {
        "sessionId": str(sid or ""),
        "chatId": chat_id,
        "telegramId": sess.get("telegram_id") or chat_id,
        "name": sess.get("name") or "",
        "username": sess.get("username") or "",
        "platform": site_name or sess.get("site_name") or "",
        "status": "TRADING" if sess.get("is_trading") else "ONLINE",
        "accountMasked": _panel_mask_phone(sess.get("phone")),
        "balance": _num(sess.get("current_balance"), sess.get("cur_bal")),
        "targetProfit": _num(sess.get("target_profit")),
        "currentStep": int(state.get("step_idx", 0) or 0) + 1,
        "totalSteps": int(_num(sess.get("total_steps"), default=5) or 5),
        "wins": int(_num(state.get("wins"), sess.get("wins"))),
        "losses": int(_num(state.get("losses"), sess.get("losses"))),
        "worker": NODE_ID,
        "startedAt": sess.get("created_at") or time.time(),
        "lastActiveAt": time.time(),
        "online": True,
    }


def _panel_post_session(chat_id, sid, sess, site_name, state=None):
    return _panel_sync_http(
        "/api/bot/session", "POST",
        _panel_session_payload(chat_id, sid, sess, site_name, state))

def measure_network_latency(url: str, timeout: float = 3.0) -> float:
    try:
        start_ts = time.time()
        req = urllib.request.Request(
            url,
            headers={"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"}
        )
        with urllib.request.urlopen(req, timeout=timeout) as response:
            response.read(128)
        return round((time.time() - start_ts) * 1000, 2)
    except Exception:
        return 9999.0

def emit_event_to_manager(event_type: str, data: dict):
    payload = {
        "type": event_type,
        "worker_id": NODE_ID,
        "timestamp": time.time(),
        "time_bst": bst_now().strftime("%Y-%m-%d %H:%M:%S BST"),
        **data
    }
    # fix47 critical event retry + stage log; screenshot content log হবে না
    _critical = event_type in {
        "LOGIN_SUCCESS", "LOGIN_FAILED", "WINGO_READY",
        "TARGET_ACHIEVED", "ACCOUNT_LOGGED_OUT", "STOP_LOSS", "LIVE_TELEMETRY",  # fix80
    }
    _key = uuid.uuid4().hex[:10]
    _attempts = 3 if _critical else 1
    _shot_len = len(str(data.get("screenshot_b64") or ""))
    for _attempt in range(1, _attempts + 1):
        _res = firebase_sync_http(
            f"manager_events/{_key}", "PUT", payload,
            timeout=10.0 if _critical else 3.5)
        if _res is not None:
            if _critical:
                print(
                    f"[WORKER] fix47 event sent type={event_type} "
                    f"attempt={_attempt} shot_len={_shot_len}",
                    flush=True)
            return True
        if _attempt < _attempts:
            time.sleep(1.0)
    if _critical:
        print(
            f"[WORKER] fix47 event FAILED type={event_type} "
            f"attempts={_attempts} shot_len={_shot_len}",
            flush=True)
    return False

# ==============================================================================
# PURE PYTHON PREDICTION ENGINE
# ==============================================================================
# --- fix17: Tigro API betting (Token + MD5 signature) ---
LOTTERY_API_BASE = "https://h5.ar-lottery06.com/api"

_FIX20_TOKEN = {'value': ''}

def _fix20_capture_token(headers):
    """API response header-এর নতুন Authorization token ধরে রাখা।"""
    try:
        auth = headers.get('Authorization') or headers.get('authorization') or ''
        tok = auth.replace('Bearer ', '').strip()
        if tok:
            _FIX20_TOKEN['value'] = tok
    except Exception:
        pass

def _fix20_current_token(fallback=''):
    return _FIX20_TOKEN.get('value') or fallback or ''  # fix77 refreshed token first

def _fix17_sign_params(params):
    clean = {k: v for k, v in params.items() if v is not None and v != ''}
    ordered = {k: clean[k] for k in sorted(clean.keys())}
    js = json.dumps(ordered, separators=(',', ':'))
    return hashlib.md5(js.encode()).hexdigest()

def _fix17_api_get(token, path, params):
    p = dict(params)
    p['random'] = random.randint(100000000000, 999999999999)
    p['signature'] = _fix17_sign_params(p)
    p['timestamp'] = int(time.time())
    qs = '&'.join(f"{k}={v}" for k, v in p.items())
    url = f"{LOTTERY_API_BASE}{path}?{qs}"
    req = urllib.request.Request(url, headers={'Authorization': f'Bearer {token}'})
    try:
        with urllib.request.urlopen(req, timeout=10) as r:
            _fix20_capture_token(r.headers)
            body = r.read().decode('utf-8', 'replace')
            return r.status, json.loads(body) if body else {}
    except urllib.error.HTTPError as e:
        _fix20_capture_token(e.headers)
        try:
            body = e.read().decode('utf-8', 'replace')
            return e.code, json.loads(body) if body else {}
        except Exception:
            return e.code, {}
    except Exception as e:
        return 0, {'error': str(e)}

def _fix17_api_post(token, path, data):
    p = dict(data)
    p['random'] = random.randint(100000000000, 999999999999)
    p['signature'] = _fix17_sign_params(p)
    p['timestamp'] = int(time.time())
    body = json.dumps(p).encode()
    req = urllib.request.Request(
        f"{LOTTERY_API_BASE}{path}", data=body,
        headers={'Authorization': f'Bearer {token}', 'Content-Type': 'application/json'})
    try:
        with urllib.request.urlopen(req, timeout=10) as r:
            _fix20_capture_token(r.headers)
            b = r.read().decode('utf-8', 'replace')
            try:
                return r.status, json.loads(b) if b else {'_http_status': r.status, '_raw_body': ''}
            except Exception:
                return r.status, {'_http_status': r.status, '_raw_body': b[:300]}
    except urllib.error.HTTPError as e:
        _fix20_capture_token(e.headers)
        try:
            b = e.read().decode('utf-8', 'replace')
            try:
                return e.code, json.loads(b) if b else {'_http_status': e.code, '_raw_body': ''}
            except Exception:
                return e.code, {'_http_status': e.code, '_raw_body': b[:300]}
        except Exception:
            return e.code, {'_http_status': e.code, '_raw_body': ''}
    except Exception as e:
        return 0, {'error': str(e)}

def _fix17_fetch_lottery_token(sid):
    """lottery login URL-এ গিয়ে ?Token= JWT নেওয়া। Token value কখনো print/log হয় না।"""
    def _get_token(drv):
        try:
            url = drv.execute_script("return localStorage.getItem('lotteryLoginUrl') || '';")
        except Exception:
            return ''
        if not url:
            return ''
        try:
            drv.get(url)
        except Exception:
            return ''
        tok = ''
        for _ in range(20):  # fix80
            time.sleep(0.5)
            try:
                cur = drv.current_url or ''
                if 'Token=' in cur:
                    tok = drv.execute_script("const u=new URL(window.location.href); return u.searchParams.get('Token') || '';")
                    if tok:
                        break
            except Exception:
                pass
        try:
            drv.get(((active_sessions.get(sid) or {}).get('wingo_url') or 'https://www.tigro999.com/#/saasLottery/WinGo').split('/#/')[0] + '/#/')
        except Exception:
            pass
        return tok or ''
    try:
        tok = safe_tab_execute(sid, _get_token, timeout=40.0)
    except Exception:
        tok = ''
    return tok or ''

def _fix17_api_balance(token):
    """GetBalance (best-effort). Returns float balance or None."""
    try:
        st, res = _fix17_api_get(token, '/Lottery/GetBalance', {'language': 'bn'})
        if st != 200 or not isinstance(res, dict):
            return None
        data = res.get('data') or res
        if not isinstance(data, dict):
            return None
        for k in ('balance', 'availableBalance', 'amount', 'walletBalance', 'totalBalance'):
            v = data.get(k)
            if isinstance(v, (int, float)) and v >= 0:
                return float(v)
        return None
    except Exception:
        return None

def _fix17_place_api_bet(token, issue, side, taps=1):
    """POST /Energy/Boost. Returns (ok, response). BIG->number 5, SMALL->number 0."""
    number = 5 if side == 'BIG' else 0
    st, res = _fix17_api_post(token, '/Energy/Boost', {
        'gameCode': 'WinGo_30S', 'issueNumber': str(issue),
        'number': number, 'taps': int(taps), 'language': 'bn'})
    ok = (st == 200 and isinstance(res, dict) and res.get('code', 0) == 0
          and '_raw_body' not in res)
    return ok, res

def _fix20_place_wingobet(token, issue, side, amount=1):
    """POST /Lottery/WinGoBet. Returns (ok, response)."""
    bet_content = 'BigSmall_Big' if side == 'BIG' else 'BigSmall_Small'
    amt = max(1, int(round(float(amount or 1))))
    st, res = _fix17_api_post(token, '/Lottery/WinGoBet', {
        'gameCode': 'WinGo_30S', 'issueNumber': str(issue),
        'amount': amt, 'betMultiple': 1, 'betContent': bet_content,
        'language': 'bn'})
    ok = (st == 200 and isinstance(res, dict) and res.get('code', 0) == 0
          and '_raw_body' not in res)
    return ok, res


def _fix21_fetch_result_side(issue):
    """আসল draw history থেকে নির্দিষ্ট issue-র BIG/SMALL ফেরত দেয়।"""
    try:
        url = ("https://draw.ar-lottery01.com/WinGo/WinGo_30S/"
               "GetHistoryIssuePage.json?pageSize=20&pageNo=1&typeId=1")
        req = urllib.request.Request(url, headers={
            "User-Agent": "Mozilla/5.0 (Linux; Android 13; Mobile) "
                          "AppleWebKit/537.36",
            "Accept": "application/json, text/plain, */*",
        }, method="GET")
        with urllib.request.urlopen(req, timeout=8) as resp:
            data = json.loads(resp.read().decode("utf-8", "ignore"))

        def _rows(obj):
            if isinstance(obj, list):
                return obj
            if isinstance(obj, dict):
                for key in ("list", "data", "result", "rows", "items"):
                    found = _rows(obj.get(key))
                    if found:
                        return found
                for value in obj.values():
                    found = _rows(value)
                    if found:
                        return found
            return []

        for row in _rows(data):
            if not isinstance(row, dict):
                continue
            row_issue = ""
            for key in ("issueNumber", "issue", "period", "issueNum"):
                if row.get(key) is not None:
                    row_issue = str(row[key]).strip()
                    break
            if row_issue != str(issue).strip():
                continue
            for key in ("number", "num", "openNum", "result", "drawNumber"):
                if row.get(key) is None or str(row[key]).strip() == "":
                    continue
                try:
                    number = int(str(row[key]).strip())
                except Exception:
                    continue
                if 0 <= number <= 9:
                    return "BIG" if number >= 5 else "SMALL"
        return None
    except Exception:
        return None


def _fix21_refresh_api_balance(sess):
    """GetBalance API দিয়ে sess balance refresh করে; ব্যর্থ হলে None।"""
    try:
        token = _fix20_current_token(sess.get("api_token") or "")
        if not token:
            return None
        balance = _fix17_api_balance(token)
        sess["api_token"] = _fix20_current_token(token)
        if balance is None:
            return None
        balance = float(balance)
        sess["cur_bal"] = balance
        sess["current_balance"] = balance
        sess["last_bal_ts"] = time.time()
        return balance
    except Exception:
        return None


def _fix21_sync_stats(sess, state, chat_id, sid, site_name):
    """Wins/Losses/step/balance sess ও Manager-এ sync করে।"""
    if not sess.get("is_trading"):  # fix46 STOP-এর পর telemetry/capture নয়
        return
    try:
        sess["wins"] = int(state.get("wins", 0) or 0)
        sess["losses"] = int(state.get("losses", 0) or 0)
        sess["step_idx"] = int(state.get("step_idx", 0) or 0)
        sess["current_step"] = sess["step_idx"] + 1
        _fix91_bal = _fix21_refresh_api_balance(sess)  # fix91 live caption balance
        balance = float(_fix91_bal if _fix91_bal is not None else (sess.get("cur_bal") or sess.get("current_balance") or 0.0))
        _fix105_key = (round(balance,2), sess["wins"], sess["losses"], sess["current_step"])  # fix108
        if sess.get("fix105_photo_key") == _fix105_key:
            return  # fix105 duplicate telemetry/photo skip
        sess["fix105_photo_key"] = _fix105_key
        sess["cur_bal"] = balance
        sess["current_balance"] = balance
        emit_event_to_manager("BALANCE_RESPONSE", {
            "session_id": sid,
            "chat_id": chat_id,
            "site_name": site_name,
            "live_balance": balance,
            "wins": sess["wins"],
            "losses": sess["losses"],
            "current_step": sess["current_step"],
            "total_steps": int(sess.get("total_steps") or 7),
            "is_trading": sess.get("is_trading", False),
        })
        _shot = ""
        if True:  # fix77 photo every round
            sess["last_shot_ts"] = time.time()
            _shot = _fix28_capture_shot(sess, navigate=False, overlay=True)  # fix80 fast photo
        emit_event_to_manager("LIVE_TELEMETRY", {
            "session_id": sid,
            "chat_id": chat_id,
            "site_name": site_name,
            "current_balance": balance,
            "target_total": float(sess.get("target_goal") or 0.0),
            "target_profit": float(sess.get("target_profit") or 0.0),  # fix70
            "total_steps": int(sess.get("total_steps") or 5),  # fix70
            "step_plan": list(sess.get("step_plan") or []),  # fix70
            "wins": sess["wins"],
            "losses": sess["losses"],
            "step": sess["current_step"],
            "screenshot_b64": _shot,
        })
    except Exception:
        pass


def _fix18_current_issue(token):
    """GetPanel থেকে (issueNumber, phase, remain_s) নেওয়া।
    ব্যর্থ হলে (None, None, -1)। issue সবসময় server-এর আসল চলতি issue।"""
    try:
        st, res = _fix17_api_get(token, '/Energy/GetPanel',
                                 {'gameCode': 'WinGo_30S', 'language': 'bn'})
        if st != 200 or not isinstance(res, dict):
            return None, None, -1
        data = res.get('data')
        if not isinstance(data, dict):
            return None, None, -1
        issue = str(data.get('issueNumber') or data.get('currentIssueNumber') or '')
        if not issue.isdigit():
            return None, data.get('phase'), -1
        end_ms = data.get('endTime') or 0
        srv_ms = data.get('serverTime') or int(time.time() * 1000)
        remain = max(0, int((end_ms - srv_ms) / 1000)) if end_ms else -1
        return issue, data.get('phase'), remain
    except Exception:
        return None, None, -1

# --- fix17: Tigro API betting (Token + MD5 signature) ---
LOTTERY_API_BASE = "https://h5.ar-lottery06.com/api"

_FIX20_TOKEN = {'value': ''}

def _fix20_capture_token(headers):
    """API response header-এর নতুন Authorization token ধরে রাখা।"""
    try:
        auth = headers.get('Authorization') or headers.get('authorization') or ''
        tok = auth.replace('Bearer ', '').strip()
        if tok:
            _FIX20_TOKEN['value'] = tok
    except Exception:
        pass

def _fix20_current_token(fallback=''):
    return _FIX20_TOKEN.get('value') or fallback or ''  # fix77 refreshed token first

def _fix17_sign_params(params):
    clean = {k: v for k, v in params.items() if v is not None and v != ''}
    ordered = {k: clean[k] for k in sorted(clean.keys())}
    js = json.dumps(ordered, separators=(',', ':'))
    return hashlib.md5(js.encode()).hexdigest()

def _fix17_api_get(token, path, params):
    p = dict(params)
    p['random'] = random.randint(100000000000, 999999999999)
    p['signature'] = _fix17_sign_params(p)
    p['timestamp'] = int(time.time())
    qs = '&'.join(f"{k}={v}" for k, v in p.items())
    url = f"{LOTTERY_API_BASE}{path}?{qs}"
    req = urllib.request.Request(url, headers={'Authorization': f'Bearer {token}'})
    try:
        with urllib.request.urlopen(req, timeout=10) as r:
            _fix20_capture_token(r.headers)
            body = r.read().decode('utf-8', 'replace')
            return r.status, json.loads(body) if body else {}
    except urllib.error.HTTPError as e:
        _fix20_capture_token(e.headers)
        try:
            body = e.read().decode('utf-8', 'replace')
            return e.code, json.loads(body) if body else {}
        except Exception:
            return e.code, {}
    except Exception as e:
        return 0, {'error': str(e)}

def _fix17_api_post(token, path, data):
    p = dict(data)
    p['random'] = random.randint(100000000000, 999999999999)
    p['signature'] = _fix17_sign_params(p)
    p['timestamp'] = int(time.time())
    body = json.dumps(p).encode()
    req = urllib.request.Request(
        f"{LOTTERY_API_BASE}{path}", data=body,
        headers={'Authorization': f'Bearer {token}', 'Content-Type': 'application/json'})
    try:
        with urllib.request.urlopen(req, timeout=10) as r:
            _fix20_capture_token(r.headers)
            b = r.read().decode('utf-8', 'replace')
            try:
                return r.status, json.loads(b) if b else {'_http_status': r.status, '_raw_body': ''}
            except Exception:
                return r.status, {'_http_status': r.status, '_raw_body': b[:300]}
    except urllib.error.HTTPError as e:
        _fix20_capture_token(e.headers)
        try:
            b = e.read().decode('utf-8', 'replace')
            try:
                return e.code, json.loads(b) if b else {'_http_status': e.code, '_raw_body': ''}
            except Exception:
                return e.code, {'_http_status': e.code, '_raw_body': b[:300]}
        except Exception:
            return e.code, {'_http_status': e.code, '_raw_body': ''}
    except Exception as e:
        return 0, {'error': str(e)}

def _fix17_fetch_lottery_token(sid):
    """lottery login URL-এ গিয়ে ?Token= JWT নেওয়া। Token value কখনো print/log হয় না।"""
    def _get_token(drv):
        try:
            url = drv.execute_script("return localStorage.getItem('lotteryLoginUrl') || '';")
        except Exception:
            return ''
        if not url:
            return ''
        try:
            drv.get(url)
        except Exception:
            return ''
        tok = ''
        for _ in range(20):  # fix80
            time.sleep(0.5)
            try:
                cur = drv.current_url or ''
                if 'Token=' in cur:
                    tok = drv.execute_script("const u=new URL(window.location.href); return u.searchParams.get('Token') || '';")
                    if tok:
                        break
            except Exception:
                pass
        try:
            drv.get(((active_sessions.get(sid) or {}).get('wingo_url') or 'https://www.tigro999.com/#/saasLottery/WinGo').split('/#/')[0] + '/#/')
        except Exception:
            pass
        return tok or ''
    try:
        tok = safe_tab_execute(sid, _get_token, timeout=40.0)
    except Exception:
        tok = ''
    return tok or ''

def _fix17_api_balance(token):
    """GetBalance (best-effort). Returns float balance or None."""
    try:
        st, res = _fix17_api_get(token, '/Lottery/GetBalance', {'language': 'bn'})
        if st != 200 or not isinstance(res, dict):
            return None
        data = res.get('data') or res
        if not isinstance(data, dict):
            return None
        for k in ('balance', 'availableBalance', 'amount', 'walletBalance', 'totalBalance'):
            v = data.get(k)
            if isinstance(v, (int, float)) and v >= 0:
                return float(v)
        return None
    except Exception:
        return None

def _fix17_place_api_bet(token, issue, side, taps=1):
    """POST /Energy/Boost. Returns (ok, response). BIG->number 5, SMALL->number 0."""
    number = 5 if side == 'BIG' else 0
    st, res = _fix17_api_post(token, '/Energy/Boost', {
        'gameCode': 'WinGo_30S', 'issueNumber': str(issue),
        'number': number, 'taps': int(taps), 'language': 'bn'})
    ok = (st == 200 and isinstance(res, dict) and res.get('code', 0) == 0
          and '_raw_body' not in res)
    return ok, res

def python_fetch_live_prediction(timeout: float = 4.0, step=1, balance=30, steps=3, target=40, source="worker"):  # fix94 three-api analysis
    headers={"User-Agent":"Mozilla/5.0","Accept":"application/json","Cache-Control":"no-cache"}
    def fetch(url):
        sep="&" if "?" in url else "?"; req=urllib.request.Request(url+f"{sep}t={int(time.time()*1000)}",headers=headers)
        with urllib.request.urlopen(req,timeout=timeout) as r:
            return r.read().decode("utf-8","ignore")
    def side(v):
        t=str(v or "").upper()
        return "SMALL" if "SMALL" in t else "BIG" if "BIG" in t else None
    def parse(name,text):
        text=html.unescape(text)
        if name=="pid":  # fix98 HTML-wrapped pid regex fallback
            clean=re.sub(r"<[^>]+>"," ",text).replace("&quot;",'"')
            pm=re.search(r'"period"\s*:\s*"?(\d{10,})',clean)
            rm=re.search(r'"prediction"\s*:\s*\{[^}]*"result"\s*:\s*"(Big|Small|BIG|SMALL)"',clean,re.S)
            if not rm: rm=re.search(r'"top_prediction"\s*:\s*"(Big|Small|BIG|SMALL)"',clean)
            if pm and rm: return pm.group(1),side(rm.group(1)),None
        a,b=text.find("{"),text.rfind("}")
        data=json.loads(text[a:b+1])
        if name=="pid":
            pred=data.get("prediction") or {}
            return str(data.get("period") or ""),side(pred.get("result") if isinstance(pred,dict) else pred),pred.get("percentage") if isinstance(pred,dict) else None
        if name=="apipid":
            n=data.get("next") or {}; return str(n.get("period") or ""),side(n.get("size")),n.get("confidence")
        n=data.get("activePrediction") or {}; return str(n.get("period") or ""),side(n.get("prediction")),n.get("confidence")
    urls={
      "pid":"https://wingo-30s-signal-engine.ai.studio/pid.json",
      "apipid":"https://wingo30-ato.ai.studio/apipid.json",
      "dark":"https://dark-killer-wingo-30s-signal-engine.ai.studio/top.json"}
    got={}
    from concurrent.futures import ThreadPoolExecutor as _TPE  # fix105 parallel APIs
    def _one(item):
        name,url=item
        try: return name,parse(name,fetch(url+f"?t={int(time.time()*1000)}"))
        except Exception as e: return name,("",None,type(e).__name__)
    for attempt in range(12):  # fix105 fast fresh same-period wait
        with _TPE(max_workers=3) as _ex:
            got=dict(_ex.map(_one, urls.items()))
        # pid+apipid agree on same period: no need to wait for Dark Killer
        if got["pid"][0] and got["pid"][0]==got["apipid"][0] and got["pid"][1] and got["pid"][1]==got["apipid"][1]:
            break
        periods={got[n][0] for n in urls}
        if len(periods)==1 and "" not in periods: break
        print(f"[WORKER] fix105 API_WAIT attempt={attempt+1} pid@{got['pid'][0]} apipid@{got['apipid'][0]} dark@{got['dark'][0]}",flush=True)
        time.sleep(0.5)
    pid,api,dark=got["pid"],got["apipid"],got["dark"]
    period=api[0] or pid[0] or None
    final=None; reason="NO_SKIP_API_TIEBREAK"  # fix100 user APIs only, no third-history flip
    if pid[0] and pid[0]==api[0] and pid[1] and pid[1]==api[1]:
        final=pid[1]; reason="PID_APIPID_AGREE"
    elif dark[0] and dark[0]==period and dark[1]:
        final=dark[1]; reason="DARK_KILLER_TIEBREAK"
    else:
        final=api[1] or pid[1]
        reason="DARK_WRONG_PERIOD_USE_APIPID" if api[1] else "APIPID_MISSING_USE_PID"
    print(f"[WORKER] fix102 THREE_API period={period} pid={pid[1]}@{pid[0]} apipid={api[1]}@{api[0]} dark={dark[1]}@{dark[0]} final={final or 'SKIP'} reason={reason}",flush=True)
    return {"prediction":final,"confidence":85 if final else 50,"period":period,
            "pattern":reason,"action":"BET","history":[]}

# ==============================================================================
# GUARANTEED PROCESS TEARDOWN & ACTIVE RAM SWEEPER
# ==============================================================================
def kill_process_tree(pid):
    try:
        parent = psutil.Process(pid)
        children = parent.children(recursive=True)
        for child in children:
            try:
                child.kill()
            except Exception:
                pass
        parent.kill()
    except Exception:
        pass

def cleanup_zombie_browsers():
    current_pid = os.getpid()
    try:
        for proc in psutil.process_iter(['pid', 'name', 'ppid']):
            try:
                pname = (proc.info['name'] or '').lower()
                if 'firefox' in pname or 'geckodriver' in pname or 'chrome' in pname or 'chromium' in pname or 'chromedriver' in pname:
                    if proc.info['ppid'] == 1 or proc.info['ppid'] == current_pid:
                        is_active = False
                        for s in list(active_sessions.values()):
                            d = s.get('driver')
                            if d and hasattr(d, 'service') and d.service and hasattr(d.service, 'process'):
                                if d.service.process and d.service.process.pid == proc.info['pid']:
                                    is_active = True
                                    break
                        if not is_active:
                            try:
                                proc.kill()
                            except Exception:
                                pass
            except Exception:
                continue
    except Exception:
        pass

def enforce_low_ram_guard():
    try:
        mem = psutil.virtual_memory()
        if mem.percent > 85.0:
            gc.collect()
            for s in list(active_sessions.values()):
                d = s.get("driver")
                if d:
                    try:
                        d.execute_script("if (window.performance && window.performance.memory) { window.gc && window.gc(); }")
                    except Exception:
                        pass
    except Exception:
        pass

def terminate_session_cleanly(session_id):
    logger.info(f"Initiating clean slot teardown for session: {session_id}")
    sess = active_sessions.pop(session_id, None)
    if sess:
        sess["is_trading"] = False
        driver = sess.get("driver")
        driver_pid = None

        if driver:
            try:
                if hasattr(driver, 'service') and driver.service and driver.service.process:
                    driver_pid = driver.service.process.pid
            except Exception:
                pass

            try:
                driver.execute_script("""
                    if (window.__DRX_STATE) {
                        window.__DRX_STATE.isRun = false;
                        if (window.__DRX_STATE.timerInterval) clearInterval(window.__DRX_STATE.timerInterval);
                    }
                    let hud = document.getElementById('drx-prediction-hud');
                    if (hud) hud.remove();
                """)
            except Exception:
                pass

            try:
                driver.quit()
            except Exception:
                pass

            if driver_pid:
                kill_process_tree(driver_pid)

        profile_dir = os.path.join(PROFILES_BASE_DIR, f"profile_{session_id}")
        if os.path.exists(profile_dir):
            try:
                shutil.rmtree(profile_dir, ignore_errors=True)
            except Exception:
                pass

    cleanup_zombie_browsers()
    gc.collect()

    firebase_sync_http(f"terminals/{NODE_ID}", "PATCH", {
        "status": "FREE",
        "assigned_user_id": None,
        "session_id": None,
        "task": None,
        "load": len(active_sessions)
    })
    logger.info(f"Slot cleared successfully. Worker {NODE_ID} ready for new assignments.")

# ==============================================================================
# HARDENED BROWSER SESSION ISOLATION
# ==============================================================================
def allocate_session_tab(session_id, target_url):
    sess = active_sessions.get(session_id)
    if not sess:
        raise Exception("Session data structure missing.")

    cleanup_zombie_browsers()
    enforce_low_ram_guard()

    profile_dir = os.path.join(PROFILES_BASE_DIR, f"profile_{session_id}")
    if os.path.exists(profile_dir):
        shutil.rmtree(profile_dir, ignore_errors=True)
    os.makedirs(profile_dir, exist_ok=True)

    options = FirefoxOptions()
    options.set_preference("dom.webdriver.enabled", False)
    options.set_preference("useAutomationExtension", False)
    options.set_preference("general.useragent.override", "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:124.0) Gecko/20100101 Firefox/124.0")
    
    if os.path.exists("/data/data/com.termux/files/usr/bin/firefox"):
        options.binary_location = "/data/data/com.termux/files/usr/bin/firefox"

    driver = None
    try:
        service = FirefoxService(executable_path="/data/data/com.termux/files/usr/bin/geckodriver")
        driver = webdriver.Firefox(service=service, options=options)
    except Exception as e:
        logger.error(f"Firefox launch failed: {e}")
        raise Exception(f"Firefox launch failed: {e}")

    driver.set_page_load_timeout(30)
    driver.set_script_timeout(18)
    driver.implicitly_wait(1.5)
    driver.set_window_size(400, 800)

    try:
        driver.get(target_url)
    except Exception as e:
        logger.warning(f"Initial navigation alert for {target_url}: {e}")

    sess["driver"] = driver
    sess["window_handle"] = driver.current_window_handle
    sess["last_activity"] = time.time()
    return driver, sess["window_handle"]

def safe_tab_execute(sid, task_fn, timeout=20.0):
    sess = active_sessions.get(sid)
    if not sess:
        return None

    lock = sess.get("lock")
    driver = sess.get("driver")

    if not driver or not lock:
        return None

    if not lock.acquire(timeout=max(4.0, timeout)):  # fix45 wait old capture
        return None

    result_container = {"res": None, "error": None, "completed": False}

    def execute_worker():
        try:
            result_container["res"] = task_fn(driver)
            result_container["completed"] = True
            sess["last_activity"] = time.time()
        except Exception as e:
            result_container["error"] = e

    worker_thread = threading.Thread(target=execute_worker, daemon=True)
    worker_thread.start()
    worker_thread.join(timeout=timeout)

    if not result_container["completed"] and worker_thread.is_alive():
        print("[WORKER] fix46 tab task timeout; lock held until task ends", flush=True)
        def _release_when_done():
            worker_thread.join()
            try:
                lock.release()
            except RuntimeError:
                pass
        threading.Thread(target=_release_when_done, daemon=True).start()
        return None

    try:
        lock.release()
    except RuntimeError:
        pass

    if not result_container["completed"]:
        return None

    if result_container["error"]:
        err_msg = str(result_container["error"])
        print(f"[WORKER] safe_tab_execute error: {type(result_container['error']).__name__}: {err_msg[:160]}", flush=True)
        if "unexpectedly closed" in err_msg or "connection" in err_msg:
            logger.error(f"Driver connection alert: {err_msg}")
        return None

    return result_container["res"]


def _fix32_install_lottery_storage(drv, sess):
    """fix32 Wingo page photo: app-এর মতো ar_token/ar_api বসাও।"""
    token = _fix20_current_token(sess.get("api_token") or "")
    if not token:
        return 0
    try:
        drv.execute_script("""
            localStorage.setItem('ar_token', arguments[0]);
            localStorage.setItem('ar_api', 'https://api.ar-lottery01.com');
            localStorage.setItem('ar_api_json', 'https://draw.ar-lottery01.com');
            localStorage.setItem('ar_lang', 'bn');
            return (localStorage.getItem('ar_token') || '').length;
        """, token)
    except Exception:
        return 0
    return len(token)


def _fix33_hand_token_to_panel(sess):
    """fix33 single Tigro session: Panel-কে Worker token দাও।"""
    token = _fix20_current_token(sess.get("api_token") or "")
    if not token:
        return False
    try:
        req = urllib.request.Request(
            "http://127.0.0.1:8768/token",
            data=json.dumps({"token": token}).encode(),
            headers={"Content-Type": "application/json"})
        with urllib.request.urlopen(req, timeout=5) as response:
            ok = response.status == 200
        print(f"[WORKER] fix33 panel token handed len={len(token)} ok={ok}", flush=True)
        return ok
    except Exception as exc:
        print(f"[WORKER] fix33 panel token handoff failed: {type(exc).__name__}", flush=True)
        return False



def _fix36_ui_open_wingo(drv, base_url="https://www.tigro999.com"):  # fix42 Amar DK Tigro platforms
    """fix40 UI Wingo route before token install; tile0 loads WinGo."""
    def body_text():
        try:
            return str(drv.execute_script(
                "return (document.body && document.body.innerText || '').slice(0,4000);"
            ) or "").lower()
        except Exception:
            return ""
    def is_wingo():
        body = body_text()
        return (("wingo 30sec" in body and "অবশিষ্ট" in body and "বড়" in body and "ছোট" in body) or ("win go" in body and "big" in body and "small" in body))
    if is_wingo():
        return True
    try:
        drv.set_window_size(412, 915)
        drv.execute_script("if(window.__SWEEPER_INTERVAL){clearInterval(window.__SWEEPER_INTERVAL);window.__SWEEPER_INTERVAL=null;}")
    except Exception:
        pass
    drv.get(base_url.rstrip("/") + "/#/")
    time.sleep(1)  # fix79 fast home
    print("[WORKER] fix40 UI home ready", flush=True)
    for _ in range(2):  # fix46 Amar Confirm modal আগে বন্ধ করো
        try:
            _modal_clicked = drv.execute_script("""
                const btns = Array.from(document.querySelectorAll(
                    '.announcement-dialog__button, button, div[role="button"]'));
                const ann = document.querySelector('.announcement-dialog__button');
                const btn = btns.find(el => el.offsetParent !== null &&
                    ['confirm', 'নিশ্চিত করুন', 'ok'].includes(
                        (el.innerText || '').trim().toLowerCase())) ||
                    (ann && ann.offsetParent !== null ? ann : null);
                if (btn) { btn.click(); return true; }
                return false;
            """)
        except Exception:
            _modal_clicked = False
        print(f"[WORKER] fix46 modal confirm clicked={bool(_modal_clicked)}", flush=True)
        if not _modal_clicked:
            break
        time.sleep(1)
    _lot_clicked = drv.execute_script("""
        const els = Array.from(document.querySelectorAll('*')).filter(el =>
          el.children.length === 0 && ['Lottery','লটারি'].includes((el.textContent||'').trim()));
        const el = els.find(e => e.offsetParent !== null) || els[0];
        if (!el) return false;
        const t = el.closest('div') || el;
        t.scrollIntoView({block:'center'}); t.click(); return true;
    """)  # fix80 fast lottery
    print(f"[WORKER] fix80 Lottery JS clicked={bool(_lot_clicked)}", flush=True)
    if not _lot_clicked:
        return False
    print("[WORKER] fix40 Lottery clicked", flush=True)
    time.sleep(1.5)  # fix79 fast tile
    clicked = drv.execute_script("""
        // fix43 DK WINGO text tile; Tigro image tile fallback
        const root = document.querySelector('.allGame') || document;
        const wingo = Array.from(root.querySelectorAll('*')).find(
          el => el.children.length === 0 && el.textContent.trim() === 'WINGO');
        if (wingo) {
          const tile = wingo.closest('div') || wingo;
          tile.scrollIntoView({block:'center'}); tile.click(); return true;
        }
        const imgs = Array.from(root.querySelectorAll('img'))
          .filter(el => el.src.includes('lotterycategory_'));
        if (!imgs.length) return false;
        imgs[0].scrollIntoView({block:'center'}); imgs[0].click(); return true;
    """)
    if not clicked:
        return False
    for _ in range(16):
        time.sleep(0.5)
        if is_wingo():
            print("[WORKER] fix40 UI WINGO OPEN OK", flush=True)
            return True
    return False


def _fix28_capture_shot(sess, navigate=True, overlay=None):  # fix29 old photo dashboard
    """fix28 SHOT screenshot: Wingo page + HUD overlay capture."""
    sid = sess.get("session_id")
    wingo_url = sess.get("wingo_url") or ""
    if navigate:
        _fix21_refresh_api_balance(sess)
        sess["api_token"] = _fix20_current_token(sess.get("api_token") or "")
        _fix33_hand_token_to_panel(sess)

    def capture(drv):
        if (navigate or overlay) and wingo_url:  # fix83 Wingo photo check
            # fix32 Wingo page photo: ar_token না থাকায় Tigro route home-এ
            # ফিরে যেত। আগে app-এর storage বসিয়ে তারপর Wingo খোলো।
            base_url = wingo_url.split("/#/")[0]
            if base_url not in (drv.current_url or ""):
                drv.get(base_url + "/#/")
                time.sleep(1)
            ar_len = len(str(sess.get("api_token") or ""))
            _body0 = str(drv.execute_script("return (document.body && document.body.innerText || '').slice(0,4000);") or '').lower()
            if not (("wingo 30sec" in _body0 or "অবশিষ্ট" in _body0) and ("big" in _body0 or "বড়" in _body0)):  # fix79
                _fix36_ui_open_wingo(drv, base_url)
            page_is_wingo = False
            for _attempt in range(14):
                try:
                    drv.execute_script(MODAL_AUTO_DISMISSER_JS)
                except Exception:
                    pass
                time.sleep(0.5)
                try:
                    body = str(drv.execute_script(
                        "return (document.body && document.body.innerText || '').slice(0, 4000);"
                    ) or "").lower()
                except Exception:
                    body = ""
                page_is_wingo = (
                    ("wingo 30sec" in body or "wingo 30s" in body or "অবশিষ্ট" in body)
                    and (
                        "time remaining" in body or "অবশিষ্ট" in body
                        or ("big" in body and "small" in body)
                        or ("বড়" in body and "ছোট" in body)
                        or ("green" in body and "violet" in body)
                        or ("সবুজ" in body and "বেগুনি" in body)
                    )
                )
                if page_is_wingo:
                    break
                if _attempt == 6:
                    _fix36_ui_open_wingo(drv, wingo_url.split("/#/")[0])
            print(f"[SHOT] page={'wingo' if page_is_wingo else 'home'} ar_token_len={ar_len}", flush=True)
            if overlay and page_is_wingo:  # fix90 live balance/period refresh
                try:
                    drv.execute_script("location.hash='#/';")  # fix92 no full refresh
                    time.sleep(0.5)
                    drv.execute_script("location.hash=arguments[0];", '#/' + wingo_url.split('/#/')[-1])
                    for _ in range(12):
                        time.sleep(0.5)
                        _b = str(drv.execute_script("return (document.body && document.body.innerText || '').slice(0,4000);") or '').lower()
                        if ("wingo 30sec" in _b or "অবশিষ্ট" in _b) and ("big" in _b or "বড়" in _b):
                            break
                    print("[SHOT] fix92 wingo rerouted for live balance", flush=True)
                except Exception as _exc:
                    print(f"[SHOT] fix92 reroute failed: {_exc}", flush=True)
        try:
            if navigate if overlay is None else overlay:
                time.sleep(0.2)  # fix83
                drv.execute_script(WINGO_INIT_HUD_JS)
                plan = sess.get("step_plan") or []
                if not plan:
                    try:
                        plan = calculate_html_martingale_steps(  # fix72
                            float(sess.get("cur_bal") or sess.get("current_balance") or 0),
                            int(sess.get("total_steps") or 3),
                            target_goal=float(sess.get("target_goal") or 0),
                            step=int(sess.get("current_step") or 1))["int_steps"]
                    except Exception:
                        plan = []
                step = int(sess.get("current_step") or 1)
                total = int(sess.get("total_steps") or len(plan) or 3)
                bet = plan[step - 1] if 0 < step <= len(plan) else "--"
                bal = float(sess.get("cur_bal") or sess.get("current_balance") or 0)
                tgt = float(sess.get("target_goal") or 0)  # fix72
                if not tgt:
                    tgt = bal + float(sess.get("target_profit") or 0)  # fix72
                pred = str(sess.get("last_prediction") or "SCAN")
                drv.execute_script("""
                    document.querySelectorAll('*').forEach(el=>{  // fix93 wallet live balance
                      if(el.children.length===0 && !el.closest('#drx-prediction-hud')){
                        const t=(el.textContent||'').trim();
                        if(/^৳?\s*\d[\d,]*\.\d{2}$/.test(t)) el.textContent='৳'+arguments[0];
                      }
                    });
                    const hud=document.getElementById('drx-prediction-hud');
                    if(hud){hud.style.cssText='position:fixed;top:8px;right:8px;z-index:999999;background:#050505;border:2px solid #00c853;border-radius:4px;padding:8px;color:#fff;font-family:monospace;width:190px;pointer-events:none;';
                    hud.innerHTML=`<div style="font-weight:bold">WINZY-<br>MARTINGALE</div>
                    <div style="border:1px solid #333;padding:6px;margin:6px 0;text-align:center">LIVE BAL / PROFIT<br><b style="font-size:18px">${arguments[0]}</b></div>
                    <div>AI: <span style="color:#00e5ff">MXMOINFF_AI_ATO_BET PANEL API</span></div>
                    <div>TGT: <b>${arguments[1]}</b></div>
                    <div>STP: <b style="color:#ff9800">${arguments[2]} (S${arguments[3]})</b></div>
                    <div>CLK: <b id="hud-timer">00:30</b></div>
                    <div>STS: <b>SCAN</b></div>
                    <div style="font-size:10px">Step: ${arguments[3]}/${arguments[4]} (Amt: ${arguments[2]})<br>Pred: ${arguments[5]} | W:${arguments[6]} L:${arguments[7]}</div>
                    <div style="color:red;text-align:center;font-weight:bold;margin-top:6px">STOP</div>`;}
                """, f"{bal:.2f}", f"{tgt:.0f}", bet, step, total, pred,
                    int(sess.get("wins") or 0), int(sess.get("losses") or 0))
        except Exception as exc:
            print(f"[SHOT] overlay failed: {exc}", flush=True)
        time.sleep(0.2)
        return drv.get_screenshot_as_png()

    png = safe_tab_execute(sid, capture, timeout=60.0)  # fix37 UI route needs longer
    print(f"[SHOT] screenshot bytes={len(png) if png else 0}", flush=True)
    if not png:
        return ""
    try:
        from PIL import Image
        image = Image.open(io.BytesIO(png)).convert("RGB")
        if image.width > 720:
            height = int(image.height * 720 / image.width)
            image = image.resize((720, height))
        out = io.BytesIO()
        image.save(out, format="JPEG", quality=65, optimize=True)
        return base64.b64encode(out.getvalue()).decode("ascii")
    except Exception:
        return base64.b64encode(png).decode("ascii")


# ==============================================================================
# INJECTED JAVASCRIPT AUTOMATION (DOM EXECUTION & FAST SCRAPING)
# ==============================================================================
MODAL_AUTO_DISMISSER_JS = """
(function(){
    const sweepModals = () => {
        const targetBonusDialogs = document.querySelectorAll('.announcement-box, .dialog-box, .bonus-dialog, .van-popup, .van-dialog');
        targetBonusDialogs.forEach(dialog => {
            const txt = (dialog.innerText || '').toLowerCase();
            if (txt.includes('announcement') || txt.includes('bonus') || txt.includes('usdt') || txt.includes('notice') || txt.includes('welcome')) {
                const confBtn = dialog.querySelector('button, .van-button, .van-dialog__confirm, div[role="button"]');
                if (confBtn) {
                    try { confBtn.click(); } catch(e){}
                }
                try { dialog.remove(); } catch(e){}
            }
        });

        const directSelectors = [
            '.van-dialog__confirm', '.dialog-confirm', '.van-button--primary',
            '.van-popup__close-icon', '.van-overlay', '.dialog-close', '.close-btn',
            'button[class*="close" i]', 'button[class*="confirm" i]', 'div[class*="close" i]',
            '.announcement-box .close', '.modal-mask', '.reward-receive-btn',
            'button.van-dialog__cancel', '.van-button--danger'
        ];
        directSelectors.forEach(sel => {
            document.querySelectorAll(sel).forEach(el => {
                if (el && el.offsetParent !== null && !el.closest('#drx-prediction-hud')) {
                    try { 
                        ['pointerdown','mousedown','mouseup','click'].forEach(evt => {
                            el.dispatchEvent(new MouseEvent(evt, {bubbles:true, cancelable:true, view:window}));
                        });
                        el.click(); 
                    } catch(e){}
                }
            });
        });

        const clickableNodes = document.querySelectorAll('button, div[role="button"], span, p, a');
        clickableNodes.forEach(node => {
            if (node && node.offsetParent !== null && !node.closest('#drx-prediction-hud')) {
                const txt = (node.innerText || '').trim().toLowerCase();
                if (txt === 'নিশ্চিত করুন' || txt === 'confirm' || txt === 'receive' || txt === 'got it' || txt === '確定' || txt === 'close' || txt === 'ok') {
                    try { node.click(); } catch(e){}
                }
            }
        });

        document.querySelectorAll('.van-overlay, .van-dialog, .modal-backdrop').forEach(overlay => {
            if (overlay && overlay.offsetParent !== null && !overlay.closest('#drx-prediction-hud')) {
                try { overlay.remove(); } catch(e){}
            }
        });
    };

    sweepModals();
    if (!window.__SWEEPER_INTERVAL) {
        window.__SWEEPER_INTERVAL = setInterval(sweepModals, 1500);
    }
})();
"""

AUTO_FILL_AND_CLICK_JS = """
const phone = arguments[0];
const pass = arguments[1];
if (!window.location.hash.includes('login') && !window.location.href.includes('login')) {
    window.location.hash = '#/login';
}
document.querySelectorAll('.van-dialog__confirm, .dialog-confirm, button[class*="confirm" i], .van-button--primary, .van-popup__close-icon').forEach(btn => { try { btn.click(); } catch(e){} });
let allInputs = Array.from(document.querySelectorAll('input:not([type="hidden"]):not([type="checkbox"]):not([type="radio"])'));
let inputs = allInputs.filter(el => el.offsetParent !== null);
let elN = null;
let elP = null;
for (let inp of inputs) {
    let ph = (inp.placeholder || '').toLowerCase();
    let type = (inp.type || '').toLowerCase();
    if (type === 'password') { if (!elP) elP = inp; continue; }
    if (ph.includes('+880') || ph.trim() === '+880') continue;
    if (ph.includes('ফোন') || ph.includes('phone') || ph.includes('মোবাইল') || ph.includes('mobile') || ph.includes('নম্বর') || ph.includes('number')) { if (!elN) elN = inp; }
}
if (!elN) { for (let inp of inputs) { let ph=(inp.placeholder||'').toLowerCase(); if (inp.type==='password') continue; if (ph.includes('+880')) continue; if (inp.type==='tel' || inp.type==='number') { elN=inp; break; } } }
if (!elN && inputs.length > 0) { for (let inp of inputs) { if (inp.type!=='password' && !(inp.placeholder||'').includes('+880')) { elN=inp; break; } } }
if (!elP) { for (let inp of inputs) { if (inp.type==='password') { elP=inp; break; } } }
let elL = document.querySelector('button[type="submit"], .van-button--primary, button.login-btn, button[class*="login" i], button[class*="submit" i]');
if (!elL) {
    let allBtns = document.querySelectorAll('button, div[role="button"], span');
    for (let b of allBtns) {
        let txt = (b.innerText || '').trim().toLowerCase();
        if (txt.includes('login') || txt.includes('log in') || txt.includes('sign in') || txt.includes('লগইন') || txt.includes('প্রবেশ') || txt.includes('确定') || txt.includes('submit')) {
            if (b.offsetParent !== null) { elL = b; break; }
        }
    }
}
if (!elL) { elL = document.querySelector('.van-button, button'); }
if (!elN || !elP || !elL) { return "NOT_READY"; }
const clearAndSet = (el, val) => {
    try {
        el.focus(); el.value = '';
        const setter = Object.getOwnPropertyDescriptor(window.HTMLInputElement.prototype, 'value')?.set;
        if (setter) { setter.call(el, val); } else { el.value = val; }
        el.dispatchEvent(new Event('input', { bubbles: true }));
        el.dispatchEvent(new Event('change', { bubbles: true }));
    } catch(e){}
};
clearAndSet(elN, phone);
clearAndSet(elP, pass);
['pointerdown','mousedown','mouseup','click'].forEach(evt => {
    try { elL.dispatchEvent(new MouseEvent(evt, {bubbles:true, cancelable:true, view:window})); } catch(e){}
});
try { elL.click(); } catch(e){}
return "SUCCESS";
"""


CHECK_LOGIN_STATUS_JS = """
const hash = window.location.hash || '';
const href = window.location.href || '';
const bodyText = document.body ? document.body.innerText : '';

const dialog = document.querySelector('.van-dialog');
if (dialog) {
    const dText = dialog.innerText || '';
    if (dText.includes('already logged in') || dText.includes('somewhere else') || 
        dText.includes('logged in') || dText.includes('22') || dText.includes('other device') ||
        dText.includes('Confirm') || dText.includes('Determine') || dText.includes('continue')) {
        const confirmBtn = dialog.querySelector('.van-dialog__confirm, button[class*="confirm" i], .van-button--danger, .van-button--primary, button');
        if (confirmBtn) {
            try { confirmBtn.click(); } catch(e){}
            return { status: "CONFIRM_CLICKED", message: "Auto-confirmed device prompt" };
        }
    }
}

document.querySelectorAll('.van-dialog__confirm, .dialog-confirm, button[class*="confirm" i], button[class*="close" i], .van-popup__close-icon').forEach(b => {
    try { b.click(); } catch(e){}
});

try {
    const t1 = localStorage.getItem('token') || localStorage.getItem('token_str') || localStorage.getItem('auth');
    const t2 = sessionStorage.getItem('token') || sessionStorage.getItem('auth');
    if (t1 || t2) return { status: "SUCCESS" };
} catch(e){}

if (!href.includes('/login') && (!hash.includes('login') || hash.length > 8)) {
    return { status: "SUCCESS" };
}

const toast = document.querySelector('.van-toast--text, .van-toast--fail, .van-toast');
if (toast && toast.innerText && toast.innerText.trim().length > 0) {
    const t = toast.innerText.trim();
    if (t.includes('already logged in') || t.includes('somewhere else') || t.includes('22')) {
        const loginBtn = document.querySelector('button[type="submit"], body > div > div:nth-of-type(2) > div:nth-of-type(4) > div > div > div:nth-of-type(4) > button');
        if (loginBtn) {
            try { loginBtn.click(); } catch(e){}
        }
        return { status: "PENDING", message: "Handling session takeover..." };
    }
    if (t.includes('password') || t.includes('incorrect') || t.includes('wrong') || t.includes('Account does not exist') || t.includes('frozen')) {
        return { status: "ERROR", message: t };
    }
}

return { status: "PENDING" };
"""

WINGO_PERSISTENT_NAV_JS = """
const targetUrl = arguments[0];

(function(){
    document.querySelectorAll('.announcement-box, .bonus-dialog, .van-overlay, .van-dialog').forEach(el => {
        try {
            const btn = el.querySelector('button, .van-button--primary');
            if (btn) btn.click();
            el.remove();
        } catch(e){}
    });

    const currentHash = window.location.hash || '';
    const currentHref = window.location.href || '';
    const bodyTxt = document.body ? document.body.innerText : '';

    if (currentHash.includes('WinGo') || currentHref.includes('WinGo') || bodyTxt.includes('Time remaining') || bodyTxt.includes('30S') || bodyTxt.includes('Win Go')) {
        return "ALREADY_VERIFIED";
    }

    try {
        if (!window.location.href.includes('WinGo')) {
            window.location.href = targetUrl;
        }
    } catch(e){}

    const s = [
        'img[src*="wingo" i]', 'img[alt*="wingo" i]',
        'body > div > div:nth-of-type(2) > div:nth-of-type(2) > div:nth-of-type(7) > div:nth-of-type(3) > div > div:nth-of-type(2) > div > div > div > img',
        'body > div > div:nth-of-type(3) > div:nth-of-type(5) > div:nth-of-type(2) > div:nth-of-type(3) > div > div > div > img',
        'body > div > div:nth-of-type(2) > div:nth-of-type(5) > div:nth-of-type(2) > div > div',
        'div[class*="lottery" i]', 'div[class*="wingo" i]'
    ];
    for (let i = 0; i < s.length; i++) {
        let el = document.querySelector(s[i]);
        if (el && el.offsetParent !== null) {
            ['pointerdown','mousedown','mouseup','click'].forEach(evt => {
                try { el.dispatchEvent(new MouseEvent(evt, {bubbles:true, cancelable:true, view:window})); } catch(err){}
            });
            try { el.click(); } catch(err){}
            return "CLICKED_SELECTOR";
        }
    }

    return "NAV_INJECTED";
})();
"""

CHECK_WINGO_READY_JS = """
const hash = window.location.hash || '';
const href = window.location.href || '';
const bodyText = document.body ? document.body.innerText : '';

document.querySelectorAll('.van-dialog__confirm, .dialog-close, .van-popup__close-icon, button[class*="close" i], .van-dialog button').forEach(btn => {
    try { btn.click(); } catch(e){}
});

if (hash.includes('WinGo') && (bodyText.includes('Win Go') || bodyText.includes('30S') || bodyText.includes('Time remaining') || bodyText.includes('অবশিষ্ট'))) {
    return true;
}
return false;
"""

FAST_FETCH_BALANCE_JS = r"""
try {
  let reloadBtn = document.querySelector('.van-icon-replay, .Wallet__balance-icon, [class*="refresh" i]');
  if (reloadBtn) { try { reloadBtn.click(); } catch(e){} }
  function parseNum(s){ if(!s) return null; let m=String(s).replace(/,/g,'').match(/(\d+(?:\.\d{1,2})?)/); if(!m) return null; let v=parseFloat(m[1]); return (!isNaN(v)&&v>=0&&v<10000000)?v:null; }
  let els=document.querySelectorAll('[class*="alance" i], [class*="allet" i]');
  for(let el of els){ if(!el||el.offsetParent===null) continue; let txt=(el.innerText||'').trim(); if(!txt) continue;
    if(/^[৳₹$€£]?\s*[\d,]+(\.\d{1,2})?$/.test(txt)){ let v=parseNum(txt); if(v!==null&&v>0) return v; }
    let m=txt.match(/[৳₹$]\s*([\d,]+(?:\.\d{1,2})?)/); if(m){ let v=parseNum(m[1]); if(v!==null&&v>0) return v; }
  }
  const strictSelectors=['.Wallet__balance-num','.wallet-user-balance','.wallet-balance .num','.header-wallet .balance','.user-wallet-amount','.van-nav-bar__right .wallet-num','[class*="Wallet__balance"]'];
  for(let sel of strictSelectors){ let list=document.querySelectorAll(sel); for(let el of list){ if(!el||el.offsetParent===null) continue; let v=parseNum((el.innerText||'').trim()); if(v!==null&&v>0) return v; } }
  let bodyTxt=document.body?document.body.innerText:'';
  let m2=bodyTxt.match(/Wallet Balance[\s\S]{0,40}?[৳₹$]?\s*([\d,]+(?:\.\d{1,2})?)/i);
  if(m2){ let v=parseNum(m2[1]); if(v!==null&&v>0) return v; }
  let m3=bodyTxt.match(/Balance[\s\S]{0,30}?[৳₹$]\s*([\d,]+(?:\.\d{1,2})?)/i);
  if(m3){ let v=parseNum(m3[1]); if(v!==null&&v>0) return v; }
  let navBar=document.querySelector('.van-nav-bar__right, .van-nav-bar, header');
  if(navBar){ let mm=(navBar.innerText||'').match(/[৳₹$]\s*([\d,]+(?:\.\d{1,2})?)/); if(mm){ let vv=parseNum(mm[1]); if(vv!==null&&vv>0) return vv; } }
} catch(e){}
return 0.0;
"""


PROFILE_BALANCE_JS = r"""
try {
    let txt = document.body.innerText || '';
    let lines = txt.split('\n').map(s => s.trim()).filter(Boolean);
    for (let i = 0; i < lines.length; i++) {
        let l = lines[i];
        if (l.includes('ব্যাল') || l.toLowerCase().includes('balance') || l.includes('ওয়ালেট')) {
            let idxs = [i, i-1, i+1, i-2, i+2];
            for (let j of idxs) {
                if (j >= 0 && j < lines.length) {
                    let m = lines[j].match(/\u09f3\s*([\d,]+\.\d+)/);
                    if (m) {
                        let v = parseFloat(m[1].replace(/,/g, ''));
                        if (!isNaN(v) && v >= 0 && v < 10000000) return v;
                    }
                }
            }
        }
    }
} catch(e){}
return 0.0;
"""

GET_ACTIVE_ROUND_PERIOD_JS = r"""
try {
    let pEl = document.querySelector('.Game__C-title-sub, .Time__C-num, [class*="period" i], [class*="issue" i]');
    if (pEl) {
        let m = (pEl.innerText || '').match(/(\d{10,24})/);
        if (m) return m[1];
    }
    let allTextEls = document.querySelectorAll('div, span, p, h3');
    for (let i = 0; i < allTextEls.length; i++) {
        let t = (allTextEls[i].innerText || '').trim();
        if (/^20\d{10,20}$/.test(t) && allTextEls[i].children.length === 0) {
            return t;
        }
    }
} catch(e){}
return null;
"""

WINGO_INIT_HUD_JS = r"""
(function(){
    let hud = document.getElementById('drx-prediction-hud');
    if (!hud) {
        hud = document.createElement('div');
        hud.id = 'drx-prediction-hud';
        hud.style.cssText = 'position:fixed;top:8px;right:8px;z-index:999999;background:rgba(13,17,23,0.92);border:1px solid #30363d;border-radius:8px;padding:8px;color:#58a6ff;font-family:monospace;text-align:center;box-shadow:0 4px 15px rgba(0,0,0,0.6);width:175px;pointer-events:none;';
        hud.innerHTML = `
            <div style="font-size:10px;font-weight:bold;color:#f0883e;">WINZY-MARTINGALE</div>
            <div id="hud-timer" style="font-size:22px;font-weight:bold;color:#39d353;margin:2px 0;">00:30</div>
            <div id="hud-signal" style="font-size:13px;font-weight:bold;color:#ffffff;">SIGNAL: STANDBY</div>
            <div id="hud-step-info" style="font-size:11px;font-weight:bold;color:#388bfd;margin-top:2px;">STEP: 1/-- | BET: --</div>
            <div id="hud-plan-preview" style="font-size:9px;color:#7ee787;margin-top:2px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap;">PLAN: --</div>
            <div id="hud-rate" style="font-size:10px;color:#8b949e;">CONFIDENCE: --%</div>
            <div id="hud-bst-time" style="font-size:9px;color:#8b949e;margin-top:2px;">BST: --:--:--</div>
        `;
        document.body.appendChild(hud);
    }

    window.__DRX_STATE = window.__DRX_STATE || {
        isRun: true,
        lastPred: null,
        lastAmt: 0,
        lastPeriod: null
    };

    function updateLocalBST() {
        const d = new Date();
        const utc = d.getTime() + (d.getTimezoneOffset() * 60000);
        const nowBst = new Date(utc + (3600000 * 6));
        const seconds = nowBst.getSeconds();
        const remainingSeconds = 30 - (seconds % 30);
        const displaySec = remainingSeconds === 30 ? 0 : remainingSeconds;

        let tEl = document.getElementById("hud-timer");
        if (tEl) tEl.innerText = `00:${String(displaySec).padStart(2, '0')}`;
        
        let cEl = document.getElementById("hud-bst-time");
        if (cEl) {
            let h = String(nowBst.getHours()).padStart(2, '0');
            let m = String(nowBst.getMinutes()).padStart(2, '0');
            let s = String(seconds).padStart(2, '0');
            cEl.innerText = `BST: ${h}:${m}:${s}`;
        }
    }

    if (!window.__DRX_TIMER_INT) {
        window.__DRX_TIMER_INT = setInterval(updateLocalBST, 1000);
    }
    updateLocalBST();
    return "HUD_INITIALIZED";
})();
"""

UPDATE_HUD_TELEMETRY_JS = """
const pred = arguments[0];
const conf = arguments[1];
const stepNum = arguments[2];
const totalSteps = arguments[3];
const betAmt = arguments[4];
const planPreview = arguments[5] || "";

const hudSig = document.getElementById('hud-signal');
const hudRate = document.getElementById('hud-rate');
const hudStep = document.getElementById('hud-step-info');
const hudPlan = document.getElementById('hud-plan-preview');

if (hudSig) {
    hudSig.innerText = "SIGNAL: " + pred;
    if (pred === "BIG") {
        hudSig.style.color = "#f0883e";
    } else if (pred === "SMALL") {
        hudSig.style.color = "#388bfd";
    } else {
        hudSig.style.color = "#ffffff";
    }
}
if (hudRate) {
    hudRate.innerText = "CONFIDENCE: " + conf + "%";
}
if (hudStep) {
    hudStep.innerText = "STEP: " + stepNum + "/" + totalSteps + " | BET: " + betAmt + " BDT";
}
if (hudPlan && planPreview) {
    hudPlan.innerText = "PLAN: " + planPreview;
}
"""

EXECUTE_BIDIRECTIONAL_ORDER_JS = r"""
const targetSide = String(arguments[0] || '').toUpperCase().trim();
const rawAmt = arguments[1];
const betAmount = parseInt(rawAmt) || 1;
const periodId = String(arguments[2] || '');

if (targetSide !== 'BIG' && targetSide !== 'SMALL') {
    return { status: "REJECTED", reason: "INVALID_TARGET_SIDE: " + targetSide };
}

const simClick = (el) => {
    if (!el) return;
    ['pointerdown', 'mousedown', 'touchstart', 'pointerup', 'mouseup', 'touchend', 'click'].forEach(evt => {
        try { el.dispatchEvent(new MouseEvent(evt, { bubbles: true, cancelable: true, view: window })); } catch(e) {}
    });
    if (typeof el.click === 'function') {
        try { el.click(); } catch(e) {}
    }
};

try {
    document.querySelectorAll('.van-dialog, .announcement-box, .bonus-dialog').forEach(el => {
        let cBtn = el.querySelector('.van-dialog__confirm, button');
        if (cBtn) try { cBtn.click(); } catch(e){}
        try { el.remove(); } catch(e){}
    });

    let targetBtn = null;

    if (targetSide === 'BIG') {
        targetBtn = document.querySelector('.Betting__C-foot-b, .bet-btn-big, button[class*="big" i]');
        if (!targetBtn) {
            let allBtns = document.querySelectorAll('button, div[role="button"], span');
            for (let el of allBtns) {
                let t = (el.innerText || '').trim();
                if ((t === 'Big' || t === 'BIG' || t === '大') && el.offsetParent !== null && el.children.length === 0) {
                    targetBtn = el;
                    break;
                }
            }
        }
    } else if (targetSide === 'SMALL') {
        targetBtn = document.querySelector('.Betting__C-foot-s, .bet-btn-small, button[class*="small" i]');
        if (!targetBtn) {
            let allBtns = document.querySelectorAll('button, div[role="button"], span');
            for (let el of allBtns) {
                let t = (el.innerText || '').trim();
                if ((t === 'Small' || t === 'SMALL' || t === '小') && el.offsetParent !== null && el.children.length === 0) {
                    targetBtn = el;
                    break;
                }
            }
        }
    }

    if (!targetBtn) {
        return { status: "FAILED", reason: "TARGET_BUTTON_NOT_FOUND_FOR_" + targetSide };
    }

    simClick(targetBtn);

    setTimeout(() => {
        let inpEl = document.querySelector("input[type='number'], input.van-field__control, .van-stepper__input");
        if (inpEl) {
            inpEl.focus();
            let setter = Object.getOwnPropertyDescriptor(window.HTMLInputElement.prototype, "value")?.set;
            if (setter) {
                setter.call(inpEl, String(betAmount));
            } else {
                inpEl.value = betAmount;
            }
            inpEl.dispatchEvent(new Event('input', { bubbles: true }));
            inpEl.dispatchEvent(new Event('change', { bubbles: true }));
        }

        setTimeout(() => {
            let confirmBtn = document.querySelector('button.bet-amount, button[class*="bet-amount"], .Betting__C-foot-total, .van-button--danger, .van-button--warning, .van-button--primary');
            if (!confirmBtn) {
                let docButtons = document.querySelectorAll('button, div[role="button"]');
                for (let b of docButtons) {
                    let txt = (b.innerText || '').toLowerCase();
                    if ((txt.includes('total amount') || txt.includes('total') || txt.includes('confirm') || txt.includes('bet')) && b.offsetParent) {
                        confirmBtn = b;
                        break;
                    }
                }
            }

            if (confirmBtn) {
                simClick(confirmBtn);
            }

            setTimeout(() => {
                let overlay = document.querySelector('.van-overlay');
                if (overlay) try { overlay.click(); } catch(e){}
            }, 500);

        }, 150);
    }, 120);

    return {
        status: "SUCCESS",
        side: targetSide,
        amount: betAmount,
        period: periodId
    };

} catch(err) {
    return { status: "EXCEPTION", error: err.toString() };
}
"""

CHECK_ROUND_OUTCOME_DOM_JS = r"""
const targetPeriod = String(arguments[0] || '').trim();
const targetPred = String(arguments[1] || '').toUpperCase().trim();

if (!targetPeriod) return { evaluated: false, reason: "NO_TARGET_PERIOD" };

try {
    let rows = document.querySelectorAll(
        '.GameList__C-body-item, .GameList__C-body .van-row, .van-table__row, tr, [class*="record-item" i], [class*="history-item" i]'
    );
    if (!rows || rows.length === 0) {
        rows = document.querySelectorAll('.van-row');
    }

    let targetShort = targetPeriod.length > 4 ? targetPeriod.slice(-4) : targetPeriod;

    for (let i = 0; i < Math.min(rows.length, 20); i++) {
        let r = rows[i];
        let txt = (r.innerText || '').trim();
        if (!txt) continue;

        let isPeriodMatch = false;
        if (txt.includes(targetPeriod)) {
            isPeriodMatch = true;
        } else if (targetShort && txt.includes(targetShort)) {
            isPeriodMatch = true;
        }

        if (isPeriodMatch) {
            let actualSide = null;

            if (/\bbig\b/i.test(txt) || txt.includes('Big') || txt.includes('BIG') || txt.includes('大')) {
                actualSide = 'BIG';
            } else if (/\bsmall\b/i.test(txt) || txt.includes('Small') || txt.includes('SMALL') || txt.includes('小')) {
                actualSide = 'SMALL';
            }

            if (!actualSide) {
                if (r.querySelector('[class*="big" i], .c-big, .is-big')) {
                    actualSide = 'BIG';
                } else if (r.querySelector('[class*="small" i], .c-small, .is-small')) {
                    actualSide = 'SMALL';
                }
            }

            if (!actualSide) {
                let numEl = r.querySelector('.GameList__C-body-num, [class*="num" i], [class*="ball" i], span[class*="number" i]');
                if (numEl) {
                    let n = parseInt((numEl.innerText || '').trim());
                    if (!isNaN(n) && n >= 0 && n <= 9) {
                        actualSide = (n >= 5) ? 'BIG' : 'SMALL';
                    }
                }
            }

            if (!actualSide) {
                let m = txt.match(/\b([0-9])\b/);
                if (m) {
                    let n = parseInt(m[1]);
                    if (n >= 0 && n <= 9) {
                        actualSide = (n >= 5) ? 'BIG' : 'SMALL';
                    }
                }
            }

            if (actualSide) {
                let won = (targetPred === actualSide);
                return {
                    evaluated: true,
                    won: won,
                    actual: actualSide,
                    period: targetPeriod,
                    source: "DOM_MARKET_RECORD"
                };
            }
        }
    }
} catch(e){
    return { evaluated: false, error: e.toString() };
}

return { evaluated: false, reason: "PERIOD_NOT_FOUND_IN_MARKET_YET" };
"""

# ==============================================================================
# WORKER LOGIN FLOW
# ==============================================================================
def execute_worker_login(chat_id, sid, phone, password, login_url, site_name, anim_msg_id):
    _panel_ctrl = _panel_control(chat_id, sid)  # fix103 fail-open if unreachable
    if _panel_ctrl.get("isBlocked") or _panel_ctrl.get("blocked"):
        print("[WORKER] fix103 panel blocked -> login বন্ধ", flush=True)
        emit_event_to_manager("LOGIN_FAILED", {
            "session_id": sid,
            "chat_id": chat_id,
            "site_name": site_name,
            "reason": "Admin Panel থেকে access বন্ধ করা হয়েছে।",
            "anim_msg_id": anim_msg_id
        })
        terminate_session_cleanly(sid)
        return
    for _old_sid, _old in list(active_sessions.items()):  # fix46 stop previous platform
        if _old_sid != sid and _old.get("chat_id") == chat_id:
            _old["is_trading"] = False
            _old["superseded"] = True
            print(f"[WORKER] fix46 previous session stopped site={_old.get('site_name', '')}", flush=True)
            threading.Thread(
                target=terminate_session_cleanly, args=(_old_sid,), daemon=True).start()
    _FIX20_TOKEN['value'] = ''  # fix44 clear previous platform token
    if sid in active_sessions:
        active_sessions[sid]["api_token"] = ""
    print(f"[WORKER] fix44 token cleared for {site_name}", flush=True)
    emit_event_to_manager("PROGRESS_STAGE", {
        "percent": 20,
        "text": "Initializing dedicated low-ram container...",
        "session_id": sid,
        "chat_id": chat_id,
        "site_name": site_name,
        "anim_msg_id": anim_msg_id
    })

    try:
        driver, handle = allocate_session_tab(sid, login_url)
        safe_tab_execute(sid, lambda drv: drv.execute_script(MODAL_AUTO_DISMISSER_JS))
    except Exception as e:
        logger.error(f"Failed to allocate session for {sid}: {e}")
        emit_event_to_manager("LOGIN_FAILED", {
            "session_id": sid,
            "chat_id": chat_id,
            "site_name": site_name,
            "reason": str(e),
            "anim_msg_id": anim_msg_id
        })
        terminate_session_cleanly(sid)
        return

    emit_event_to_manager("PROGRESS_STAGE", {
        "percent": 40,
        "text": "Navigating to platform portal & bypassing guards...",
        "session_id": sid,
        "chat_id": chat_id,
        "site_name": site_name,
        "anim_msg_id": anim_msg_id
    })

    _form = safe_tab_execute(sid, lambda drv: drv.execute_script("return JSON.stringify({url: window.location.href, inputs: Array.from(document.querySelectorAll('input')).map((el,i)=>({i:i, type: el.type, ph: el.placeholder||'', visible: el.offsetParent!==null})), buttons: Array.from(document.querySelectorAll('button')).map((el,i)=>({i:i, txt: (el.innerText||'').trim().slice(0,30), type: el.type||'', visible: el.offsetParent!==null}))});"))
    logger.info(f"[{WORKER_ALIAS}] LOGIN FORM DUMP: {_form}")

    fill_ok = False
    for _ in range(60):
        res = safe_tab_execute(sid, lambda drv: drv.execute_script(AUTO_FILL_AND_CLICK_JS, phone, password))
        if res == "SUCCESS":
            fill_ok = True
            _vals = safe_tab_execute(sid, lambda drv: drv.execute_script("return JSON.stringify(Array.from(document.querySelectorAll('input')).map(el=>el.value.length));"))
            logger.info(f"[{WORKER_ALIAS}] FILL DONE: input value lengths={_vals}")
            time.sleep(0.4)  # fix79 fast login
            break
        time.sleep(0.4)

    if not fill_ok:
        emit_event_to_manager("LOGIN_FAILED", {
            "session_id": sid,
            "chat_id": chat_id,
            "site_name": site_name,
            "reason": "Login form not found or timed out.",
            "anim_msg_id": anim_msg_id
        })
        terminate_session_cleanly(sid)
        return

    emit_event_to_manager("PROGRESS_STAGE", {
        "percent": 60,
        "text": "Submitting encrypted authentication credentials...",
        "session_id": sid,
        "chat_id": chat_id,
        "site_name": site_name,
        "anim_msg_id": anim_msg_id
    })

    login_status = "PENDING"
    err_detail = ""
    for _ in range(35):
        res = safe_tab_execute(sid, lambda drv: drv.execute_script(CHECK_LOGIN_STATUS_JS))
        if isinstance(res, dict):
            if res.get("status") == "SUCCESS":
                login_status = "SUCCESS"
                break
            elif res.get("status") == "CONFIRM_CLICKED":
                time.sleep(1.0)
                continue
            elif res.get("status") == "ERROR":
                login_status = "ERROR"
                err_detail = res.get("message", "Invalid credentials")
                break
        time.sleep(0.4)

    if safe_tab_execute(sid, lambda drv: drv.execute_script("return !!(localStorage.getItem('token') || sessionStorage.getItem('token'));")):
        login_status = "SUCCESS"

    logger.info(f"[{WORKER_ALIAS}] Login check finished: status={login_status} err={err_detail}")
    if login_status != "SUCCESS":
        terminate_session_cleanly(sid)
        emit_event_to_manager("LOGIN_FAILED", {
            "session_id": sid,
            "chat_id": chat_id,
            "site_name": site_name,
            "reason": err_detail or "Still on login page after 14s - number/password wrong, or login button not clicked (Bengali form)",
            "anim_msg_id": anim_msg_id
        })
        return

    if login_status == "ERROR":
        terminate_session_cleanly(sid)
        emit_event_to_manager("LOGIN_FAILED", {
            "session_id": sid,
            "chat_id": chat_id,
            "site_name": site_name,
            "reason": err_detail,
            "anim_msg_id": anim_msg_id
        })
        return

    emit_event_to_manager("PROGRESS_STAGE", {
        "percent": 80,
        "text": "Dismissing announcements & securing session token...",
        "session_id": sid,
        "chat_id": chat_id,
        "site_name": site_name,
        "anim_msg_id": anim_msg_id
    })

    safe_tab_execute(sid, lambda drv: drv.execute_script(MODAL_AUTO_DISMISSER_JS))
    time.sleep(0.2)  # fix79

    emit_event_to_manager("PROGRESS_STAGE", {
        "percent": 100,
        "text": "Authentication verified! Ready for trade setup.",
        "session_id": sid,
        "chat_id": chat_id,
        "site_name": site_name,
        "anim_msg_id": anim_msg_id
    })
    time.sleep(0.4)

    emit_event_to_manager("LOGIN_SUCCESS", {
        "session_id": sid,
        "chat_id": chat_id,
        "site_name": site_name,
        "phone": phone,
        "worker_id": NODE_ID,
        "anim_msg_id": anim_msg_id,
        "screenshot_b64": _fix28_capture_shot(active_sessions.get(sid, {}), navigate=False, overlay=False)
    })

def execute_worker_prepare_wingo(chat_id, sid, wingo_url, site_name):
    sess = active_sessions.get(sid)
    if not sess:
        return
    # fix10b: real balance lives on profile /#/main, Wingo wallet stays 0.00
    profile_bal = 0.0
    try:
        base_url = wingo_url.split('/#/')[0]
        safe_tab_execute(sid, lambda drv: drv.get(base_url + "/#/main"))
        time.sleep(1.5)  # fix79 fast profile
        _pb = safe_tab_execute(sid, lambda drv: drv.execute_script(PROFILE_BALANCE_JS))
        if not _pb:  # fix105 profile balance retry once
            time.sleep(1.0)
            _pb = safe_tab_execute(sid, lambda drv: drv.execute_script(PROFILE_BALANCE_JS))
        if _pb:
            profile_bal = float(_pb)
        print(f"[WORKER] PROFILE BALANCE: {profile_bal}", flush=True)
    except Exception as _e:
        print(f"[WORKER] PROFILE BALANCE FAILED: {_e}", flush=True)

    verified = bool(safe_tab_execute(sid, lambda drv: _fix36_ui_open_wingo(drv, wingo_url.split("/#/")[0]), timeout=60.0))
    is_ready = safe_tab_execute(sid, lambda drv: drv.execute_script(CHECK_WINGO_READY_JS))
    cur_url = safe_tab_execute(sid, lambda drv: drv.current_url)
    logger.info(f"[{WORKER_ALIAS}] WINGO NAV try 1: ready={is_ready} url={cur_url}")
    # fix32 Wingo page photo: nav-এর আগেই lottery token/storage বসাও।
    try:
        _fix32_tok = _fix17_fetch_lottery_token(sid)
        if _fix32_tok:
            sess["api_token"] = _fix32_tok
            # fix34 permanent auto-refresh token: original Token expired থাকে,
            # GetBalance response-এর refreshed token-ই browser-এ বসবে।
            _fix21_refresh_api_balance(sess)
            sess["api_token"] = _fix20_current_token(sess.get("api_token") or "")
            _fix32_len = safe_tab_execute(
                sid, lambda drv: _fix32_install_lottery_storage(drv, sess))
            print(f"[WORKER] fix34 refreshed ar_token installed len={_fix32_len}", flush=True)
            _fix33_hand_token_to_panel(sess)
    except Exception as _fix32_e:
        print(f"[WORKER] fix32 token install failed: {type(_fix32_e).__name__}", flush=True)

    if verified and is_ready:
        # fix54 token install-এর পর page home-এ ফিরতে পারে; UI route দিয়ে
        # আবার Wingo page খুলে photo নাও
        sess["wingo_shot"] = _fix28_capture_shot(sess, navigate=False, overlay=True)  # fix81 fast ready
    safe_tab_execute(sid, lambda drv: drv.execute_script("if (window.__SWEEPER_INTERVAL) { clearInterval(window.__SWEEPER_INTERVAL); window.__SWEEPER_INTERVAL = null; }"))
    current_bal = 0.0
    _fix54_api_bal = None
    try:
        _fix27_tok = sess.get("api_token") or _fix17_fetch_lottery_token(sid)  # fix79 reuse token
        if _fix27_tok:
            sess["api_token"] = _fix27_tok
            _fix54_api_bal = _fix21_refresh_api_balance(sess)
            if _fix54_api_bal is not None:
                current_bal = float(_fix54_api_bal)
                print(f"[WORKER] API BALANCE FOR WINGO_READY: {current_bal}", flush=True)
    except Exception as _fix27_e:
        print(f"[WORKER] API BALANCE READY FAILED: {type(_fix27_e).__name__}", flush=True)
    if _fix54_api_bal is None:
        # fix54 API fail হলেই কেবল DOM/profile fallback
        for _ in range(3 if profile_bal > 0 else 25):
            bal = safe_tab_execute(sid, lambda drv: drv.execute_script(FAST_FETCH_BALANCE_JS))
            _burl = safe_tab_execute(sid, lambda drv: drv.current_url)
            logger.info(f"[{WORKER_ALIAS}] Balance fetch try: bal={bal} url={_burl}")
            if bal and float(bal) > 0:
                current_bal = float(bal)
                break
            time.sleep(1.0)
        if profile_bal > 0:
            current_bal = float(profile_bal)
    print(f"[WORKER] FINAL BALANCE FOR WINGO_READY: {current_bal} (profile={profile_bal})", flush=True)
    sess["current_balance"] = current_bal
    sess["cur_bal"] = current_bal
    sess["last_bal_ts"] = time.time()
    logger.info(f"[{WORKER_ALIAS}] Final balance for WINGO_READY: {current_bal}")
    if current_bal == 0:
        try:
            _txt = safe_tab_execute(sid, lambda drv: drv.execute_script("return (document.body ? document.body.innerText : '').slice(0, 600)"))
            _url = safe_tab_execute(sid, lambda drv: drv.current_url)
            logger.info(f"[{WORKER_ALIAS}] PAGE TEXT DUMP: {_txt}")
            logger.info(f"[{WORKER_ALIAS}] PAGE URL: {_url}")
        except Exception:
            pass
    safe_tab_execute(sid, lambda drv: drv.execute_script(MODAL_AUTO_DISMISSER_JS))
    if active_sessions.get(sid) is not sess:  # fix46 superseded prepare
        print("[WORKER] fix46 prepare superseded; WINGO_READY skipped", flush=True)
        return
    sess["wingo_ready_done"] = True  # fix82
    emit_event_to_manager("WINGO_READY", {
        "session_id": sid,
        "chat_id": chat_id,
        "site_name": site_name,
        "live_balance": current_bal,
        "screenshot_b64": sess.get("wingo_shot") or _fix28_capture_shot(sess, navigate=True)
    })

# ==============================================================================
# AUTOMATED TRADING LOOP (CONTINUOUS UNINTERRUPTED 30S TRADING ENGINE)
# ==============================================================================
def worker_monitor_trading_loop(chat_id, sid, site_name):
    sess = active_sessions.get(sid)
    if not sess:
        return

    logger.info(f"[{WORKER_ALIAS}] Launching continuous Python trading monitor for session: {sid}")

    safe_tab_execute(sid, lambda drv: drv.execute_script(WINGO_INIT_HUD_JS))

    # fix33: prepare-এর token reuse করো; আবার login/token fetch নয়।
    _tok = _fix20_current_token(sess.get("api_token") or "")
    if not _tok:
        _tok = _fix17_fetch_lottery_token(sid)
    if _tok:
        sess["api_token"] = _tok
        _fix21_refresh_api_balance(sess)
        sess["api_token"] = _fix20_current_token(sess.get("api_token") or "")
        safe_tab_execute(sid, lambda drv: _fix32_install_lottery_storage(drv, sess))
        _fix33_hand_token_to_panel(sess)
        print(f"[WORKER] fix34 refreshed API TOKEN OK (len={len(sess['api_token'])})", flush=True)
    else:
        print("[WORKER] fix33 API TOKEN NOT FOUND (API bet skip হবে)", flush=True)

    initial_bal = float(sess.get("start_bal", 0.0))
    # fix27 API balance ready: plan বানানোর আগে আসল API balance নাও।
    try:
        _fix27_initial = _fix21_refresh_api_balance(sess)
        if _fix27_initial is not None:
            initial_bal = float(_fix27_initial)
            sess["start_bal"] = initial_bal
            sess["cur_bal"] = initial_bal
            sess["current_balance"] = initial_bal
            print(f"[WORKER] API INITIAL BALANCE: {initial_bal}", flush=True)
    except Exception:
        pass
    if initial_bal <= 0:
        fresh_b = safe_tab_execute(sid, lambda drv: drv.execute_script(FAST_FETCH_BALANCE_JS))
        initial_bal = float(fresh_b or 0.0)
        sess["start_bal"] = initial_bal
        sess["cur_bal"] = initial_bal
        sess["current_balance"] = initial_bal
        sess["last_bal_ts"] = time.time()

    # fix70: user-এর selected TARGET/STEPS-ই ব্যবহার হবে।
    total_steps = max(2, min(10, int(sess.get("total_steps") or 5)))  # fix70
    target_profit = float(sess.get("target_profit") or 0.0)  # fix72
    target_goal = float(sess.get("target_goal") or 0.0)  # fix72
    if target_goal > initial_bal > 0:  # fix72
        target_profit = round(target_goal - initial_bal, 2)
    elif target_profit > 0 and initial_bal > 0:  # fix72
        target_goal = round(initial_bal + target_profit, 2)
    elif initial_bal > 0:  # fix72
        target_profit = round(initial_bal * 0.10, 2)
        target_goal = round(initial_bal + target_profit, 2)
    sess["total_steps"] = total_steps  # fix70
    sess["target_goal"] = target_goal  # fix70
    sess["target_profit"] = target_profit  # fix70
    _fix72_plan = _fix59_small_balance_plan(  # fix72
        initial_bal, total_steps, target_goal=target_goal, step=1)
    _fix72_profits = _fix71_cycle_profits(_fix72_plan)  # fix72
    _fix72_cycle_profit = min(_fix72_profits) if _fix72_profits else 0.0  # fix72
    _fix72_est_cycles = (  # fix72
        int(math.ceil(target_profit / _fix72_cycle_profit))
        if target_profit > 0 and _fix72_cycle_profit > 0 else 0
    )
    print(
        f"[WORKER] fix72 OLD_STYLE_CONSECUTIVE_PLAN balance={initial_bal:.2f} "
        f"target_profit={target_profit:.2f} target={target_goal:.2f} "
        f"steps={total_steps} plan={_fix72_plan} plan_total={sum(_fix72_plan)} "
        f"cycle_profit={_fix72_profits} est_cycles={_fix72_est_cycles} "
        f"compressed={_fix72_cycle_profit <= 0}",
        flush=True,
    )  # fix72

    martingale_meta = calculate_html_martingale_steps(  # fix72
        initial_bal, total_steps, target_goal=target_goal, step=1)
    locked_plan = martingale_meta["int_steps"]
    float_plan = martingale_meta["float_steps"]
    step_details = martingale_meta["step_details"]
    step_summary_text = martingale_meta["step_summary_text"]

    sess["step_plan"] = locked_plan
    sess["step_plan_floats"] = float_plan
    sess["step_details"] = step_details
    sess["step_summary_text"] = step_summary_text

    if not locked_plan:
        _fix71_reason = (  # fix72
            "PLAN_NOT_POSSIBLE" if initial_bal >= 10 else "STOP_LOW_BALANCE")
        print(
            f"[WORKER] fix72 {_fix71_reason} balance={initial_bal:.2f} "
            f"steps={total_steps} plan=[]",
            flush=True)  # fix72
        sess["is_trading"] = False
        firebase_sync_http(f"user_tasks/{chat_id}/{sid}", "PUT", {
            "chat_id": chat_id,
            "session_id": sid,
            "site_name": site_name,
            "status": _fix71_reason,  # fix71
            "start_balance": initial_bal,
            "current_balance": initial_bal,
            "target_amount": target_goal,
            "step": 1,
            "total_steps": total_steps,
            "step_plan": [],
            "step_plan_floats": float_plan,
            "step_summary_text": step_summary_text,
            "wins": 0,
            "losses": 0,
            "currency": "BDT",
            "updated_at_bst": bst_now().strftime("%Y-%m-%d %H:%M:%S BST"),
        })
        emit_event_to_manager("STOP_LOSS", {
            "session_id": sid,
            "chat_id": chat_id,
            "site_name": site_name,
            "reason": _fix71_reason,  # fix71
            "start_balance": initial_bal,
            "final_balance": initial_bal,
            "wins": 0,
            "losses": 0,
        })
        terminate_session_cleanly(sid)
        return

    state = {
        "step_idx": 0,
        "locked_plan": locked_plan,
        "float_plan": float_plan,
        "wins": 0,
        "losses": 0,
        "cur_w_streak": 0,
        "cur_l_streak": 0,
        "max_w_streak": 0,
        "max_l_streak": 0,
        "trades_done": 0,
        "last_bet_period": None,
        "last_bet_side": None,
        "last_bet_amount": 0,
        "last_bet_cycle": 0,
        "last_evaluated_period": None,
        "pre_bet_balance": initial_bal,
        "last_cycle_dispatched": None,
        "fix56_cycle_bust": False,
        "fix56_stop_reason": None,
        "fix56_last_skip_key": None
    }

    loop_tick = 0
    last_synced_state = {}

    _panel_last_check = 0.0  # fix103
    while sess.get("is_trading", False):
        loop_tick += 1
        enforce_low_ram_guard()

        # fix103: প্রতি cycle-এ (5s throttle, bet window আটকাবে না) panel
        # control check + live session POST। Unreachable হলে fail-open।
        if time.time() - _panel_last_check >= 5.0:
            _panel_last_check = time.time()
            _panel_ctrl = _panel_control(chat_id, sid)
            if (_panel_ctrl.get("isBlocked") or _panel_ctrl.get("blocked")
                    or _panel_ctrl.get("stopTrading")
                    or _panel_ctrl.get("stop_trading")):
                print("[WORKER] fix103 panel blocked/stop -> trading বন্ধ",
                      flush=True)
                sess["is_trading"] = False
                _panel_sync_http("/api/bot/ack", "POST", {
                    "sessionId": str(sid), "chatId": chat_id,
                    "action": "STOP_TRADING", "acknowledged": True,
                    "worker": NODE_ID, "lastActiveAt": time.time()})
                terminate_session_cleanly(sid)
                return
            threading.Thread(
                target=_panel_post_session,
                args=(chat_id, sid, dict(sess), site_name, dict(state)),
                daemon=True).start()

        def _check_logout(drv):
            return drv.execute_script("""
                const hash = window.location.hash || '';
                const href = window.location.href || '';
                if (hash.includes('login') || href.includes('/login')) return "LOGGED_OUT_URL";
                const bodyText = document.body ? document.body.innerText : '';
                if (bodyText.includes('Token has expired') || 
                    bodyText.includes('please login again') || 
                    bodyText.includes('already logged in') ||
                    bodyText.includes('somewhere else') ||
                    bodyText.includes('Error: 147') ||
                    bodyText.includes('frozen')) {
                    return "LOGGED_OUT_MSG";
                }
                const token = localStorage.getItem('token') || localStorage.getItem('token_str') || sessionStorage.getItem('token');
                if (!token && !hash.includes('WinGo')) return "TOKEN_LOST";
                return null;
            """)

        logout_reason = safe_tab_execute(sid, _check_logout)
        if logout_reason:
            logger.warning(f"Session {sid} logged out detected! Reason: {logout_reason}")
            emit_event_to_manager("ACCOUNT_LOGGED_OUT", {
                "session_id": sid,
                "chat_id": chat_id,
                "site_name": site_name,
                "reason": logout_reason,
                "message": "⚠ আপনার অ্যাকাউন্টটি অন্য ডিভাইসে লগইন করার কারণে এই সেশনটি বন্ধ হয়েছে।"
            })
            terminate_session_cleanly(sid)
            break

        now_bst = bst_now()
        seconds = now_bst.second
        remaining_seconds = 30 - (seconds % 30)
        current_cycle = int(time.time() // 30)

        # fix15: bet window খোলার আগেই Wingo page-এ ফিরে যাও (prepare-এর মতো retry loop)
        if False and 21 <= remaining_seconds <= 29 and state.get("fix12_nav_cycle") != current_cycle:
            _fix12_u = safe_tab_execute(sid, lambda drv: drv.current_url)
            if _fix12_u and "WinGo" not in str(_fix12_u):
                logger.info(f"[WORKER] FIX15 PRE-NAV TO WINGO from {_fix12_u}")
                _fix15_ok = False
                for _nt in range(4):
                    safe_tab_execute(sid, lambda drv: drv.execute_script(MODAL_AUTO_DISMISSER_JS))
                    safe_tab_execute(sid, lambda drv: drv.execute_script(WINGO_PERSISTENT_NAV_JS, sess.get("wingo_url")))
                    time.sleep(1.5)
                    _fix15_ok = safe_tab_execute(sid, lambda drv: drv.execute_script(CHECK_WINGO_READY_JS))
                    if _fix15_ok:
                        break
                    time.sleep(0.6)
                if not _fix15_ok:
                    safe_tab_execute(sid, lambda drv: drv.get(sess.get("wingo_url")))
                    time.sleep(2.0)
                    _fix15_ok = safe_tab_execute(sid, lambda drv: drv.execute_script(CHECK_WINGO_READY_JS))
                if not _fix15_ok:
                    logger.info(f"[WORKER] FIX16 PRE-NAV LOTTERY CLICK")
                    safe_tab_execute(sid, lambda drv: drv.execute_script("""
                        for (let el of document.querySelectorAll('a, div, span, button')) {
                            let tx = (el.innerText || '').trim();
                            if (tx === 'Lottery' || tx === 'লটারি' || tx === 'গেমস') {
                                try { el.click(); } catch(e){}
                                break;
                            }
                        }
                    """))
                    time.sleep(3.0)
                    safe_tab_execute(sid, lambda drv: drv.execute_script(WINGO_PERSISTENT_NAV_JS, sess.get("wingo_url")))
                    time.sleep(3.0)
                state["fix12_nav_cycle"] = current_cycle

        # রেজাল্ট চেক ও উইন/লস
        if state["last_bet_period"] and state["last_evaluated_period"] != state["last_bet_period"]:
            bet_cycle = state.get("last_bet_cycle", 0)
            round_ended = (current_cycle > bet_cycle) if bet_cycle > 0 else (remaining_seconds >= 20)

            if round_ended:
                target_period = state["last_bet_period"]
                target_side = state["last_bet_side"]

                is_evaluated = False
                round_won = False
                eval_source = "NONE"
                actual_market_side = None

                # fix21: আসল draw history দিয়ে এই issue-র result মেলাও।
                if time.time() - float(state.get("fix21_last_result_check", 0) or 0) >= 2:
                    state["fix21_last_result_check"] = time.time()
                    _fix21_actual = _fix21_fetch_result_side(target_period)
                    if _fix21_actual in ("BIG", "SMALL"):
                        actual_market_side = _fix21_actual
                        round_won = (target_side == _fix21_actual)
                        is_evaluated = True
                        eval_source = f"FIX21_HISTORY_{_fix21_actual}"
                if not is_evaluated and remaining_seconds <= 18:
                    _fix21_bal = _fix21_refresh_api_balance(sess)
                    if (_fix21_bal is not None and state.get("pre_bet_balance", 0) > 0
                            and state.get("last_bet_amount", 0) > 0):
                        _fix21_diff = _fix21_bal - float(state["pre_bet_balance"])
                        round_won = _fix21_diff >= -(float(state["last_bet_amount"]) * 0.15)
                        is_evaluated = True
                        eval_source = "FIX21_API_BALANCE"

                dom_eval = safe_tab_execute(
                    sid,
                    lambda drv: drv.execute_script(CHECK_ROUND_OUTCOME_DOM_JS, target_period, target_side),
                    timeout=3.0
                )
                if isinstance(dom_eval, dict) and dom_eval.get("evaluated"):
                    round_won = bool(dom_eval.get("won"))
                    actual_market_side = dom_eval.get("actual")
                    is_evaluated = True
                    eval_source = f"MARKET_DOM_{actual_market_side}"

                if not is_evaluated:
                    live_api_data = python_fetch_live_prediction(timeout=2.0, source="history")  # fix63
                    if live_api_data and live_api_data.get("history"):
                        for hist_item in live_api_data["history"]:
                            hp = str(hist_item.get("period") or hist_item.get("pid") or hist_item.get("issue") or "").strip()
                            if hp == target_period or (len(target_period) >= 4 and len(hp) >= 4 and (hp.endswith(target_period[-4:]) or target_period.endswith(hp[-4:]))):
                                actual_sz = str(hist_item.get("actual_size") or hist_item.get("size") or "").upper().strip()
                                status_str = str(hist_item.get("status") or "").upper().strip()

                                if actual_sz in ["BIG", "SMALL"]:
                                    actual_market_side = actual_sz
                                    round_won = (target_side == actual_sz)
                                    is_evaluated = True
                                    eval_source = f"MARKET_API_{actual_sz}"
                                    break
                                elif status_str in ["WIN", "LOSS"]:
                                    round_won = (status_str == "WIN")
                                    is_evaluated = True
                                    eval_source = f"API_STATUS_{status_str}"
                                    break

                if not is_evaluated and remaining_seconds <= 20:
                    fresh_bal = safe_tab_execute(sid, lambda drv: drv.execute_script(FAST_FETCH_BALANCE_JS))
                    if fresh_bal and float(fresh_bal) > 0:
                        sess["cur_bal"] = float(fresh_bal)
                        sess["current_balance"] = float(fresh_bal)
                        sess["last_bal_ts"] = time.time()

                    if sess["cur_bal"] > 0 and state["pre_bet_balance"] > 0:
                        diff = sess["cur_bal"] - state["pre_bet_balance"]
                        if diff >= -(state["last_bet_amount"] * 0.15):
                            round_won = True
                            is_evaluated = True
                            eval_source = "BALANCE_CONFIRMED_GAIN"
                        else:
                            round_won = False
                            is_evaluated = True
                            eval_source = "BALANCE_CONFIRMED_LOSS"

                if is_evaluated:
                    state["last_evaluated_period"] = target_period
                    _fix21_refresh_api_balance(sess)

                    if round_won:
                        state["wins"] += 1
                        state["cur_w_streak"] += 1
                        state["cur_l_streak"] = 0
                        if state["cur_w_streak"] > state["max_w_streak"]:
                            state["max_w_streak"] = state["cur_w_streak"]

                        state["step_idx"] = 0
                    else:
                        state["losses"] += 1
                        state["cur_l_streak"] += 1
                        state["cur_w_streak"] = 0
                        if state["cur_l_streak"] > state["max_l_streak"]:
                            state["max_l_streak"] = state["cur_l_streak"]
                        pass  # fix97 no stop after 2 losses; selected steps continue

                        if state["step_idx"] >= len(state["locked_plan"]) - 1:
                            state["fix56_cycle_bust"] = True
                        if state["step_idx"] < len(state["locked_plan"]) - 1:
                            state["step_idx"] += 1
                        else:
                            state["step_idx"] = 0
                    # fix23: cycle শেষ হলে real balance দিয়ে নতুন plan বানাও।
                    if state["step_idx"] == 0:
                        _fix23_bal = float(sess.get("cur_bal") or sess.get("current_balance") or 0.0)
                        if _fix23_bal >= 1:
                            _fix23_meta = calculate_html_martingale_steps(  # fix72
                                _fix23_bal, total_steps, target_goal=target_goal, step=1)
                            state["locked_plan"] = _fix23_meta["int_steps"]
                            state["float_plan"] = _fix23_meta["float_steps"]
                            if not state["locked_plan"] and not (
                                    target_goal > 0 and _fix23_bal >= target_goal):
                                state["fix56_stop_reason"] = "STOP_LOW_BALANCE"  # fix72
                                print(
                                    f"[WORKER] fix72 STOP_LOW_BALANCE "
                                    f"balance={_fix23_bal:.2f} steps={total_steps} plan=[]",
                                    flush=True)  # fix72
                            sess["step_plan"] = _fix23_meta["int_steps"]
                            sess["step_plan_floats"] = _fix23_meta["float_steps"]
                            sess["step_details"] = _fix23_meta["step_details"]
                            sess["step_summary_text"] = _fix23_meta["step_summary_text"]
                            print(f"[WORKER] PLAN UPDATED: balance={_fix23_bal:.2f} "
                                  f"target={target_goal:.2f} steps={total_steps} "
                                  f"plan={state['locked_plan']}", flush=True)
                            if target_goal > 0 and _fix23_bal >= target_goal:
                                print(f"[WORKER] TARGET REACHED: balance={_fix23_bal:.2f} "
                                      f"target={target_goal:.2f} (AUTO STOP)", flush=True)
                    _fix21_sync_stats(sess, state, chat_id, sid, site_name)
                    print(f"[WORKER] RESULT {'WIN' if round_won else 'LOSS'}: "
                          f"issue={target_period} bet={target_side} "
                          f"actual={actual_market_side} balance={float(sess.get('cur_bal') or 0):.2f} "
                          f"wins={state['wins']} losses={state['losses']} "
                          f"step={state['step_idx'] + 1} source={eval_source}", flush=True)

        # fix56 stop-loss: pending bet-এর result না আসা পর্যন্ত stop নয়।
        _fix56_pending = bool(
            state.get("last_bet_period")
            and state.get("last_evaluated_period") != state.get("last_bet_period"))
        _fix56_reason = state.get("fix56_stop_reason") or _fix56_stop_reason(
            sess.get("start_bal"), sess.get("cur_bal"),
            cycle_bust=state.get("fix56_cycle_bust"),
            plan=state.get("locked_plan"),
            pending_bet=_fix56_pending)  # fix59
        if _fix56_reason:
            _fix56_start = float(sess.get("start_bal") or 0)
            _fix56_final = float(sess.get("cur_bal") or 0)
            print(
                f"[WORKER] fix56 {_fix56_reason} start={_fix56_start:.2f} "
                f"balance={_fix56_final:.2f} wins={state['wins']} "
                f"losses={state['losses']} AUTO STOP",
                flush=True)
            sess["is_trading"] = False
            firebase_sync_http(f"user_tasks/{chat_id}/{sid}", "PUT", {
                "chat_id": chat_id,
                "session_id": sid,
                "site_name": site_name,
                "status": _fix56_reason,
                "start_balance": _fix56_start,
                "current_balance": _fix56_final,
                "target_amount": target_goal,
                "step": state["step_idx"] + 1,
                "total_steps": total_steps,
                "step_plan": state["locked_plan"],
                "step_plan_floats": state["float_plan"],
                "step_summary_text": step_summary_text,
                "wins": state["wins"],
                "losses": state["losses"],
                "currency": "BDT",
                "updated_at_bst": bst_now().strftime("%Y-%m-%d %H:%M:%S BST"),
            })
            emit_event_to_manager("STOP_LOSS", {
                "session_id": sid,
                "chat_id": chat_id,
                "site_name": site_name,
                "reason": _fix56_reason,
                "start_balance": _fix56_start,
                "final_balance": _fix56_final,
                "wins": state["wins"],
                "losses": state["losses"],
            })
            terminate_session_cleanly(sid)
            break

        # টার্গেট চেক
        live_b = sess.get("cur_bal", 0.0)
        start_b = sess.get("start_bal", 0.0)

        if target_goal > 0 and live_b >= target_goal and start_b > 0:
            sess["is_trading"] = False

            firebase_sync_http(f"user_tasks/{chat_id}/{sid}", "PUT", {
                "chat_id": chat_id,
                "session_id": sid,
                "site_name": site_name,
                "status": "COMPLETED",
                "start_balance": start_b,
                "current_balance": live_b,
                "target_amount": target_goal,
                "step": state["step_idx"] + 1,
                "total_steps": total_steps,
                "step_plan": state["locked_plan"],
                "step_plan_floats": state["float_plan"],
                "step_summary_text": step_summary_text,
                "wins": state["wins"],
                "losses": state["losses"],
                "currency": "BDT",
                "updated_at_bst": bst_now().strftime("%Y-%m-%d %H:%M:%S BST")
            })

            emit_event_to_manager("TARGET_ACHIEVED", {
                "session_id": sid,
                "chat_id": chat_id,
                "site_name": site_name,
                "start_balance": start_b,
                "final_balance": live_b,
                "wins": state["wins"],
                "losses": state["losses"]
            })
            terminate_session_cleanly(sid)
            break

        # ট্রেড ডিসপ্যাচ
        if 8 <= remaining_seconds <= 20 and state["last_cycle_dispatched"] != current_cycle:
            # fix21: আগের result history/API balance দিয়ে উপরে evaluate হবে।
            # এখানে DOM 0 দেখে Wins/Losses বাদ দেওয়া যাবে না।
            pass

            state["last_cycle_dispatched"] = current_cycle

            # fix15: bet-এর আগে Wingo page-এ ফিরে যাও (prepare-এর মতো retry loop)
            _fix12_url = safe_tab_execute(sid, lambda drv: drv.current_url)
            if False and _fix12_url and "WinGo" not in str(_fix12_url):
                logger.info(f"[WORKER] FIX15 NAV BACK TO WINGO from {_fix12_url}")
                _fix15_ok = False
                for _nt in range(3):
                    safe_tab_execute(sid, lambda drv: drv.execute_script(MODAL_AUTO_DISMISSER_JS))
                    safe_tab_execute(sid, lambda drv: drv.execute_script(WINGO_PERSISTENT_NAV_JS, sess.get("wingo_url")))
                    time.sleep(1.5)
                    _fix15_ok = safe_tab_execute(sid, lambda drv: drv.execute_script(CHECK_WINGO_READY_JS))
                    if _fix15_ok:
                        break
                    time.sleep(0.6)
                if not _fix15_ok:
                    safe_tab_execute(sid, lambda drv: drv.get(sess.get("wingo_url")))
                    time.sleep(2.0)
                    _fix15_ok = safe_tab_execute(sid, lambda drv: drv.execute_script(CHECK_WINGO_READY_JS))
                if not _fix15_ok:
                    # fix16: Lottery tab click (prepare-এর ৩য় fallback) — UI দিয়ে Wingo-তে যাও
                    logger.info(f"[WORKER] FIX16 LOTTERY TAB CLICK")
                    safe_tab_execute(sid, lambda drv: drv.execute_script("""
                        for (let el of document.querySelectorAll('a, div, span, button')) {
                            let tx = (el.innerText || '').trim();
                            if (tx === 'Lottery' || tx === 'লটারি' || tx === 'গেমস') {
                                try { el.click(); } catch(e){}
                                break;
                            }
                        }
                    """))
                    time.sleep(3.0)
                    safe_tab_execute(sid, lambda drv: drv.execute_script(WINGO_PERSISTENT_NAV_JS, sess.get("wingo_url")))
                    time.sleep(3.0)
                    _fix15_ok = safe_tab_execute(sid, lambda drv: drv.execute_script(CHECK_WINGO_READY_JS))
                _fix15_u = safe_tab_execute(sid, lambda drv: drv.current_url)
                logger.info(f"[WORKER] FIX16 AFTER NAV url={_fix15_u} ready={_fix15_ok}")

            if not sess.get("is_trading"):  # fix46 STOP-এর পর bet নয়
                print("[WORKER] fix46 monitor stopped before bet", flush=True)
                break
            pred_data = python_fetch_live_prediction(
                step=state.get("step_idx", 0) + 1,
                balance=sess.get("cur_bal") or sess.get("current_balance") or 30,
                steps=total_steps, target=target_goal, source="worker")  # fix63
            if pred_data and not pred_data.get("prediction"):
                _fix56_skip_key = (
                    pred_data.get("period"), pred_data.get("action"),
                    pred_data.get("pattern"))
                if state.get("fix56_last_skip_key") != _fix56_skip_key:
                    state["fix56_last_skip_key"] = _fix56_skip_key
                    print(
                        f"[WORKER] fix56 SIGNAL SKIP "
                        f"action={pred_data.get('action')} "
                        f"pattern={pred_data.get('pattern')}",
                        flush=True)
            elif pred_data and pred_data.get("prediction"):
                signal_side = pred_data["prediction"]
                confidence = pred_data["confidence"]
                print(
                    f"[WORKER] fix74 SIGNAL {signal_side} period={pred_data.get('period')} "
                    f"pattern={pred_data.get('pattern')} "
                    f"confidence={confidence}",
                    flush=True)
                api_period = pred_data.get("period")

                dom_period = safe_tab_execute(sid, lambda drv: drv.execute_script(GET_ACTIVE_ROUND_PERIOD_JS))
                active_period = str(api_period or dom_period or f"ROUND_{current_cycle}").strip()

                if state["last_bet_period"] != active_period:
                    idx = min(state["step_idx"], len(state["locked_plan"]) - 1)
                    stake_amount = state["locked_plan"][idx]

                    # fix18: API bet আসল issue দিয়ে (GetPanel)। phase Betting
                    # না হলে বা issue না পেলে bet পাঠানো হয় না।
                    _api_tok = _fix20_current_token(sess.get("api_token") or '')
                    if _api_tok:
                        try:
                            _issue, _phase, _remain = _fix18_current_issue(_api_tok)
                            if not _issue:
                                print(f"[WORKER] API BET SKIP: GetPanel issue পাওয়া যায়নি phase={_phase}", flush=True)
                            elif _phase != 'Betting':
                                print(f"[WORKER] API BET SKIP: issue={_issue} phase={_phase} remain={_remain}s", flush=True)
                            elif 0 <= _remain < 3:
                                print(f"[WORKER] API BET SKIP: issue={_issue} phase={_phase} remain={_remain}s (দেরি হয়ে গেছে)", flush=True)
                            elif api_period and str(api_period) != str(_issue):  # fix74
                                print(f"[WORKER] fix74 SIGNAL PERIOD MISMATCH signal={api_period} issue={_issue}", flush=True)
                            elif state["last_bet_period"] == _issue or sess.get("fix19_last_attempt_issue") == _issue:
                                print(f"[WORKER] API BET SKIP: issue={_issue} আগেই attempt হয়েছে", flush=True)
                            else:
                                _fix21_pre_bal = _fix21_refresh_api_balance(sess)
                                if _fix21_pre_bal is not None:
                                    state["pre_bet_balance"] = float(_fix21_pre_bal)
                                elif sess.get("cur_bal") and float(sess["cur_bal"]) > 0:
                                    state["pre_bet_balance"] = float(sess["cur_bal"])
                                _api_tok = _fix20_current_token(_api_tok)
                                sess["api_token"] = _api_tok
                                _bet_amount = max(1, int(round(float(stake_amount or 1))))
                                _fix22_bal = _fix21_pre_bal
                                if _fix22_bal is None and sess.get("cur_bal"):
                                    _fix22_bal = float(sess["cur_bal"])
                                if _fix22_bal is not None and _bet_amount > int(float(_fix22_bal)):
                                    _fix22_capped = max(1, int(float(_fix22_bal)))
                                    print(f"[WORKER] STAKE CAPPED: planned={_bet_amount} "
                                          f"balance={float(_fix22_bal):.2f} bet={_fix22_capped}", flush=True)
                                    _bet_amount = _fix22_capped
                                sess["fix19_last_attempt_issue"] = _issue
                                _ok, _res = _fix20_place_wingobet(_api_tok, _issue, signal_side, amount=_bet_amount)  # fix78
                                if _ok:
                                    active_period = _issue
                                    state["trades_done"] += 1
                                    state["last_bet_period"] = _issue
                                    state["last_bet_side"] = signal_side
                                    state["last_bet_amount"] = _bet_amount
                                    state["last_bet_cycle"] = current_cycle
                                    sess["fix18_api_cycle"] = current_cycle
                                    print(f"[WORKER] API BET PLACED: issue={_issue} {signal_side} amount={_bet_amount} phase={_phase} remain={_remain}s", flush=True)
                                    _bal = _fix21_refresh_api_balance(sess)
                                    _fix21_sync_stats(sess, state, chat_id, sid, site_name)
                                    print(f"[WORKER] BALANCE AFTER BET: {float(sess.get('cur_bal') or 0):.2f}", flush=True)
                                else:
                                    print(f"[WORKER] API BET FAILED: issue={_issue} {signal_side} phase={_phase} remain={_remain}s :: {str(_res)[:300]}", flush=True)
                        except Exception as _e:
                            print(f"[WORKER] API BET ERROR: {_e}", flush=True)

                    safe_tab_execute(
                        sid, 
                        lambda drv: drv.execute_script(
                            UPDATE_HUD_TELEMETRY_JS, 
                            signal_side, confidence, idx + 1, total_steps, stake_amount, step_summary_text[:28] + "..."
                        )
                    )

                    cur_b_check = safe_tab_execute(sid, lambda drv: drv.execute_script(FAST_FETCH_BALANCE_JS))
                    if cur_b_check and float(cur_b_check) > 0:
                        state["pre_bet_balance"] = float(cur_b_check)
                        sess["cur_bal"] = float(cur_b_check)
                        sess["current_balance"] = float(cur_b_check)
                        sess["last_bal_ts"] = time.time()

                    if sess.get("fix18_api_cycle") == current_cycle:
                        order_result = {"status": "SUCCESS", "via": "api"}
                    else:
                        order_result = safe_tab_execute(
                            sid,
                            lambda drv: drv.execute_script(EXECUTE_BIDIRECTIONAL_ORDER_JS, signal_side, stake_amount, active_period)
                        )

                    if not (isinstance(order_result, dict) and order_result.get("status") == "SUCCESS"):
                        # fix12: bet বসেনি — page Wingo-তে ফিরিয়ে আবার চেষ্টা করো
                        logger.info(f"[WORKER] BET TRY 1 FAILED: {order_result}")
                        _fix12_u3 = safe_tab_execute(sid, lambda drv: drv.current_url)
                        if False and _fix12_u3 and "WinGo" not in str(_fix12_u3):
                            _fix15_ok = False
                            for _nt in range(3):
                                safe_tab_execute(sid, lambda drv: drv.execute_script(MODAL_AUTO_DISMISSER_JS))
                                safe_tab_execute(sid, lambda drv: drv.execute_script(WINGO_PERSISTENT_NAV_JS, sess.get("wingo_url")))
                                time.sleep(1.5)
                                _fix15_ok = safe_tab_execute(sid, lambda drv: drv.execute_script(CHECK_WINGO_READY_JS))
                                if _fix15_ok:
                                    break
                                time.sleep(0.6)
                            if not _fix15_ok:
                                safe_tab_execute(sid, lambda drv: drv.get(sess.get("wingo_url")))
                                time.sleep(2.0)
                            order_result = safe_tab_execute(
                                sid,
                                lambda drv: drv.execute_script(EXECUTE_BIDIRECTIONAL_ORDER_JS, signal_side, stake_amount, active_period)
                            )

                    if isinstance(order_result, dict) and order_result.get("status") == "SUCCESS" and order_result.get("via") != "api":
                        state["trades_done"] += 1
                        state["last_bet_period"] = active_period
                        state["last_bet_side"] = signal_side
                        state["last_bet_amount"] = stake_amount
                        state["last_bet_cycle"] = current_cycle
                        logger.info(f"[WORKER] BET PLACED: {signal_side} ৳{stake_amount} period={active_period}")
                    elif isinstance(order_result, dict) and order_result.get("via") == "api":
                        logger.info("[WORKER] UI BET SKIPPED (API bet already placed)")
                    else:
                        _diag = safe_tab_execute(sid, lambda drv: drv.execute_script("""
                            const t = (document.body ? document.body.innerText : '');
                            return {url: window.location.href,
                              hasBig: t.includes('Big') || t.includes('BIG') || t.includes('বড়'),
                              hasSmall: t.includes('Small') || t.includes('SMALL') || t.includes('ছোট'),
                              hasTimer: t.includes('Time remaining') || t.includes('30S'),
                              txt: t.slice(0, 200)};
                        """))
                        logger.info(f"[WORKER] BET FAILED: {order_result} | DIAG: {_diag}")
                    pass  # fix109 no extra round photo, only bet + win/loss photo

        # লাইভ স্টেট সিঙ্ক
        sess["wins"] = int(state.get("wins", 0) or 0)
        sess["losses"] = int(state.get("losses", 0) or 0)
        sess["step_idx"] = int(state.get("step_idx", 0) or 0)
        sess["current_step"] = sess["step_idx"] + 1
        curr_step_idx = min(state["step_idx"], len(state["locked_plan"]) - 1)
        current_signature = {
            "bal": sess.get("cur_bal", 0.0),
            "w": state["wins"],
            "l": state["losses"],
            "s": curr_step_idx + 1,
            "r": sess.get("is_trading", False)
        }

        if current_signature != last_synced_state or (loop_tick % 5 == 0):
            last_synced_state = current_signature
            firebase_sync_http(f"user_tasks/{chat_id}/{sid}", "PUT", {
                "chat_id": chat_id,
                "session_id": sid,
                "site_name": site_name,
                "status": "RUNNING" if sess.get("is_trading") else "PAUSED",
                "start_balance": start_b,
                "current_balance": sess.get("cur_bal", 0.0),
                "target_amount": target_goal,
                "step": curr_step_idx + 1,
                "total_steps": total_steps,
                "step_plan": state["locked_plan"],
                "step_plan_floats": state["float_plan"],
                "step_summary_text": step_summary_text,
                "current_stake": state["locked_plan"][curr_step_idx],
                "wins": state["wins"],
                "losses": state["losses"],
                "currency": "BDT",
                "updated_at": time.time(),
                "updated_at_bst": bst_now().strftime("%Y-%m-%d %H:%M:%S BST")
            })

        if loop_tick % 25 == 0:
            gc.collect()


        time.sleep(1.0)

# ==============================================================================
# WORKER TASK AND ACTION LISTENER LOOP
# ==============================================================================
def worker_task_listener():
    logger.info(f"Worker task polling active on node: {NODE_ID}...")
    while WORKER_ACTIVE:
        try:
            task = firebase_sync_http(f"terminals/{NODE_ID}/task", "GET")
            if task and isinstance(task, dict):
                firebase_sync_http(f"terminals/{NODE_ID}/task", "DELETE")
                t_type = task.get("type")

                if t_type == "LOGIN_AND_PREPARE":
                    sid = task["session_id"]
                    chat_id = task["chat_id"]
                    site_name = task.get("site_name", "Amar Club")
                    login_url = task["login_url"]
                    wingo_url = task["wingo_url"]
                    phone = task["phone"]
                    password = task["password"]

                    target_goal = float(task.get("target_goal") or task.get("target_amount") or task.get("target") or 0.0)
                    total_steps = max(2, min(10, int(task.get("total_steps") or task.get("steps") or task.get("target_steps") or task.get("target_step") or 3)))  # fix56

                    active_sessions[sid] = {
                        "chat_id": chat_id,
                        "session_id": sid,
                        "site_name": site_name,
                        "login_url": login_url,
                        "wingo_url": wingo_url,
                        "phone": phone,
                        "password": password,
                        "is_trading": False,
                        "current_balance": 0.0,
                        "cur_bal": 0.0,
                        "last_bal_ts": 0.0,
                        "target_goal": target_goal,
                        "total_steps": total_steps,
                        "created_at": time.time(),
                        "last_activity": time.time(),
                        "lock": threading.Lock()  # fix46 timeout task শেষ না হলে lock ছাড়বে না
                    }

                    anim_msg_id = task.get("anim_msg_id")
                    threading.Thread(
                        target=execute_worker_login,
                        args=(chat_id, sid, phone, password, login_url, site_name, anim_msg_id),
                        daemon=True
                    ).start()

            action_pkt = firebase_sync_http(f"terminals/{NODE_ID}/action", "GET")
            if action_pkt and isinstance(action_pkt, dict):
                firebase_sync_http(f"terminals/{NODE_ID}/action", "DELETE")
                kind = action_pkt.get("kind")
                sid = action_pkt.get("session_id")
                chat_id = action_pkt.get("chat_id")

                if kind in ["EMERGENCY_STOP", "EMERGENCY_STOP_ALL"]:
                    logger.warning(f"Emergency stop received: {kind}. Terminating all sessions!")
                    for s_id in list(active_sessions.keys()):
                        terminate_session_cleanly(s_id)
                    cleanup_zombie_browsers()

                elif kind == "PREPARE_WINGO" and sid in active_sessions:
                    sess = active_sessions[sid]
                    if sess.get("preparing_wingo") or sess.get("wingo_ready_done"):  # fix82
                        print("[WORKER] fix82 PREPARE_WINGO skipped already ready", flush=True)
                    else:
                        sess["preparing_wingo"] = True
                        def _run_prepare():
                            try:
                                execute_worker_prepare_wingo(chat_id, sid, sess["wingo_url"], sess["site_name"])
                            finally:
                                sess["preparing_wingo"] = False
                        threading.Thread(target=_run_prepare, daemon=True).start()

                elif kind == "UPDATE_CONFIG" and sid in active_sessions:
                    sess = active_sessions[sid]
                    sess["target_profit"] = float(action_pkt.get("target_profit") or 0)  # fix72
                    sess["total_steps"] = int(action_pkt.get("total_steps") or sess.get("total_steps") or 5)
                    sess["start_bal"] = float(action_pkt.get("start_bal") or sess.get("current_balance") or 0)
                    sess["target_mode"] = str(action_pkt.get("target_mode") or "profit")  # fix72
                    _fix72_goal = float(action_pkt.get("target_goal") or 0)  # fix72
                    sess["target_goal"] = (  # fix72
                        _fix72_goal if _fix72_goal > sess["start_bal"]
                        else sess["start_bal"] + sess["target_profit"])
                    print(f"[WORKER] fix72 CONFIG SYNC target_goal={sess['target_goal']:.2f} target_profit={sess['target_profit']:.2f} steps={sess['total_steps']}", flush=True)
                    try:  # fix84 plan at config time
                        sess["step_plan"] = calculate_html_martingale_steps(
                            sess["start_bal"], sess["total_steps"],
                            target_goal=sess["target_goal"], step=1)["int_steps"]
                    except Exception:
                        sess["step_plan"] = []
                    print(f"[WORKER] fix84 STEP PLAN {sess['step_plan']}", flush=True)

                elif kind == "START_TRADING" and sid in active_sessions:
                    sess = active_sessions[sid]
                    target_goal = float(
                        action_pkt.get("target_goal") or 
                        action_pkt.get("target_amount") or 
                        action_pkt.get("target") or 
                        sess.get("target_goal", 0.0)
                    )
                    total_steps = int(
                        action_pkt.get("total_steps") or 
                        action_pkt.get("steps") or 
                        action_pkt.get("target_steps") or 
                        action_pkt.get("target_step") or 
                        sess.get("total_steps", 7)
                    )

                    sess["is_trading"] = True  # fix81 plan before telemetry
                    sess["target_goal"] = target_goal
                    sess["target_profit"] = float(action_pkt.get("target_profit") or sess.get("target_profit") or 0)
                    sess["target_mode"] = str(action_pkt.get("target_mode") or sess.get("target_mode") or "profit")  # fix72
                    sess["total_steps"] = total_steps
                    cur_b = float(action_pkt.get("start_bal") or sess.get("current_balance") or 0.0)
                    sess["start_bal"] = cur_b
                    try:  # fix81
                        sess["step_plan"] = calculate_html_martingale_steps(
                            cur_b, total_steps, target_goal=target_goal, step=1)["int_steps"]
                    except Exception:
                        sess["step_plan"] = []
                    print(f"[WORKER] fix81 STEP PLAN {sess['step_plan']}", flush=True)

                    threading.Thread(
                        target=worker_monitor_trading_loop,
                        args=(chat_id, sid, sess["site_name"]),
                        daemon=True
                    ).start()

                elif kind in ("REQUEST_TELEMETRY", "REQUEST_STATS") and sid in active_sessions:
                    sess = active_sessions[sid]
                    _fix22_bal = _fix21_refresh_api_balance(sess)
                    if _fix22_bal is None:
                        _fix22_bal = float(sess.get("cur_bal") or sess.get("current_balance") or 0.0)
                    _fix22_step = int(sess.get("current_step") or (int(sess.get("step_idx", 0) or 0) + 1))
                    _fix28_shot = _fix28_capture_shot(sess, navigate=False, overlay=True) if kind == "REQUEST_TELEMETRY" else ""  # fix82
                    emit_event_to_manager("LIVE_TELEMETRY", {
                        "screenshot_b64": _fix28_shot,
                        "session_id": sid,
                        "chat_id": chat_id,
                        "site_name": sess.get("site_name", ""),
                        "current_balance": float(_fix22_bal),
                        "target_total": float(sess.get("target_goal") or 0.0),
                        "target_profit": float(sess.get("target_profit") or 0.0),  # fix70
                        "total_steps": int(sess.get("total_steps") or 5),  # fix70
                        "step_plan": list(sess.get("step_plan") or []),  # fix70
                        "wins": int(sess.get("wins", 0) or 0),
                        "losses": int(sess.get("losses", 0) or 0),
                        "step": _fix22_step,
                    })
                    emit_event_to_manager("BALANCE_RESPONSE", {
                        "session_id": sid,
                        "chat_id": chat_id,
                        "site_name": sess.get("site_name", ""),
                        "live_balance": float(_fix22_bal),
                        "wins": int(sess.get("wins", 0) or 0),
                        "losses": int(sess.get("losses", 0) or 0),
                        "current_step": _fix22_step,
                        "total_steps": int(sess.get("total_steps") or 7),
                        "is_trading": sess.get("is_trading", False),
                    })

                elif kind == "REQUEST_BALANCE" and sid in active_sessions:
                    sess = active_sessions[sid]
                    now_ts = time.time()
                    cached_bal = sess.get("cur_bal", 0.0)
                    last_ts = sess.get("last_bal_ts", 0.0)

                    # fix21: DOM wallet 0 দেখায়; আসল GetBalance API ব্যবহার করো।
                    _fix21_bal = _fix21_refresh_api_balance(sess)
                    if _fix21_bal is not None:
                        live_b = float(_fix21_bal)
                    elif cached_bal and float(cached_bal) > 0:
                        live_b = float(cached_bal)
                    elif sess.get("current_balance") and float(sess["current_balance"]) > 0:
                        live_b = float(sess["current_balance"])
                    else:
                        live_b = 0.0
                    if live_b > 0:
                        sess["current_balance"] = live_b
                        sess["cur_bal"] = live_b
                        sess["last_bal_ts"] = now_ts

                    total_stps = int(sess.get("total_steps") or 7)
                    step_meta = sess.get("step_details")
                    if not step_meta:
                        calc_res = calculate_html_martingale_steps(  # fix72
                            live_b if live_b > 0 else 100.0, total_stps,
                            target_goal=float(sess.get("target_goal") or 0),
                            step=int(sess.get("current_step") or 1))
                        plan_ints = calc_res["int_steps"]
                        plan_flts = calc_res["float_steps"]
                        step_meta = calc_res["step_details"]
                        summary_txt = calc_res["step_summary_text"]
                    else:
                        plan_ints = sess.get("step_plan", [])
                        plan_flts = sess.get("step_plan_floats", [])
                        summary_txt = sess.get("step_summary_text", "")

                    curr_s_idx = sess.get("step_idx", 0)
                    curr_stake = plan_ints[min(curr_s_idx, len(plan_ints)-1)] if plan_ints else 1

                    balance_response_payload = {
                        "session_id": sid,
                        "chat_id": chat_id,
                        "call_id": action_pkt.get("call_id"),
                        "live_balance": live_b,
                        "start_balance": sess.get("start_bal", live_b),
                        "target_amount": sess.get("target_goal", 0.0),
                        "total_steps": total_stps,
                        "current_step": curr_s_idx + 1,
                        "wins": int(sess.get("wins", 0) or 0),
                        "losses": int(sess.get("losses", 0) or 0),
                        "current_stake": curr_stake,
                        "step_plan": plan_ints,
                        "step_plan_floats": plan_flts,
                        "step_breakdown": step_meta,
                        "step_summary_text": summary_txt,
                        "is_trading": sess.get("is_trading", False)
                    }

                    emit_event_to_manager("BALANCE_RESPONSE", balance_response_payload)

                    firebase_sync_http(f"user_tasks/{chat_id}/{sid}", "PATCH", {
                        "current_balance": live_b,
                        "step_plan": plan_ints,
                        "step_breakdown": step_meta,
                        "step_summary_text": summary_txt,
                        "current_stake": curr_stake
                    })

                elif kind == "STOP_TRADING" and sid in active_sessions:
                    active_sessions[sid]["is_trading"] = False
                    print("[WORKER] fix46 STOP received; trading off", flush=True)
                    logger.info(f"Stop trading command processed for session: {sid}")

                elif kind == "CANCEL_SESSION" and sid in active_sessions:
                    terminate_session_cleanly(sid)

        except Exception as e:
            logger.debug(f"Worker task loop tick alert: {e}")
        time.sleep(0.5)

# ==============================================================================
# HEARTBEAT & MONITORING LOOP
# ==============================================================================
def latency_monitor_loop():
    global cached_latency
    while WORKER_ACTIVE:
        try:
            cached_latency = measure_network_latency(PLATFORMS["site_amarclub"]["login"])
        except Exception:
            pass
        time.sleep(30.0)

def worker_register_node():
    node_payload = {
        "status": "FREE",
        "heartbeat": time.time(),
        "assigned_user_id": None,
        "session_id": None,
        "task": None,
        "node_id": NODE_ID,
        "alias": WORKER_ALIAS,
        "load": len(active_sessions),
        "latency_ms": cached_latency,
        "registered_at": time.time(),
        "registered_at_bst": bst_now().strftime("%Y-%m-%d %H:%M:%S BST")
    }
    firebase_sync_http(f"terminals/{NODE_ID}", "PUT", node_payload)
    logger.info(f"Node registered in cluster as: {NODE_ID} (Alias: {WORKER_ALIAS})")

def worker_heartbeat_loop():
    while WORKER_ACTIVE:
        try:
            _active_items = list(active_sessions.items())
            if any(s.get("is_trading") for _sid, s in _active_items):
                status_val = "TRADING"
            elif _active_items:
                status_val = "LOGIN"
            else:
                status_val = "FREE"
            _assigned_sid, _assigned_sess = (
                _active_items[0] if _active_items else (None, {}))
            hb_data = {
                "heartbeat": time.time(),
                "status": status_val,  # fix53 login session FREE নয়
                "assigned_user_id": _assigned_sess.get("chat_id"),
                "session_id": _assigned_sid,
                "load": len(active_sessions),
                "alias": WORKER_ALIAS,
                "latency_ms": cached_latency,
                "time_bst": bst_now().strftime("%Y-%m-%d %H:%M:%S BST")
            }
            firebase_sync_http(f"terminals/{NODE_ID}", "PATCH", hb_data)
        except Exception:
            pass
        time.sleep(3.0)

def continuous_24h_watchdog():
    while WORKER_ACTIVE:
        try:
            now = time.time()
            for sid, item in list(active_sessions.items()):
                if item.get("is_trading"):
                    continue
                last_act = item.get("last_activity", now)
                if now - last_act > 7200 and not item.get("is_trading"):
                    terminate_session_cleanly(sid)
        except Exception:
            pass
        time.sleep(300)

def handle_shutdown_signals(sig, frame):
    global WORKER_ACTIVE
    logger.info(f"Shutdown signal received on {WORKER_ALIAS}. Initiating clean cluster teardown...")
    WORKER_ACTIVE = False
    try:
        firebase_sync_http(f"terminals/{NODE_ID}", "DELETE")
    except Exception:
        pass
    for s in list(active_sessions.keys()):
        terminate_session_cleanly(s)
    cleanup_zombie_browsers()
    sys.exit(0)

# ==============================================================================
# ENTRY POINT
# ==============================================================================
if __name__ == "__main__":
    signal.signal(signal.SIGINT, handle_shutdown_signals)
    signal.signal(signal.SIGTERM, handle_shutdown_signals)

    print(f"[*] {to_vip_text('MXMOINFF_AI_ATO_BET WORKER ACTIVE')} [{WORKER_ALIAS} | {NODE_ID}]...")
    worker_register_node()
    threading.Thread(target=latency_monitor_loop, daemon=True).start()
    threading.Thread(target=worker_heartbeat_loop, daemon=True).start()
    threading.Thread(target=continuous_24h_watchdog, daemon=True).start()

    try:
        worker_task_listener()
    except KeyboardInterrupt:
        handle_shutdown_signals(None, None)

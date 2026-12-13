#!/usr/bin/env python3
"""New Wingo API: live panel + dragon + history signal.

Termux-এ চালালে phone/password শুধু Termux prompt-এ নেবে।
Password/token print বা save হবে না। কোনো bet দেবে না।

Endpoints:
  GET /health
  GET /top.json?balance=30&steps=3&target=40&step=1
  GET /panel
  GET /dragon

Final signal আসে fix72 old-style consecutive নিয়ম থেকে।
Panel শুধু phase/remain gate আর snapshot metadata দেয়;
dragon শুধু metadata। Snapshot/dragon আগাম result guarantee করে না।
"""
import getpass
import hashlib
import json
import random
import threading
import os
import time
import urllib.error
import urllib.parse
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.firefox.options import Options
from selenium.webdriver.firefox.service import Service

GECKO = '/data/data/com.termux/files/usr/bin/geckodriver'
FIREFOX = '/data/data/com.termux/files/usr/bin/firefox'
BASE = 'https://www.tigro999.com'
API_BASE = 'https://api.ar-lottery01.com/api'
HISTORY = ('https://draw.ar-lottery01.com/WinGo/WinGo_30S/'
           'GetHistoryIssuePage.json?pageSize=20&pageNo=1&typeId=1')
MOBILE_UA = ('Mozilla/5.0 (Linux; Android 13; SM-S918B) AppleWebKit/537.36 '
             '(KHTML, like Gecko) Chrome/120.0.0.0 Mobile Safari/537.36')
TOKEN_FROM_URL_JS = "const u=new URL(window.location.href); return u.searchParams.get('Token') || '';"


def do_login(drv, phone, pw):
    drv.get(BASE + '/#/login')
    time.sleep(5)
    inputs = [el for el in drv.find_elements(By.TAG_NAME, 'input') if el.is_displayed()]
    phone_el = pass_el = None
    for el in inputs:
        ph = el.get_attribute('placeholder') or ''
        tp = el.get_attribute('type') or ''
        if ('ফোন' in ph or 'নম্বর' in ph) and tp == 'text':
            phone_el = el
        if tp == 'password':
            pass_el = el
    if not phone_el or not pass_el:
        print('LOGIN FIELDS NOT FOUND', flush=True)
        return False
    phone_el.click(); phone_el.send_keys(phone); time.sleep(0.5)
    pass_el.click(); pass_el.send_keys(pw); time.sleep(0.5)
    for b in drv.find_elements(By.TAG_NAME, 'button'):
        if b.is_displayed() and (b.text or '').strip() == 'প্রবেশ করুন':
            b.click(); break
    for i in range(30):
        time.sleep(1)
        if '/login' not in (drv.current_url or ''):
            print(f'LOGIN OK after {i + 1}s', flush=True)
            return True
    print('LOGIN FAILED', flush=True)
    return False


def sign_params(params):
    clean = {k: v for k, v in params.items()
             if v is not None and v != '' and k != 'signature'}
    ordered = {k: clean[k] for k in sorted(clean)}
    return hashlib.md5(json.dumps(ordered, separators=(',', ':')).encode()).hexdigest()


class Api:
    def __init__(self, token):
        self.token = token

    def get(self, path, params):
        p = dict(params)
        p['random'] = random.randint(100000000000, 999999999999)
        p['signature'] = sign_params(p)
        p['timestamp'] = int(time.time())
        url = API_BASE + path + '?' + urllib.parse.urlencode(p)
        req = urllib.request.Request(url, headers={
            'Authorization': f'Bearer {self.token}', 'User-Agent': MOBILE_UA,
            'Origin': BASE, 'Referer': BASE + '/',
        })
        try:
            with urllib.request.urlopen(req, timeout=10) as r:
                self._refresh(r.headers)
                return r.status, r.read().decode('utf-8', 'replace')
        except urllib.error.HTTPError as e:
            self._refresh(e.headers)
            return e.code, e.read().decode('utf-8', 'replace')
        except Exception as e:
            return 0, f'EXC {type(e).__name__}: {e}'

    def _refresh(self, headers):
        try:
            auth = headers.get('Authorization') or headers.get('authorization') or ''
        except Exception:
            auth = ''
        if auth.lower().startswith('bearer '):
            auth = auth[7:].strip()
        if auth:
            self.token = auth


def parse_json(body):
    try:
        return json.loads(body)
    except Exception:
        return None


def inner_data(body):
    data = parse_json(body)
    if isinstance(data, dict) and isinstance(data.get('data'), dict):
        return data['data']
    return {}


def snapshot_side(items):
    big = sum(float(x.get('percent') or 0) for x in items
              if isinstance(x, dict) and int(x.get('number', -1)) >= 5)
    small = sum(float(x.get('percent') or 0) for x in items
                if isinstance(x, dict) and 0 <= int(x.get('number', -1)) <= 4)
    side = 'BIG' if big > small else 'SMALL' if small > big else 'EQUAL'
    return side, big, small


def panel_sample(body):
    d = inner_data(body)
    snap = d.get('snapshot') if isinstance(d.get('snapshot'), dict) else {}
    items = snap.get('list') if isinstance(snap.get('list'), list) else []
    side, big, small = snapshot_side(items)
    remain = None
    try:
        remain = round((float(d['endTime']) - float(d['serverTime'])) / 1000)
    except Exception:
        pass
    top = sorted(
        [x for x in items if isinstance(x, dict)],
        key=lambda x: float(x.get('percent') or 0), reverse=True)[:3]
    return {
        'issue': str(d.get('currentIssueNumber') or d.get('issueNumber') or ''),
        'phase': d.get('phase'), 'remain': remain,
        'snap_no': snap.get('snapNo'), 'side': side,
        'big_pct': big, 'small_pct': small,
        'top': [(x.get('number'), x.get('percent'), x.get('rank')) for x in top],
        'keys': sorted(d.keys()),
    }



HISTORY_URL = (
    "https://draw.ar-lottery01.com/WinGo/WinGo_30S/"
    "GetHistoryIssuePage.json"
)
HEADERS = {
    "User-Agent": "Mozilla/5.0 (Linux; Android 13; Mobile)",
    "Accept": "application/json",
}
_cache = {"at": 0.0, "rows": []}


def find_rows(obj):
    if isinstance(obj, list):
        return obj
    if isinstance(obj, dict):
        for key in ("list", "data", "result", "rows", "items"):
            found = find_rows(obj.get(key))
            if found:
                return found
        for value in obj.values():
            found = find_rows(value)
            if found:
                return found
    return []


def parse_history(data):
    rows = []
    seen = set()
    for row in find_rows(data):
        if not isinstance(row, dict):
            continue
        try:
            number = int(row.get("number"))
        except Exception:
            continue
        issue = str(row.get("issueNumber") or "")
        if issue and issue in seen:
            continue
        seen.add(issue)
        rows.append({
            "issue": issue,
            "number": number,
            "side": "BIG" if number >= 5 else "SMALL",
        })
    return rows


def fetch_history():
    if time.time() - _cache["at"] < 5 and _cache["rows"]:
        return _cache["rows"]
    req = urllib.request.Request(HISTORY_URL, headers=HEADERS)
    with urllib.request.urlopen(req, timeout=15) as response:
        data = json.loads(response.read().decode("utf-8", "ignore"))
    rows = parse_history(data)
    if rows:
        _cache.update(at=time.time(), rows=rows)
    return rows


def _fix59_small_balance_plan(balance, steps, target_goal=0, step=1):
    """fix72: old-style consecutive target/steps plan।

    Selected steps বদলানো হয় না। Target deficit অনুযায়ী unit বাড়ে,
    কিন্তু recovery plan balance-এর মধ্যে থাকে। Minimum recovery plan
    না ধরলে selected steps রেখে compressed plan হয়। Cycle-এর মাঝে
    balance 10-এর নিচে নামলেও পরের step চলতে পারে। সব step loss
    হলে প্রায় পুরো cycle budget loss হবে; profit/target guarantee নয়।
    """
    balance = float(balance)
    steps = max(2, min(10, int(steps)))  # fix72
    step = max(1, int(step or 1))  # fix72
    if step <= 1 and balance < 10:  # fix72
        return []
    if balance < steps:  # fix72
        return []
    weights = [1]  # fix72
    previous_total = 1  # fix72
    for _ in range(steps - 1):  # fix72
        stake = int(previous_total / 0.96) + 1  # fix72
        weights.append(stake)
        previous_total += stake
    weight_total = sum(weights)  # fix72
    deficit = float(target_goal or 0) - balance  # fix72
    if deficit <= 0:  # fix72
        deficit = balance * 0.10
    # প্রায় 20 successful cycle-এ target deficit পূরণের unit।  # fix72
    desired_unit = int((deficit / 20.0 / 0.96) + 0.999999)  # fix72
    if desired_unit < 1:  # fix72
        desired_unit = 1
    max_unit = int(balance // weight_total)  # fix72
    if max_unit >= 1:  # fix72
        unit = min(desired_unit, max_unit)
        return [weight * unit for weight in weights]  # fix72
    # Old-style compressed plan: steps থাকবে, budget balance-এর মধ্যে।  # fix72
    budget = int(balance)  # fix72
    plan = [  # fix72
        max(1, int(budget * weight / weight_total))
        for weight in weights
    ]
    while sum(plan) > budget:  # fix72
        index = max(range(steps), key=lambda i: plan[i])
        if plan[index] <= 1:
            break
        plan[index] -= 1
    while sum(plan) < budget:  # fix72
        plan[-1] += 1
    return plan  # fix72


def make_plan(balance, steps, target_goal=0, step=1):
    """fix72: old-style consecutive target/steps plan।"""
    return _fix59_small_balance_plan(  # fix72
        balance, steps, target_goal=target_goal, step=step)


def _fix56_history_fresh(current_issue, history_issue):
    """fix56: signal শুধু ঠিক আগের settled issue থেকে হবে।"""
    try:
        return int(str(history_issue)) == int(str(current_issue)) - 1
    except Exception:
        return False


def _fix57_alternating_run(sides):
    """fix57: সর্বশেষ দিক থেকে BIG/SMALL পাল্টানোর ধারাবাহিক দৈর্ঘ্য।"""
    run = 1
    for previous, current in zip(sides, sides[1:]):
        if previous == current:
            break
        run += 1
    return run


def _fix57_runs(sides):
    """fix57: newest-first BIG/SMALL block/run তালিকা।"""
    runs = []
    for side in sides:
        if runs and runs[-1][0] == side:
            runs[-1][1] += 1
        else:
            runs.append([side, 1])
    return runs


def _fix57_color(number):
    """fix57: Wingo number থেকে color; color আলাদা future signal নয়।"""
    try:
        number = int(number)
    except Exception:
        return "UNKNOWN"
    if number in (0, 5):
        return "VIOLET"
    if number in (1, 3, 7, 9):
        return "GREEN"
    if number in (2, 4, 6, 8):
        return "RED"
    return "UNKNOWN"


def _fix62_opposite(side):
    return "SMALL" if side == "BIG" else "BIG"


def _fix62_streak(latest10):
    streak = 1
    for side in reversed(latest10[:-1]):
        if side != latest10[-1]:
            break
        streak += 1
    return streak


def _fix62_candidate_f(latest10):
    if _fix62_streak(latest10) == 3:
        return _fix62_opposite(latest10[-1])
    if (
        len(latest10) >= 6
        and latest10[-6:-4] == [latest10[-6]] * 2
        and latest10[-4:-2] == [latest10[-4]] * 2
        and latest10[-2:] == [latest10[-2]] * 2
        and latest10[-6] != latest10[-4]
        and latest10[-4] != latest10[-2]
    ):
        return _fix62_opposite(latest10[-1])
    return None


def _fix62_match_stats(sides, pattern):
    k = len(pattern)
    next_sides = []
    for start in range(0, len(sides) - k):
        if sides[start:start + k] == pattern:
            next_sides.append(sides[start + k])
    big = next_sides.count("BIG")
    small = next_sides.count("SMALL")
    matches = len(next_sides)
    if not matches:
        return {"matches": 0, "next_big": 0, "next_small": 0,
                "majority": None, "agreement_pct": 0.0}
    return {
        "matches": matches,
        "next_big": big,
        "next_small": small,
        "majority": "BIG" if big >= small else "SMALL",
        "agreement_pct": max(big, small) * 100.0 / matches,
    }


def _fix62_strong(sides):
    candidate = _fix62_candidate_f(sides[-10:])
    if candidate:
        return candidate
    stats = _fix62_match_stats(sides, sides[-6:])
    if stats["matches"] >= 5 and stats["agreement_pct"] >= 80:
        return stats["majority"]
    return None


def _fix62_every_vote(sides):
    latest10 = sides[-10:]
    votes = {"BIG": 0.0, "SMALL": 0.0}
    reasons = []

    def add(side, weight, reason):
        if side in votes and weight > 0:
            votes[side] += weight
            reasons.append(f"{reason}:{side}+{weight:g}")

    if _fix62_streak(latest10) == 3:
        add(_fix62_opposite(latest10[-1]), 3, "streak3_reversal")
    candidate = _fix62_candidate_f(latest10)
    if candidate and _fix62_streak(latest10) != 3:
        add(candidate, 2, "double_block_reversal")
    if latest10.count("BIG") >= 8:
        add("SMALL", 2, "last10_imbalance")
    elif latest10.count("SMALL") >= 8:
        add("BIG", 2, "last10_imbalance")
    for k, min_matches, base_weight in ((6, 5, 3), (5, 10, 2), (4, 20, 1)):
        stats = _fix62_match_stats(sides, sides[-k:])
        if stats["matches"] >= min_matches and stats["majority"]:
            strength = max(0.0, stats["agreement_pct"] - 50.0) / 50.0
            add(
                stats["majority"],
                round(base_weight * (0.5 + strength), 2),
                f"pattern_k{k}_{stats['matches']}m_{stats['agreement_pct']:.0f}pct",
            )
    add(latest10[-1], 1, "trend_follow")
    prediction = "BIG" if votes["BIG"] >= votes["SMALL"] else "SMALL"
    total = votes["BIG"] + votes["SMALL"]
    confidence = int(round(max(votes.values()) * 100.0 / total)) if total else 50
    return prediction, confidence, ",".join(reasons)


def _fix62_history_sides(rows):
    records = {}
    for filename in (
        "wingo_history_500.json",
        "history_500.json",
        "wingo_history_log.json",
    ):
        try:
            with open(filename, encoding="utf-8") as handle:
                data = json.load(handle)
        except Exception:
            continue
        items = []
        if isinstance(data, dict) and isinstance(data.get("history"), list):
            items = [
                (row.get("issue"), row)
                for row in data["history"]
                if isinstance(row, dict)
            ]
        elif isinstance(data, dict):
            items = list(data.items())
        for issue, value in items:
            side = None
            if isinstance(value, dict):
                if value.get("side") in ("BIG", "SMALL"):
                    side = value["side"]
                elif value.get("number") is not None:
                    try:
                        side = "BIG" if int(value["number"]) >= 5 else "SMALL"
                    except Exception:
                        side = None
            elif value in ("BIG", "SMALL"):
                side = value
            if issue and side:
                records[str(issue)] = side
    for row in rows:
        if row.get("issue") and row.get("side") in ("BIG", "SMALL"):
            records[str(row["issue"])] = row["side"]
    issues = sorted(records)[-500:]
    try:
        with open("wingo_history_500.json", "w", encoding="utf-8") as handle:
            json.dump(
                {issue: {"side": records[issue]} for issue in issues},
                handle,
                ensure_ascii=False,
                sort_keys=True,
            )
    except Exception:
        pass
    return issues, [records[issue] for issue in issues]


_FIX62_STATE = {
    "pending_issue": None,
    "pending_prediction": None,
    "pending_confidence": 50,
    "pending_pattern": "",
    "recovery": False,
}


def pick_signal(sides, history_sides=None, recovery=False):
    """fix72: old-style consecutive; strong না হলে every-vote prediction।

    Market phase/history freshness gate build()-এ থাকে, কিন্তু weak
    movement বা streak 4+ হলেও signal SKIP হবে না। Confidence এখানে
    vote share, next-result probability নয়।
    """
    history = list(history_sides or [])  # fix72
    if len(history) < 10:  # fix72
        history = list(reversed(list(sides or [])[:10]))
    if not history:  # fix72
        return None, 0, "NO_HISTORY", 0
    streak = _fix62_streak(history[-10:])  # fix72
    if len(history) >= 10 and streak < 4:  # fix72
        prediction = _fix62_strong(history)
        if prediction:
            return (  # fix72
                prediction, 62,
                "OLD_STYLE_CONSECUTIVE_STRONG", streak)
    if len(history) >= 10:  # fix72
        prediction, confidence, reasons = _fix62_every_vote(history)
        return (  # fix72
            prediction, confidence,
            f"OLD_STYLE_CONSECUTIVE_EVERY_VOTE|{reasons}", streak)
    return history[-1], 50, "OLD_STYLE_CONSECUTIVE_TREND", streak  # fix72


def _fix68_blocks(window):
    """fix68: oldest-to-newest BIG/SMALL block list।"""
    result = []
    for side in window:
        if result and result[-1][0] == side:
            result[-1][1] += 1
        else:
            result.append([side, 1])
    return [(side, count) for side, count in result]


def _fix68_exact_stats(history_sides, history_issues, k):
    """fix68: exact K pattern-এর আগের match ও পরের BIG/SMALL count।"""
    if len(history_sides) < k:
        return {"pattern": "", "matches": 0, "next_big": 0,
                "next_small": 0, "majority": None, "agreement_pct": 0.0}
    pattern = history_sides[-k:]
    next_sides = []
    try:
        issues = [int(issue) for issue in history_issues]
    except Exception:
        issues = []
    for start in range(0, len(history_sides) - k):
        if history_sides[start:start + k] != pattern:
            continue
        if len(issues) == len(history_sides) and any(
            issues[j] != issues[j - 1] + 1
            for j in range(start + 1, start + k + 1)
        ):
            continue
        next_sides.append(history_sides[start + k])
    big = next_sides.count("BIG")
    small = next_sides.count("SMALL")
    matches = len(next_sides)
    majority = None
    agreement = 0.0
    if matches:
        majority = "BIG" if big >= small else "SMALL"
        agreement = max(big, small) * 100.0 / matches
    return {
        "pattern": "".join("B" if side == "BIG" else "S" for side in pattern),
        "matches": matches,
        "next_big": big,
        "next_small": small,
        "majority": majority,
        "agreement_pct": round(agreement, 2),
    }


def _fix68_movement_state(rows, history_sides, history_issues, prediction=None):
    """fix68: settled latest10 থেকে 18 movement category চেনা।

    Movement classification deterministic; next BIG/SMALL prediction
    guarantee নয়।
    """
    latest_rows = list(reversed(rows[:10]))
    window = [row.get("side") for row in latest_rows]
    if len(window) < 10 or any(side not in ("BIG", "SMALL") for side in window):
        return {"movements": [], "movement_details": {},
                "latest10": "", "blocks": []}
    numbers = []
    for row in latest_rows:
        try:
            numbers.append(int(row.get("number")))
        except Exception:
            numbers.append(None)
    colors = [_fix57_color(number) for number in numbers]
    parity = [
        "ODD" if number % 2 else "EVEN"
        for number in numbers if number is not None
    ]
    current_streak = _fix62_streak(window)
    alternating = 1
    for i in range(len(window) - 1, 0, -1):
        if window[i] == window[i - 1]:
            break
        alternating += 1
    block_list = _fix68_blocks(window)
    block_lengths = [count for _, count in block_list]
    big10 = window.count("BIG")
    small10 = window.count("SMALL")
    exact = {
        f"k{k}": _fix68_exact_stats(history_sides, history_issues, k)
        for k in range(3, 9)
    }
    details = {
        "SINGLE": current_streak == 1,
        "PAIR_DOUBLE": current_streak == 2,
        "TRIPLE": current_streak == 3,
        "QUAD": current_streak == 4,
        "DRAGON_LONG_STREAK": current_streak >= 5,
        "ALTERNATING_CHOP_ZIGZAG": alternating >= 4,
        "DOUBLE_BLOCK_222": block_lengths[-3:] == [2, 2, 2],
        "TRIPLE_BLOCK_333": block_lengths[-3:] == [3, 3, 3],
        "MIXED_BLOCK": len(block_lengths) >= 3 and block_lengths[-3:] not in (
            [2, 2, 2], [3, 3, 3]
        ),
        "SANDWICH_ABA": window[-3] == window[-1] != window[-2],
        "IMBALANCE_DOMINANCE": max(big10, small10) >= 8,
        "BALANCED": abs(big10 - small10) <= 2,
        "TREND_CONTINUATION": prediction == window[-1],
        "REVERSAL_BREAK": prediction == _fix62_opposite(window[-1]),
        "EXACT_PATTERN_K3_K8": exact,
        "NUMBER_REPEAT": (
            len(numbers) >= 2 and numbers[-1] is not None
            and numbers[-1] == numbers[-2]
        ),
        "PARITY_ODD_EVEN": {
            "sequence": parity,
            "streak": _fix62_streak(parity) if parity else 0,
            "alternating": (
                1 + sum(
                    1 for i in range(len(parity) - 1, 0, -1)
                    if parity[i] != parity[i - 1]
                ) if parity else 0
            ),
        },
        "COLOR_MOVEMENT": {
            "sequence": colors,
            "streak": _fix62_streak(colors) if colors else 0,
            "alternating": (
                1 + sum(
                    1 for i in range(len(colors) - 1, 0, -1)
                    if colors[i] != colors[i - 1]
                ) if colors else 0
            ),
        },
        "latest_side": window[-1],
        "streak": current_streak,
        "alternating": alternating,
        "big10": big10,
        "small10": small10,
        "trend_prediction": window[-1],
        "reversal_prediction": _fix62_opposite(window[-1]),
    }
    movements = []
    for name in (
        "SINGLE", "PAIR_DOUBLE", "TRIPLE", "QUAD", "DRAGON_LONG_STREAK",
        "ALTERNATING_CHOP_ZIGZAG", "DOUBLE_BLOCK_222",
        "TRIPLE_BLOCK_333", "MIXED_BLOCK", "SANDWICH_ABA",
        "IMBALANCE_DOMINANCE", "BALANCED", "TREND_CONTINUATION",
        "REVERSAL_BREAK", "NUMBER_REPEAT",
    ):
        if details[name]:
            movements.append(name)
    if any(stats["matches"] for stats in exact.values()):
        movements.append("EXACT_PATTERN_K3_K8")
    parity_state = details["PARITY_ODD_EVEN"]
    if parity_state["streak"] >= 3 or parity_state["alternating"] >= 4:
        movements.append("PARITY_ODD_EVEN")
    color_state = details["COLOR_MOVEMENT"]
    if color_state["streak"] >= 2 or color_state["alternating"] >= 4:
        movements.append("COLOR_MOVEMENT")
    return {
        "movements": movements,
        "movement_details": details,
        "latest10": "".join("B" if side == "BIG" else "S" for side in window),
        "blocks": [
            f"{'B' if side == 'BIG' else 'S'}{count}"
            for side, count in block_list
        ],
    }


STATE = {
    "ready": False,
    "updated_at": 0,
    "panel": {},
    "dragon": [],
    "error": "STARTING",
}
LOCK = threading.Lock()
DROP_KEYS = {
    "token", "password", "phone", "mobile", "account", "user", "userid",
    "uid", "authorization", "signature",
}


def sanitize(value, depth=0):
    if depth > 5:
        return None
    if isinstance(value, dict):
        return {
            str(k): sanitize(v, depth + 1)
            for k, v in value.items()
            if str(k).lower() not in DROP_KEYS
        }
    if isinstance(value, list):
        return [sanitize(v, depth + 1) for v in value[:30]]
    if isinstance(value, (str, int, float, bool)) or value is None:
        return value
    return str(value)


def dragon_rows(body):
    data = parse_json(body)
    inner = data.get("data") if isinstance(data, dict) else None
    rows = []
    if isinstance(inner, list):
        rows = inner
    elif isinstance(inner, dict):
        for key in ("list", "rows", "items", "records", "data"):
            if isinstance(inner.get(key), list):
                rows = inner[key]
                break
        if not rows:
            rows = [inner]
    clean = [sanitize(row) for row in rows if isinstance(row, dict)]
    wingo = [
        row for row in clean
        if "WinGo_30S" in json.dumps(row, ensure_ascii=False)
    ]
    return wingo or clean[:20]


PANEL_API = None

def refresh_loop(api):
    while True:
        if not api.token:
            with LOCK:
                STATE.update(ready=False, updated_at=time.time(), error="WAITING_WORKER_TOKEN")
            time.sleep(2)
            continue
        try:
            panel_status, panel_body = api.get(
                "/Energy/GetPanel",
                {"gameCode": "WinGo_30S", "language": "bn"},
            )
            dragon_status, dragon_body = api.get(
                "/Lottery/GetDragonList",
                {"language": "bn"},
            )
            panel = panel_sample(panel_body)
            panel_data = inner_data(panel_body)
            panel.update({
                "http_status": panel_status,
                "repeat_numbers": sanitize(panel_data.get("repeatNumbers")),
                "unlocked_numbers": sanitize(panel_data.get("unlockedNumbers")),
            })
            error = ""
            if panel_status != 200 or not panel.get("issue"):
                error = f"PANEL_HTTP_{panel_status}"
            elif dragon_status != 200:
                error = f"DRAGON_HTTP_{dragon_status}"
            with LOCK:
                STATE.update(
                    ready=not error,
                    updated_at=time.time(),
                    panel=panel,
                    dragon=dragon_rows(dragon_body),
                    error=error,
                )
        except Exception as exc:
            with LOCK:
                STATE.update(
                    ready=False,
                    updated_at=time.time(),
                    error=f"REFRESH_{type(exc).__name__}",
                )
        time.sleep(5)


def build(balance=30, steps=3, target=40, step=1, source="browser"):  # fix63 fix70
    steps = max(2, min(10, int(steps)))
    step = max(1, min(steps, int(step)))
    plan = make_plan(balance, steps, target_goal=target, step=step)  # fix72
    with LOCK:
        state = {
            "ready": STATE["ready"],
            "updated_at": STATE["updated_at"],
            "panel": dict(STATE["panel"]),
            "dragon": list(STATE["dragon"]),
            "error": STATE["error"],
        }
    result = {
        "prediction": None,
        "confidence": 0,
        "period": state["panel"].get("issue"),
        "pattern": "",
        "engine_name": "MXMOINFF_AI_ATO_BET_HISTORY",
        "action": "SKIP",
        "balance": balance,
        "steps": steps,
        "step": step,
        "target": target,
        "plan": plan,
        "stake": None,
        "reserve": round(float(balance) - sum(plan), 2) if plan else balance,
        "panel": state["panel"],
        "dragon": state["dragon"],
        "history": [],
        "source": "LIVE_PANEL_DRAGON_HISTORY",
        "demo": False,
        "guarantee": False,
    }
    if target > 0 and balance >= target:
        result.update(action="STOP_TARGET", pattern="TARGET_REACHED_AUTO_STOP")
        return result
    if not plan or sum(plan) > balance:
        result.update(action="STOP_LOW_BALANCE",
                      pattern="BALANCE_TOO_LOW_FOR_SELECTED_STEPS")
        return result
    if not state["ready"] or time.time() - state["updated_at"] > 15:
        result["pattern"] = state["error"] or "PANEL_NOT_READY"
        return result
    if state["panel"].get("phase") != "Betting":
        result["pattern"] = f"SKIP_PHASE_{state['panel'].get('phase')}"
        return result
    remain = state["panel"].get("remain")
    if remain is not None and remain < 5:
        result["pattern"] = "SKIP_TOO_LATE"
        return result
    try:
        rows = fetch_history()
    except Exception as exc:
        result["pattern"] = f"HISTORY_FETCH_FAILED:{type(exc).__name__}"
        return result
    sides = [row["side"] for row in rows]
    if not rows or not _fix56_history_fresh(
            state["panel"].get("issue"), rows[0].get("issue")):
        result.update(
            pattern="SKIP_STALE_HISTORY",
            history=rows[:20],
            last10_big=sides[:10].count("BIG"),
            last10_small=sides[:10].count("SMALL"),
        )
        return result
    history_issues, history_sides = _fix62_history_sides(rows)
    settled = dict(zip(history_issues, history_sides))
    pending_issue = _FIX62_STATE["pending_issue"]
    if source == "worker" and pending_issue and pending_issue in settled:  # fix63
        _FIX62_STATE["recovery"] = (
            settled[pending_issue] != _FIX62_STATE["pending_prediction"]
        )
        _FIX62_STATE["pending_issue"] = None
        _FIX62_STATE["pending_prediction"] = None
    current_issue = str(state["panel"].get("issue") or "")
    if (
        pending_issue == current_issue
        and _FIX62_STATE["pending_prediction"]
    ):
        prediction = _FIX62_STATE["pending_prediction"]
        confidence = _FIX62_STATE["pending_confidence"]
        pattern = _FIX62_STATE["pending_pattern"]
        streak = _fix62_streak(history_sides[-10:]) if history_sides else 0
    else:
        recovery = step > 1 or _FIX62_STATE["recovery"]
        prediction, confidence, pattern, streak = pick_signal(
            sides, history_sides=history_sides, recovery=recovery
        )
        if source == "worker" and prediction and current_issue:  # fix63
            _FIX62_STATE.update(
                pending_issue=current_issue,
                pending_prediction=prediction,
                pending_confidence=confidence,
                pending_pattern=pattern,
            )
    movement_state = _fix68_movement_state(
        rows, history_sides, history_issues, prediction=prediction
    )  # fix68
    if movement_state["movements"]:
        pattern = (
            f"{pattern}|MOVEMENTS="
            + ",".join(movement_state["movements"])
        )  # fix68
    result.update(
        prediction=prediction,
        confidence=confidence,
        pattern=pattern,
        movements=movement_state["movements"],  # fix68
        movement_details=movement_state["movement_details"],  # fix68
        latest10=movement_state["latest10"],  # fix68
        blocks=movement_state["blocks"],  # fix68
        action="BET" if prediction else "SKIP",
        streak=streak,
        alternating_run=_fix57_alternating_run(sides),  # fix57
        runs=_fix57_runs(sides)[:6],  # fix57
        latest_number=rows[0].get("number"),  # fix57
        latest_color=_fix57_color(rows[0].get("number")),  # fix57
        last10_big=sides[:10].count("BIG"),
        last10_small=sides[:10].count("SMALL"),
        history=rows[:20],
    )
    if prediction:
        result["stake"] = plan[step - 1]
    return result


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *_args):
        pass

    def send_json(self, obj, status=200):
        body = json.dumps(obj, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        parsed = urlparse(self.path)
        query = parse_qs(parsed.query)

        def num(name, default):
            try:
                return float(query.get(name, [default])[0])
            except Exception:
                return float(default)

        with LOCK:
            state = dict(STATE)
        if parsed.path == "/live":  # fix112 live screen page
            body = b"<html><head><meta name=viewport content='width=device-width,initial-scale=1'><title>WINZY LIVE</title></head><body style='margin:0;background:#000;font-family:sans-serif'><div style='position:fixed;top:10px;right:10px;z-index:9;background:#111;padding:10px;border-radius:10px;color:#0f0'><b>WINZY LIVE</b><br><button onclick=ctl('start') style='background:green;color:#fff;padding:10px 18px;border:0;border-radius:8px'>START</button> <button onclick=ctl('stop') style='background:red;color:#fff;padding:10px 18px;border:0;border-radius:8px'>STOP</button><div id=st></div></div><img id=i style='width:100%'><script>var u=new URLSearchParams(location.search).get('u');function ctl(a){fetch('/control?u='+u+'&action='+a,{method:'POST'}).then(r=>r.text()).then(x=>document.getElementById('st').innerText=x)}setInterval(()=>{document.getElementById('i').src='/live.jpg?u='+u+'&t='+Date.now()},1000)</script></body></html>"
            self.send_response(200); self.send_header("Content-Type","text/html"); self.send_header("Content-Length",str(len(body))); self.end_headers(); self.wfile.write(body)
        elif parsed.path == "/live.jpg":  # fix112
            import base64 as _b64
            try:
                body = _b64.b64decode((state.get("live_shots") or {}).get(query.get("u",[""])[0]) or state.get("live_shot") or "")
            except Exception:
                body = b""
            self.send_response(200 if body else 404); self.send_header("Content-Type","image/jpeg"); self.send_header("Content-Length",str(len(body))); self.end_headers(); self.wfile.write(body)
        elif parsed.path == "/control_state":  # fix114
            self.send_json({"action": (state.get("controls") or {}).get(query.get("u",[""])[0], "start")})
        elif parsed.path == "/health":
            self.send_json({
                "ok": True,
                "ready": bool(state["ready"]),
                "server": "MXMOINFF_AI_ATO_BET_API",
                "error": state["error"],
                "guarantee": False,
            })
        elif parsed.path == "/panel":
            self.send_json({"panel": state["panel"], "error": state["error"]})
        elif parsed.path == "/dragon":
            self.send_json({"dragon": state["dragon"], "error": state["error"]})
        elif parsed.path in ("/top.json", "/plan"):
            self.send_json(build(
                balance=num("balance", 30),
                steps=int(num("steps", 3)),
                target=num("target", 40),
                step=int(num("step", 1)),
                source=query.get("source", ["browser"])[0],  # fix63
            ))
        else:
            self.send_json({"error": "not found"}, status=404)

    def do_POST(self):
        _pp = urlparse(self.path)
        if _pp.path == "/control":  # fix114 START/STOP from live link
            _q = parse_qs(_pp.query)
            with LOCK:
                STATE.setdefault("controls", {})[_q.get("u",[""])[0]] = _q.get("action",["start"])[0]
            self.send_json({"ok": True, "action": _q.get("action",["start"])[0]})
            return
        if _pp.path == "/live_shot":  # fix112
            try:
                length = int(self.headers.get("Content-Length") or 0)
                data = json.loads(self.rfile.read(length).decode("utf-8", "ignore") or "{}")
                with LOCK:
                    STATE["live_shot"] = str(data.get("screenshot_b64") or "")
                    STATE.setdefault("live_shots", {})[str(data.get("chat_id") or "")] = STATE["live_shot"]
                self.send_json({"ok": True})
            except Exception:
                self.send_json({"ok": False}, status=400)
            return
        # fix33: Worker-এর একই login session থেকে token নাও; আলাদা login নয়।
        if urlparse(self.path).path != "/token":
            self.send_json({"error": "not found"}, status=404)
            return
        try:
            length = int(self.headers.get("Content-Length") or 0)
            data = json.loads(self.rfile.read(length).decode("utf-8", "ignore") or "{}")
            token = str(data.get("token") or "")
        except Exception:
            token = ""
        if not token or PANEL_API is None:
            self.send_json({"ok": False}, status=400)
            return
        PANEL_API.token = token
        print(f"[PANEL] Worker token received len={len(token)}", flush=True)
        self.send_json({"ok": True, "token_len": len(token)})


def login_token():
    print("=== NEW WINGO PANEL+DRAGON API ===", flush=True)
    print("কোনো bet হবে না। Password/token print হবে না।", flush=True)
    phone = input("Phone (10 digit, 0 ছাড়া): ").strip()
    try:
        password = getpass.getpass("Password (শুধু এই Termux-এ): ")
    except Exception:
        password = input("Password: ")
    opts = Options()
    opts.binary_location = FIREFOX
    opts.add_argument("-headless")
    opts.add_argument("--width=412")
    opts.add_argument("--height=915")
    opts.set_preference("general.useragent.override", MOBILE_UA)
    driver = webdriver.Firefox(
        service=Service(executable_path=GECKO), options=opts
    )
    try:
        if not do_login(driver, phone, password):
            return ""
        time.sleep(3)
        lottery_url = driver.execute_script(
            "return localStorage.getItem('lotteryLoginUrl') || '';"
        )
        if not lottery_url:
            print("lotteryLoginUrl পাওয়া যায় নাই", flush=True)
            return ""
        driver.get(lottery_url)
        for _ in range(10):
            time.sleep(2)
            try:
                token = driver.execute_script(TOKEN_FROM_URL_JS)
            except Exception:
                token = ""
            if token:
                print(f"TOKEN OK len={len(token)}", flush=True)
                return token
        print("TOKEN পাওয়া যায় নাই", flush=True)
        return ""
    finally:
        try:
            driver.quit()
        except Exception:
            pass


if __name__ == "__main__":
    if os.environ.get("PANEL_NO_LOGIN") == "1":
        token = ""
        print("[PANEL] Worker login-এর token-এর অপেক্ষা; আলাদা Tigro login হবে না", flush=True)
    else:
        token = login_token()
        if not token:
            raise SystemExit(1)
    PANEL_API = Api(token)
    threading.Thread(target=refresh_loop, args=(PANEL_API,), daemon=True).start()
    print("[PANEL+DRAGON API] http://127.0.0.1:8768/top.json", flush=True)
    ThreadingHTTPServer(("127.0.0.1", 8768), Handler).serve_forever()

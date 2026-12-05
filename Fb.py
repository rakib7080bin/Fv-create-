#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
  ███████╗██╗██╗   ██╗ █████╗ ███╗   ███╗
  ██╔════╝██║╚██╗ ██╔╝██╔══██╗████╗ ████║
  ███████╗██║ ╚████╔╝ ███████║██╔████╔██║
  ╚════██║██║  ╚██╔╝  ██╔══██║██║╚██╔╝██║
  ███████║██║   ██║   ██║  ██║██║ ╚═╝ ██║
  ╚══════╝╚═╝   ╚═╝   ╚═╝  ╚═╝╚═╝     ╚═╝
        SIYAM TOOL  ::  v8.1  (lite mreg / no-otp / termux)
"""

import argparse
import csv
import json
import os
import random
import re
import shutil
import sys
import textwrap
import threading
import time
from urllib.parse import quote, unquote

# ─────────────────────────── terminal ───────────────────────────
def _tw():
    try:
        return max(30, min(shutil.get_terminal_size((50, 24)).columns - 6, 46))
    except Exception:
        return 40

WIDTH = _tw()
NOCOLOR = bool(os.environ.get("NO_COLOR")) or not sys.stdout.isatty()

def _c(code):
    return "" if NOCOLOR else code

R, B, DIM = _c("\033[0m"), _c("\033[1m"), _c("\033[2m")
CY, MG, YL = _c("\033[96m"), _c("\033[95m"), _c("\033[93m")
GR, RD, BL, WH, GY = _c("\033[92m"), _c("\033[91m"), _c("\033[94m"), _c("\033[97m"), _c("\033[90m")

os.system("")
try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

IS_TERMUX = "com.termux" in os.environ.get("PREFIX", "")

BASE        = os.path.dirname(os.path.abspath(__file__))
CONFIG_FILE = os.path.join(BASE, "siyam_config.json")
ACCOUNTS    = os.path.join(BASE, "siyam_accounts.txt")
ACCOUNTS_J  = os.path.join(BASE, "siyam_accounts.jsonl")
DONE_FILE   = os.path.join(BASE, "siyam_done.txt")
EXPORT_FILE = os.path.join(BASE, "siyam_export.csv")
LOGIN_SHEET = os.path.join(BASE, "siyam_login_sheet.csv")
PENDING     = os.path.join(BASE, "siyam_pending.json")
DEBUG_LOG   = os.path.join(BASE, "siyam_debug.log")
DEBUG_HTML  = os.path.join(BASE, "siyam_debug.html")
PROXY_FILE  = os.path.join(BASE, "proxies.txt")
COOKIE_FILE = os.path.join(BASE, "base_cookies.txt")

SUCCESS_NAME = "NEW_ACCOUNT_SUCCESS.txt"
DL_DIRS = ("/sdcard/Download", "/storage/emulated/0/Download",
           os.path.expanduser("~/storage/downloads"))

def success_path():
    for d in DL_DIRS:
        try:
            if os.path.isdir(d) and os.access(d, os.W_OK):
                return os.path.join(d, SUCCESS_NAME)
        except Exception:
            continue
    return os.path.join(BASE, SUCCESS_NAME)

def save_success(r):
    uid = (r.get("uid") or "").strip()
    pw = (r.get("pass") or r.get("password") or "").strip()
    if not uid or not pw:
        return False
    p = success_path()
    try:
        if os.path.exists(p):
            with open(p, encoding="utf-8", errors="ignore") as f:
                for l in f:
                    if l.split("|", 1)[0].strip() == uid:
                        return True
        with open(p, "a", encoding="utf-8") as f:
            f.write("%s|%s\n" % (uid, pw))
        _chmod600(p)
        return True
    except Exception as e:
        dlog("success save %s" % type(e).__name__)
        return False

IMPERSONATE = ["safari17_2_ios", "safari18_0_ios", "chrome124", "chrome120", "chrome110"]

LITE_UA = ("Mozilla/5.0 (Linux; Android 10; SM-A105F Build/QP1A.190711.020; wv) "
           "AppleWebKit/537.36 (KHTML, like Gecko) Version/4.0 Chrome/111.0.0.0 "
           "Mobile Safari/537.36 [FBAN/FBLITE;FBAV/400.0.0.10.101;FBPN/"
           "com.facebook.lite;FBLC/en_US;FBOS/10]")

FIRST_M = ["Hasan", "Siam", "Rakib", "Tanvir", "Nayeem", "Arif", "Sabbir",
           "Mehedi", "Rasel", "Fahim", "Shakib", "Noman", "Rifat", "Tamim",
           "Jahid", "Sohan", "Imran", "Rony", "Nabil", "Shanto"]
FIRST_F = ["Sadia", "Nusrat", "Tasnim", "Mim", "Rima", "Sumaiya", "Farhana",
           "Jannat", "Ayesha", "Sanjida", "Mitu", "Popy", "Shorna", "Laboni",
           "Tania", "Sraboni", "Nipa", "Anika", "Munia", "Joya"]
LAST_N  = ["Biswas", "Islam", "Hossain", "Ahmed", "Rahman", "Sarker", "Hasan",
           "Chowdhury", "Mia", "Sheikh", "Talukder", "Molla", "Howlader",
           "Bhuiyan", "Akter", "Khatun"]

# cc -> (national_length, trunk_prefix)
CC_INFO = {
    "880": (10, "0"), "91": (10, "0"), "92": (10, "0"), "94": (9, "0"),
    "977": (10, "0"), "1": (10, "1"), "44": (10, "0"), "61": (9, "0"),
    "62": (10, "0"), "60": (9, "0"), "65": (8, ""), "66": (9, "0"),
    "84": (9, "0"), "63": (10, "0"), "95": (9, "0"), "855": (9, "0"),
    "856": (9, "0"), "971": (9, "0"), "966": (9, "0"), "974": (8, ""),
    "965": (8, ""), "20": (10, "0"), "234": (10, "0"), "254": (9, "0"),
    "255": (9, "0"), "256": (9, "0"), "27": (9, "0"), "233": (9, "0"),
    "212": (9, "0"), "213": (9, "0"), "216": (8, ""), "90": (10, "0"),
    "98": (10, "0"), "7": (10, "8"), "380": (9, "0"), "48": (9, ""),
    "49": (10, "0"), "33": (9, "0"), "39": (10, ""), "34": (9, ""),
    "55": (11, "0"), "52": (10, ""), "54": (10, "0"), "57": (10, "0"),
}

ERR_WORDS = [
    ("already registered", "USED"), ("already have an account", "USED"),
    ("already been registered", "USED"), ("already taken", "USED"),
    ("too many", "LIMIT"), ("try again later", "LIMIT"),
    ("reached the limit", "LIMIT"), ("temporarily blocked", "LIMIT"),
    ("valid phone", "BADNUM"), ("valid number", "BADNUM"),
    ("valid mobile", "BADNUM"), ("different number", "BADNUM"),
    ("please enter a valid", "BADNUM"), ("isn't valid", "BADNUM"),
    ("invalid number", "BADNUM"), ("not a valid", "BADNUM"),
    ("couldn't create your account", "FAIL"), ("wasn't created", "FAIL"),
    ("please choose a password", "FAIL"),
]

CONFIRM_WORDS = ("confirmation code", "enter the code", "confirm your phone",
                 "confirmphone", "sent you a code", "confirm your number",
                 "confirm your mobile")
SKIP_HINTS = ("skip", "not now", "not, now", "later", "remind me")

DEFAULT_COOKIES = ("datr=grH-ajAa3QHSpdncPvhXTgGu; m_pixel_ratio=2; wd=360x800; "
                   "ps_l=0; ps_n=0")

# ─────────────────────────── utils ───────────────────────────
def clr():
    os.system("cls" if os.name == "nt" else "clear")

def w(t="", end="\n"):
    sys.stdout.write(str(t) + end)
    sys.stdout.flush()

def rule(ch="─", n=None, col=None):
    w((col or GY) + "  " + ch * (n or WIDTH + 2) + R)

def pause():
    w()
    try:
        input(GY + "  ↩ Enter..." + R)
    except EOFError:
        pass

def dlog(m):
    try:
        with open(DEBUG_LOG, "a", encoding="utf-8") as f:
            f.write("[%s] %s\n" % (time.strftime("%H:%M:%S"), m))
    except Exception:
        pass

def _chmod600(p):
    try:
        os.chmod(p, 0o600)
    except Exception:
        pass

# ─────────────────────────── config ───────────────────────────
DEFAULTS = {"password": "", "cc": "880", "proxy": "", "delay": 8,
            "retries": 6, "timeout": 35, "skip_probe": True}

def load_cfg():
    d = dict(DEFAULTS)
    try:
        with open(CONFIG_FILE) as f:
            d.update(json.load(f))
    except Exception:
        pass
    return d

def save_cfg(c):
    try:
        with open(CONFIG_FILE, "w") as f:
            json.dump(c, f, indent=2)
        _chmod600(CONFIG_FILE)
    except Exception:
        pass

def load_proxies():
    o = []
    try:
        with open(PROXY_FILE) as f:
            for l in f:
                p = l.strip()
                if p and not p.startswith("#"):
                    o.append(p)
    except Exception:
        pass
    return o

def base_cookies():
    try:
        with open(COOKIE_FILE) as f:
            return f.read().strip()
    except Exception:
        try:
            with open(COOKIE_FILE, "w") as f:
                f.write(DEFAULT_COOKIES)
        except Exception:
            pass
        return DEFAULT_COOKIES

def mask(p):
    if not p:
        return GY + "(not set)" + R
    if len(p) <= 4:
        return "*" * len(p)
    return p[:2] + "*" * (len(p) - 4) + p[-2:]

# ─────────────────────────── numbers ───────────────────────────
def norm_number(raw, cc):
    d = re.sub(r"\D", "", raw or "")
    if not d:
        return ""
    if d.startswith("00"):
        d = d[2:]
    nat, trunk = CC_INFO.get(cc, (0, "0"))
    if not d.startswith(cc):
        if trunk and d.startswith(trunk):
            d = d[len(trunk):]
        d = cc + d
    if nat and len(d) < len(cc) + nat - 2:
        return ""
    if len(d) > 15:
        return ""
    return d

def variants(num, cc):
    d = re.sub(r"\D", "", num or "")
    if not d:
        return [""]
    out = [d, "+" + d, "00" + d]
    nat, trunk = CC_INFO.get(cc, (0, "0"))
    if d.startswith(cc) and len(d) > len(cc) + 5:
        out.append((trunk or "") + d[len(cc):])
    seen, res = set(), []
    for x in out:
        if x not in seen:
            seen.add(x)
            res.append(x)
    return res

def jazoest(lsd):
    return ("2" + "".join(str(ord(c)) for c in lsd)) if lsd else ""

def printer_id():
    return "".join(random.choice("0123456789abcdef") for _ in range(32))

TP = [r'name="%s"[^>]*?value="([^"]+)"',
      r'value="([^"]+)"[^>]*?name="%s"',
      r'"%s"\s*:\s*"([^"]+)"']

TOK_RE = re.compile(r"e_token=([A-Za-z0-9_\-]{6,})")

def tok(h, n):
    for p in TP:
        m = re.search(p % n, h)
        if m:
            return m.group(1)
    return ""

def read_form(html):
    blks = re.findall(r"<form[^>]*>.*?</form>", html or "", re.S | re.I)
    if blks:
        blks.sort(key=lambda b: ("reg_email__" not in b, -len(b)))
        blk = blks[0]
    else:
        blk = html or ""
    m = re.search(r'action="([^"]+)"', blk, re.I)
    action = (m.group(1) if m else "").replace("&amp;", "&")
    inputs, selects = {}, {}
    for t in re.findall(r"<input[^>]*>", blk, re.I):
        n = re.search(r'name="([^"]+)"', t)
        if not n:
            continue
        ty = re.search(r'type="([^"]+)"', t)
        vv = re.search(r'value="([^"]*)"', t)
        inputs[n.group(1)] = ((ty.group(1).lower() if ty else "text"),
                              (vv.group(1) if vv else ""))
    for sm in re.findall(r"<select[^>]*>.*?</select>", blk, re.S | re.I):
        n = re.search(r'name="([^"]+)"', sm)
        if not n:
            continue
        opts = []
        for om in re.findall(r"<option[^>]*>(.*?)</option>", sm, re.S | re.I):
            val = re.search(r'value="([^"]*)"', om)
            txt = re.sub(r"<[^>]+>", "", om).strip()
            opts.append((val.group(1) if val else txt, txt))
        selects[n.group(1)] = opts
    return action, inputs, selects

# ─────────────────────────── engine ───────────────────────────
HAVE_CFFI = False
try:
    from curl_cffi import requests as cffi_requests
    HAVE_CFFI = True
except Exception:
    pass

import requests as plain_requests

def _mk_cookie(name, value, domain=".facebook.com", path="/"):
    try:
        from requests.cookies import create_cookie
        return create_cookie(name, value, domain=domain, path=path)
    except Exception:
        from http.cookiejar import Cookie
        return Cookie(0, name, value, None, False, domain, True,
                      domain.startswith("."), path, True, False, None,
                      True, None, None, {})

def set_ck(s, name, value):
    for fn in (
        lambda: s.cookies.set(name, value, domain=".facebook.com", path="/"),
        lambda: s.cookies.set_cookie(_mk_cookie(name, value)),
        lambda: s.cookies.__setitem__(name, value),
    ):
        try:
            fn()
            return True
        except Exception:
            continue
    return False

def seed(s):
    for part in base_cookies().replace("\n", ";").split(";"):
        if "=" not in part:
            continue
        k, v = part.split("=", 1)
        k, v = k.strip(), v.strip()
        if k:
            set_ck(s, k, v)

def new_session(cfg, proxy=None):
    s = None
    if HAVE_CFFI:
        for imp in random.sample(IMPERSONATE, len(IMPERSONATE)):
            try:
                s = cffi_requests.Session(impersonate=imp)
                break
            except Exception:
                continue
    if s is None:
        s = plain_requests.Session()
    s.headers.update({
        "User-Agent": LITE_UA,
        "Accept-Language": "en-US,en;q=0.9",
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
        "X-Requested-With": "com.facebook.lite",
        "Cache-Control": "max-age=0",
    })
    px = proxy or (cfg.get("proxy") or "").strip()
    if px:
        s.proxies = {"http": px, "https": px}
    seed(s)
    return s

def ck(s):
    for fn in (lambda: dict(s.cookies.get_dict()),
               lambda: {c.name: c.value for c in s.cookies.jar},
               lambda: dict(s.cookies)):
        try:
            return fn()
        except Exception:
            continue
    return {}

def set_xref(s, qs, path="/mreg"):
    r = path + qs
    val = quote(json.dumps({"r": r, "h": r, "s": "m"}, separators=(",", ":")), safe="")
    set_ck(s, "x-referer", val)

SPIN = list("⠋⠙⠹⠸⠼⠴⠦⠧⠇⠏")

class Spin:
    def __init__(self, l):
        self.l, self.on = l, False

    def _r(self):
        i = 0
        while self.on:
            w("\r  " + CY + SPIN[i % 10] + R + GY + " " + self.l + R, end="")
            i += 1
            time.sleep(0.08)
        w("\r" + " " * (WIDTH + 6) + "\r", end="")

    def start(self):
        if NOCOLOR:
            w("  · " + self.l + "...")
            return
        self.on = True
        threading.Thread(target=self._r, daemon=True).start()

    def stop(self):
        self.on = False
        time.sleep(0.1)

def from_xref(s):
    try:
        raw = ck(s).get("x-referer", "")
        if not raw:
            return "", "", ""
        dec = unquote(raw)
        e = re.search(r"e_token=([A-Za-z0-9_\-]+)", dec)
        d = re.search(r"d_hash=([A-Fa-f0-9]+)", dec)
        c = re.search(r"cid=(\d+)", dec)
        return (e.group(1) if e else "", d.group(1) if d else "", c.group(1) if c else "")
    except Exception:
        return "", "", ""

HOSTS = (("https://m.facebook.com/reg/", "https://m.facebook.com/"),
         ("https://mbasic.facebook.com/reg/", "https://mbasic.facebook.com/"),
         ("https://m.facebook.com/reg/?cid=103&refid=8", "https://m.facebook.com/"))

def _grab_tokens(html, url, xref):
    blob = (html or "") + "\n" + unquote(url or "") + "\n" + unquote(xref or "")
    e = d = c = ""
    m = TOK_RE.search(blob)
    if m:
        e = m.group(1)
    m = re.search(r"d_hash=([A-Fa-f0-9]{6,})", blob)
    if m:
        d = m.group(1)
    m = re.search(r"cid=(\d{1,6})", blob)
    if m:
        c = m.group(1)
    return e, d, c

def harvest(s, trace, cfg):
    """token optional — ফর্মের action fallback হিসেবে ব্যবহার হয়"""
    try:
        s.get("https://m.facebook.com/", timeout=cfg["timeout"], allow_redirects=True)
    except Exception as e:
        trace.append("home net %s" % type(e).__name__)

    for url, ref in HOSTS:
        host = url.split("//")[1].split("/")[0]
        try:
            r = s.get(url, timeout=cfg["timeout"], allow_redirects=True,
                      headers={"Referer": ref})
        except Exception as e:
            trace.append("reg net %s" % type(e).__name__)
            continue
        trace.append("reg %s/%dB" % (r.status_code, len(r.text or "")))
        if r.status_code != 200:
            continue

        html = r.text or ""
        act, inputs, selects = read_form(html)
        lsd = tok(html, "lsd") or inputs.get("lsd", ("", ""))[1]
        if not lsd:
            trace.append("no lsd @%s" % host)
            continue
        if "reg_email__" not in html:
            trace.append("no reg field @%s" % host)

        e2, d2, c2 = from_xref(s)
        etok = inputs.get("e_token", ("", ""))[1] or tok(html, "e_token") or e2
        dhash = inputs.get("d_hash", ("", ""))[1] or tok(html, "d_hash") or d2
        cid = inputs.get("cid", ("", ""))[1] or c2
        e3, d3, c3 = _grab_tokens(html, r.url, ck(s).get("x-referer", ""))
        etok, dhash, cid = etok or e3, dhash or d3, cid or c3
        if not etok and act:
            m = TOK_RE.search(act)
            if m:
                etok = m.group(1)

        base = "https://" + host
        q = []
        if etok:
            q.append("e_token=" + etok)
        if dhash:
            q.append("d_hash=" + dhash)
        if cid:
            q.append("cid=" + cid)
        q += ["app_version=310", "tg=201", "cct=0", "src=0", "soft=hjk"]
        qs = "?" + "&".join(q)

        acts = []
        if act:
            acts.append(act if act.startswith("http") else base + act)
        acts += [base + "/reg/submit/" + qs, base + "/mreg/submit/" + qs]
        seen = []
        for a in acts:
            if a not in seen:
                seen.append(a)

        trace.append("tok e=%s d=%s f=%d" % ("y" if etok else "n",
                                             "y" if dhash else "n", len(inputs)))
        return {"inputs": inputs, "selects": selects, "actions": seen, "base": base,
                "lsd": lsd, "etok": etok, "dhash": dhash, "cid": cid,
                "src": url, "qs": qs}
    return None

def build_payload(tk, p, phone, cc):
    data = {}
    for name, (typ, val) in tk["inputs"].items():
        if typ == "hidden" or name.lower() in ("lsd", "jazoest"):
            data[name] = val
    for name, opts in tk["selects"].items():
        n = name.lower()
        if "month" in n:
            want = str(p["bm"])
        elif "day" in n:
            want = str(p["bd"])
        elif "year" in n:
            want = str(p["by"])
        elif "country" in n:
            want = cc
        elif "sex" in n or "gender" in n:
            want = p["sex"]
        else:
            continue
        for v, t in opts:
            if v == want or t.strip().startswith(want):
                data[name] = v
                break

    data.update({
        "firstname": p["first"], "lastname": p["last"],
        "reg_email__": phone, "reg_email_confirmation__": phone,
        "reg_passwd__": p["password"], "sex": p["sex"],
        "birthday_month": str(p["bm"]), "birthday_day": str(p["bd"]),
        "birthday_year": str(p["by"]),
        "did_use_phone": "1", "__CONFIRM__": "1", "terms": "on",
        "submit": "Sign Up", "lsd": tk["lsd"], "jazoest": jazoest(tk["lsd"]),
        "app_version": "310", "tg": "201", "cct": "0", "src": "0", "soft": "hjk",
    })
    if tk["etok"]:
        data["e_token"] = tk["etok"]
    if tk["dhash"]:
        data["d_hash"] = tk["dhash"]
    if tk["cid"]:
        data["cid"] = tk["cid"]
    for k in list(data):
        if "country" in k.lower():
            data[k] = cc
    data.pop("password", None)
    return data

def looks_done(s, text):
    if ck(s).get("c_user"):
        return True
    low = (text or "").lower()
    if any(x in low for x in CONFIRM_WORDS):
        return True
    return any(p in low for p, _ in ERR_WORDS)

# ── skip / login ──
def try_skip(s, html, base, cfg):
    for m in re.finditer(r'<a[^>]+href="([^"]+)"[^>]*>(.*?)</a>', html or "", re.S | re.I):
        url = m.group(1).replace("&amp;", "&")
        txt = re.sub(r"<[^>]+>", " ", m.group(2)).strip().lower()
        if not any(h in txt for h in SKIP_HINTS):
            continue
        u = url if url.startswith("http") else base + url
        try:
            r = s.get(u, timeout=cfg["timeout"], allow_redirects=True)
        except Exception:
            continue
        if ck(s).get("c_user"):
            return True, r
    for m in re.finditer(r'<form[^>]*>.*?</form>', html or "", re.S | re.I):
        if not re.search(r'name="(skip|not_now|action)"', m.group(0), re.I):
            continue
        act, inputs, _ = read_form(m.group(0))
        if not act:
            continue
        u = act if act.startswith("http") else base + act
        data = {k: v[1] for k, v in inputs.items()}
        data.setdefault("skip", "1")
        try:
            r = s.post(u, data=data, timeout=cfg["timeout"], allow_redirects=True)
        except Exception:
            continue
        if ck(s).get("c_user"):
            return True, r
    return False, None

def login_uid(phone, pw, cfg, cookies):
    s = new_session(cfg)
    for k, v in (cookies or {}).items():
        set_ck(s, k, v)
    try:
        r = s.get("https://m.facebook.com/login/", timeout=cfg["timeout"], allow_redirects=True)
    except Exception as e:
        dlog("login get %s" % type(e).__name__)
        return "", {}

    html = r.text or ""
    lsd = tok(html, "lsd")
    act, inputs, _ = read_form(html)
    data = {"email": phone, "pass": pw, "login": "Log In"}
    if lsd:
        data.update({"lsd": lsd, "jazoest": jazoest(lsd)})
    for k, (t, v) in inputs.items():
        if t == "hidden":
            data.setdefault(k, v)
    if not act:
        act = "/login/device-based/regular/login/"
    url = act if act.startswith("http") else "https://m.facebook.com" + act
    try:
        s.post(url, data=data, timeout=cfg["timeout"], allow_redirects=True,
               headers={"Referer": "https://m.facebook.com/login/",
                        "Origin": "https://m.facebook.com",
                        "Content-Type": "application/x-www-form-urlencoded"})
    except Exception as e:
        dlog("login post %s" % type(e).__name__)

    c = ck(s)
    if c.get("c_user"):
        return c["c_user"], c
    try:
        r2 = s.get("https://mbasic.facebook.com/profile.php",
                   timeout=cfg["timeout"], allow_redirects=True)
        m = re.search(r"[?&]id=(\d{6,})", r2.url or "")
        if m:
            return m.group(1), ck(s)
    except Exception:
        pass
    return "", c

def one_attempt(p, cfg, trace, fmt, proxy):
    s = new_session(cfg, proxy)
    tk = harvest(s, trace, cfg)
    if not tk:
        raise RuntimeError("no token | " + " , ".join(trace[-3:]))

    phone = re.sub(r"\D", "", fmt)
    data = build_payload(tk, p, phone, cfg["cc"])
    set_xref(s, tk["qs"])

    pr, best = None, None
    for act in tk["actions"]:
        try:
            time.sleep(random.uniform(0.5, 1.4))
            pr = s.post(act, data=data, timeout=cfg["timeout"] + 10, allow_redirects=True,
                        headers={"Referer": tk["base"] + "/reg/" + tk["qs"],
                                 "Origin": tk["base"],
                                 "Content-Type": "application/x-www-form-urlencoded"})
            trace.append("post %s -> %s/%dB" % (act.split("facebook.com")[-1][:20],
                                                pr.status_code, len(pr.text or "")))
            if pr.status_code < 400 and len(pr.text or "") > 800:
                best = pr
                if looks_done(s, pr.text):
                    break
        except Exception as e:
            trace.append("post err %s" % type(e).__name__)
    pr = best or pr
    if pr is None:
        raise RuntimeError("all submit paths failed")

    body = pr.text or ""
    low = body.lower()

    if ck(s).get("c_user"):
        return {"status": "OK", "uid": ck(s)["c_user"], "cookies": ck(s),
                "fmt": fmt, "confirmed": True}

    a2, f2, _ = read_form(body)
    is_confirm = any(x in low for x in CONFIRM_WORDS) or (a2 and "confirm" in a2.lower())

    if is_confirm and cfg.get("skip_probe", True):
        ok, _ = try_skip(s, body, tk["base"], cfg)
        if ok:
            return {"status": "OK", "uid": ck(s).get("c_user", ""), "cookies": ck(s),
                    "fmt": fmt, "confirmed": True}

    uid, lc = login_uid(phone, p["password"], cfg, ck(s))
    if uid:
        return {"status": "OK", "uid": uid, "cookies": lc or ck(s),
                "fmt": fmt, "confirmed": not is_confirm}

    if is_confirm:
        return {"status": "CONFIRM", "uid": "", "cookies": ck(s), "action": a2,
                "fields": {k: v[1] for k, v in f2.items()},
                "confirm_url": pr.url, "fmt": fmt, "confirmed": False}

    for phrase, st in ERR_WORDS:
        if phrase in low:
            return {"status": st, "uid": "", "cookies": ck(s), "err": phrase, "fmt": fmt}

    if "checkpoint" in (pr.url or "") or "checkpoint" in low:
        return {"status": "CHECKPOINT", "uid": "", "cookies": ck(s),
                "err": "checkpoint on submit", "fmt": fmt}

    if "reg_email__" in body:
        raw = re.findall(r'class="[^"]*(?:error|_5s6c|mfsm)[^"]*"[^>]*>(.*?)<', body, re.S)
        msg = " | ".join(re.sub(r"<[^>]+>", " ", x).strip() for x in raw)[:140]
        return {"status": "FAIL", "uid": "", "cookies": ck(s),
                "err": "re-render: " + (msg or "no msg"), "fmt": fmt}

    try:
        with open(DEBUG_HTML, "w", encoding="utf-8", errors="replace") as f:
            f.write(body)
    except Exception:
        pass
    return {"status": "FAIL", "uid": "", "cookies": ck(s),
            "err": "unknown %s" % pr.status_code, "fmt": fmt}

def create_account(phone, pw, cfg, proxies):
    if random.random() < 0.5:
        first, sex = random.choice(FIRST_F), "1"
    else:
        first, sex = random.choice(FIRST_M), "2"
    p = {"phone": phone, "password": pw, "first": first,
         "last": random.choice(LAST_N), "sex": sex,
         "by": random.randint(1992, 2005), "bm": random.randint(1, 12),
         "bd": random.randint(1, 28)}
    name = "%s %s" % (first, p["last"])

    fmts = variants(phone, cfg["cc"])
    pool = list(proxies)
    random.shuffle(pool)
    trace, err = [], ""
    tries = max(2, int(cfg.get("retries", 6)))

    for i in range(tries):
        fmt = fmts[min(i // 2, len(fmts) - 1)]
        px = pool[i % len(pool)] if pool else None
        try:
            r = one_attempt(p, cfg, trace, fmt, px)
            r.update({"name": name, "pass": pw, "phone": phone})
            if r["status"] == "OK":
                if not r.get("uid"):
                    r["uid"] = resolve_uid(r.get("cookies", {}), cfg)
                return r
            if r["status"] in ("USED", "LIMIT", "CONFIRM"):
                return r
            if r["status"] == "BADNUM":
                err = "invalid format (%s)" % fmt
                continue
            return r
        except Exception as e:
            err = "%s: %s" % (type(e).__name__, str(e)[:60])
            dlog("try %d %s -> %s" % (i + 1, phone, err))
            time.sleep(random.uniform(1.0, 2.2))

    return {"status": "FAIL", "name": name, "pass": pw, "phone": phone, "uid": "",
            "cookies": {}, "err": err or "unknown"}

def resolve_uid(c, cfg):
    uid, _ = login_uid("", "", cfg, c)
    return uid

def do_confirm(item, code, cfg):
    s = new_session(cfg)
    for k, v in (item.get("cookies") or {}).items():
        set_ck(s, k, v)
    act, flds = item.get("action") or "", dict(item.get("fields") or {})
    if not act:
        try:
            r = s.get(item.get("confirm_url") or "https://m.facebook.com/confirmphone.php",
                      timeout=cfg["timeout"], allow_redirects=True)
        except Exception as e:
            return {"status": "FAIL", "err": type(e).__name__}
        act, f2, _ = read_form(r.text or "")
        flds = {k: v[1] for k, v in f2.items()}
    if not act:
        return {"status": "FAIL", "err": "no confirm form"}
    m = re.match(r"(https?://[^/]+)", act)
    base = m.group(1) if m else "https://m.facebook.com"
    if act.startswith("/"):
        act = base + act
    fld = next((k for k in ("code", "sms_code", "pin", "approvals_code") if k in flds), "code")
    flds[fld] = code
    try:
        r = s.post(act, data=flds, timeout=cfg["timeout"] + 5, allow_redirects=True,
                   headers={"Referer": item.get("confirm_url") or act, "Origin": base,
                            "Content-Type": "application/x-www-form-urlencoded"})
    except Exception as e:
        return {"status": "FAIL", "err": type(e).__name__}
    c = ck(s)
    low = (r.text or "").lower()
    if c.get("c_user"):
        return {"status": "OK", "uid": c["c_user"], "cookies": c}
    if "incorrect" in low or "wrong" in low:
        return {"status": "WRONG"}
    a2, f2, _ = read_form(r.text or "")
    if a2 and "confirm" in a2.lower():
        item["action"] = a2
        item["fields"] = {k: v[1] for k, v in f2.items()}
        item["cookies"] = c
        return {"status": "RETRY"}
    return {"status": "FAIL", "err": "confirm rejected"}

# ─────────────────────────── storage ───────────────────────────
def load_pending():
    try:
        with open(PENDING) as f:
            return json.load(f)
    except Exception:
        return []

def save_pending(x):
    try:
        with open(PENDING, "w") as f:
            json.dump(x, f, indent=1)
    except Exception:
        pass

def push_pending(i):
    x = load_pending()
    x.append(i)
    save_pending(x)

def mark_done(num):
    try:
        with open(DONE_FILE, "a") as f:
            f.write(num + "\n")
    except Exception:
        pass

def load_done():
    try:
        with open(DONE_FILE) as f:
            return {l.strip() for l in f if l.strip()}
    except Exception:
        return set()

def store(r, pid, st, cstr):
    try:
        with open(ACCOUNTS, "a", encoding="utf-8") as f:
            f.write("\n===== %s =====\n" % time.strftime("%Y-%m-%d %H:%M:%S"))
            f.write("NAME    : %s\nNUMBER  : +%s\nPASSWORD: %s\nUID     : %s\n"
                    "STATUS  : %s\nPRINTER : %s\nCOOKIE  : %s\n"
                    % (r["name"], r["phone"], r["pass"], r.get("uid", ""), st, pid, cstr))
        _chmod600(ACCOUNTS)
    except Exception:
        pass
    try:
        with open(ACCOUNTS_J, "a", encoding="utf-8") as f:
            f.write(json.dumps({
                "ts": int(time.time()), "name": r["name"], "number": r["phone"],
                "password": r["pass"], "uid": r.get("uid", ""), "status": st,
                "confirmed": bool(r.get("confirmed")), "printer": pid,
                "cookies": r.get("cookies", {}), "err": r.get("err", ""),
            }, ensure_ascii=False) + "\n")
        _chmod600(ACCOUNTS_J)
    except Exception:
        pass

# ─────────────────────────── box ───────────────────────────
def btop(): w(GY + " ┌" + "─" * WIDTH + "┐" + R)
def bsep(): w(GY + " ├" + "─" * WIDTH + "┤" + R)
def bbot(): w(GY + " └" + "─" * WIDTH + "┘" + R)

def bhead(idx, tag, col):
    left = " #%-3d" % idx
    pad = max(1, WIDTH - len(left) - len(tag))
    w(GY + " │" + R + B + WH + left + R + " " * pad + col + tag + R + GY + "│" + R)

def bline(label, val, col=WH):
    plain = " %-10s ▸ " % label
    room = WIDTH - len(plain) - 1
    v = str(val)
    if len(v) > room:
        v = v[:room - 3] + "..."
    pad = WIDTH - len(plain) - len(v)
    w(GY + " │" + R + CY + plain + R + col + v + R + " " * max(0, pad) + GY + "│" + R)

TAGS = {"OK": ("[ READY ]", GR), "CONFIRM": ("[ NEEDS CODE ]", YL),
        "CHECKPOINT": ("[ CHECKPOINT ]", YL), "USED": ("[ USED ]", MG),
        "LIMIT": ("[ LIMIT ]", BL), "BADNUM": ("[ BADNUM ]", RD),
        "FAIL": ("[ FAIL ]", RD)}

def acc_box(idx, r):
    pid = printer_id()
    c = r.get("cookies", {})
    cstr = "; ".join("%s=%s" % (k, v) for k, v in c.items()) or "-"
    st = r["status"]
    tag, col = TAGS.get(st, TAGS["FAIL"])
    btop(); bhead(idx, tag, col); bsep()
    bline("NAME", r["name"], WH)
    bline("NUMBER", "+" + r["phone"], GR)
    bline("PASSWORD", r["pass"], YL)
    bline("UID", r.get("uid") or "-", GR if r.get("uid") else GY)
    bline("SESSION", "live" if r.get("confirmed") else ("pending" if st == "CONFIRM" else "-"), GY)
    bline("PRINTER ID", pid, GY)
    bline("COOKIE", cstr, DIM)
    bline("FMT", r.get("fmt") or "-", GY)
    bbot()
    if r.get("err"):
        for ln in textwrap.wrap("↳ " + str(r["err"]), WIDTH - 4)[:3]:
            w("  " + RD + ln + R)
    if st in ("OK", "CONFIRM"):
        store(r, pid, st, cstr)
    if st == "OK" and save_success(r):
        w("  " + GR + "→ success log: " + R + DIM + success_path() + R)

# ─────────────────────────── banner / menu ───────────────────────────
BANNER = [" ███████╗██╗██╗   ██╗ █████╗ ███╗   ███╗",
          " ██╔════╝██║╚██╗ ██╔╝██╔══██╗████╗ ████║",
          " ███████╗██║ ╚████╔╝ ███████║██╔████╔██║",
          " ╚════██║██║  ╚██╔╝  ██╔══██║██║╚██╔╝██║",
          " ███████║██║   ██║   ██║  ██║██║ ╚═╝ ██║",
          " ╚══════╝╚═╝   ╚═╝   ╚═╝  ╚═╝╚═╝     ╚═╝"]

def banner():
    global WIDTH
    WIDTH = _tw()
    clr()
    for ln, c in zip(BANNER, [CY, CY, BL, MG, MG, MG]):
        w(B + c + ln + R)
    w()
    w(B + MG + "      T  O  O  L" + R + GY + "  |  FB Auto Creator" + R)
    rule("━", WIDTH + 2, CY)
    eng = "lite mreg" + (" + cffi" if HAVE_CFFI else " + requests")
    w(GY + "  engine: " + R + YL + eng + R + GY + " · " + R + GR + "v8.1" + R +
      GY + ("  [termux]" if IS_TERMUX else "") + R)
    rule("━", WIDTH + 2, CY)
    w()

def menu(cfg):
    banner()
    pend = len(load_pending())
    items = [
        ("1", GR, "Start creator (no OTP)", True),
        ("2", YL, "Confirm queue (%d)" % pend, True),
        ("3", CY, "Change password", False),
        ("4", CY, "View password", False),
        ("5", CY, "Settings", False),
        ("6", CY, "Load numbers from file", False),
        ("7", CY, "Diagnose", False),
        ("8", CY, "Export accounts (csv)", False),
        ("9", CY, "Export login sheet", False),
        ("d", CY, "Deps / Termux check", False),
        ("0", RD, "Exit", False),
    ]
    btop()
    w(GY + " │" + R + B + CY + " MAIN MENU" + R + " " * (WIDTH - 10) + GY + "│" + R)
    bsep()
    for k, col, label, _ in items:
        line = " [%s]  %s" % (k, label)
        w(GY + " │" + R + col + line + R + " " * max(1, WIDTH - len(line)) + GY + "│" + R)
        if k == "1":
            line = "      pass: " + mask(cfg["password"])
            w(GY + " │" + R + line + R + " " * max(1, WIDTH - len(line) + 8) + GY + "│" + R)
    bbot()
    w()
    try:
        return input(MG + "  ❯ Choose : " + R).strip().lower()
    except EOFError:
        return "0"

# ─────────────────────────── screens ───────────────────────────
def change_password(cfg):
    banner()
    w(B + CY + "  NEW PASSWORD" + R); rule()
    while True:
        a = input(GY + "  Password : " + R).strip()
        if len(a) < 6:
            w(RD + "  min 6 chars." + R); continue
        if a.lower() in ("123456", "password", "111111"):
            w(YL + "  weak but ok." + R)
        b = input(GY + "  Confirm  : " + R).strip()
        if a != b:
            w(RD + "  mismatch." + R); continue
        cfg["password"] = a
        save_cfg(cfg)
        w(); w(GR + "  saved → " + R + YL + mask(a) + R)
        pause(); return

def view_password(cfg):
    banner()
    w(B + CY + "  SAVED PASSWORD" + R); rule()
    w("  " + YL + (cfg["password"] or "(empty)") + R); pause()

def settings(cfg):
    banner()
    w(B + CY + "  SETTINGS" + R); rule()
    w(GY + "  cc      : " + R + YL + cfg["cc"] + R)
    w(GY + "  proxy   : " + R + YL + (cfg["proxy"] or "none") + R)
    w(GY + "  delay   : " + R + YL + str(cfg["delay"]) + R)
    w(GY + "  retries : " + R + YL + str(cfg["retries"]) + R)
    w(GY + "  timeout : " + R + YL + str(cfg["timeout"]) + R)
    w(GY + "  skip    : " + R + YL + ("on" if cfg["skip_probe"] else "off") + R)
    w(GY + "  proxies : " + R + YL + str(len(load_proxies())) + " in file" + R)
    w()
    cc = input(GY + "  cc [Enter=keep] : " + R).strip()
    if cc:
        cc = re.sub(r"\D", "", cc)
        if cc:
            cfg["cc"] = cc
    px = input(GY + "  default proxy [Enter=keep, - = clear] : " + R).strip()
    if px == "-":
        cfg["proxy"] = ""
    elif px:
        cfg["proxy"] = px
    dl = input(GY + "  delay [Enter=keep] : " + R).strip()
    if dl.isdigit():
        cfg["delay"] = int(dl)
    rt = input(GY + "  retries [Enter=keep] : " + R).strip()
    if rt.isdigit():
        cfg["retries"] = max(2, int(rt))
    sk = input(GY + "  skip probe on/off [Enter=keep] : " + R).strip().lower()
    if sk in ("on", "off"):
        cfg["skip_probe"] = sk == "on"
    save_cfg(cfg)
    w(GR + "  saved." + R); pause()

def deps_check(cfg):
    banner()
    w(B + CY + "  DEPS / TERMUX" + R); rule()
    w(GY + "  python  : " + R + YL + sys.version.split()[0] + R)
    w(GY + "  termux  : " + R + YL + ("yes" if IS_TERMUX else "no") + R)
    w(GY + "  curl_cffi: " + R + (GR + "ok" + R if HAVE_CFFI else RD + "missing" + R))
    w(GY + "  requests: " + R + GR + "ok" + R)
    w()
    if not HAVE_CFFI:
        w(YL + "  cffi ছাড়াও চলবে, শুধু TLS fingerprint কম ভালো।" + R)
        w(GY + "  Termux install:" + R)
        w("    pkg install -y python clang libcurl openssl" + R)
        w("    pip install -U requests curl_cffi" + R)
    if IS_TERMUX:
        w(); w(GY + "  termux-setup-storage  → /sdcard থেকে ফাইল নিতে" + R)
        w(GY + "  termux-wake-lock      → ব্যাকগ্রাউন্ডে চলতে" + R)
    pause()

def diagnose(cfg):
    banner()
    w(B + CY + "  DIAGNOSE" + R); rule()
    tr = []
    s = new_session(cfg)
    tk = harvest(s, tr, cfg)
    for l in tr:
        w("  " + (GR if ("200" in l or "ok" in l or "e=y" in l) else GY) + l + R)
    w()
    if tk:
        w(GR + "  TOKEN OK  src=" + tk["src"] + R)
        w(GY + "  etoken: " + R + DIM + (tk["etok"][:26] or "-") + R)
        w(GY + "  dhash : " + R + DIM + (tk["dhash"] or "-") + R)
        w(GY + "  lsd   : " + R + DIM + (tk["lsd"][:18] or "-") + R)
        w(GY + "  posts : " + R + DIM + " | ".join(a.split("facebook.com")[-1][:22]
                                                  for a in tk["actions"]) + R)
        w(GY + "  fields: " + R + DIM + ", ".join(list(tk["inputs"])[:10]) + R)
    else:
        w(RD + "  no token" + R)
        w(GY + "  cookies: " + R + DIM + (", ".join(ck(s)) or "none") + R)
        w(YL + "  proxy বদলে দেখো, নয়তো মোবাইল ডেটা দিয়ে চেষ্টা করো।" + R)
    pause()

def export_csv():
    banner()
    w(B + CY + "  EXPORT CSV" + R); rule()
    if not os.path.exists(ACCOUNTS):
        w(RD + "  nothing yet." + R); pause(); return
    rows = []
    try:
        with open(ACCOUNTS, encoding="utf-8") as f:
            txt = f.read()
        for blk in txt.split("=====")[1:]:
            g = lambda k: (re.search(k + r"\s*:\s*(.*)", blk) or [None, ""])[1].strip()
            rows.append([g("NUMBER"), g("UID"), g("PASSWORD"), g("STATUS"), g("COOKIE")])
    except Exception as e:
        w(RD + "  %s" % e + R); pause(); return
    with open(EXPORT_FILE, "w", newline="", encoding="utf-8") as f:
        cw = csv.writer(f)
        cw.writerow(["number", "uid", "password", "status", "cookie"])
        cw.writerows(rows)
    w(GR + "  %d rows → %s" % (len(rows), EXPORT_FILE) + R); pause()

def export_login_sheet():
    banner()
    w(B + CY + "  LOGIN SHEET" + R); rule()
    if not os.path.exists(ACCOUNTS_J):
        w(RD + "  no jsonl yet." + R); pause(); return
    out = []
    try:
        with open(ACCOUNTS_J, encoding="utf-8") as f:
            for l in f:
                try:
                    d = json.loads(l)
                except Exception:
                    continue
                if d.get("uid"):
                    out.append([d["number"], d["uid"], d["password"], d.get("name", "")])
    except Exception as e:
        w(RD + "  %s" % e + R); pause(); return
    with open(LOGIN_SHEET, "w", newline="", encoding="utf-8") as f:
        cw = csv.writer(f)
        cw.writerow(["number", "uid", "password", "name"])
        cw.writerows(out)
    w(GR + "  %d rows → %s" % (len(out), LOGIN_SHEET) + R)
    w(GY + "  uid + pass দিয়ে ব্রাউজারে লগইন → IP connect → SMS code" + R)
    pause()

# ─────────────────────────── flow ───────────────────────────
def collect_numbers(cfg, preset=None):
    if preset:
        return preset
    banner()
    w(B + CY + "  NUMBER INPUT" + R); rule()
    w(GY + "  one per line, empty line = start" + R); w()
    nums = []
    while True:
        try:
            raw = input(YL + "  Number #%d : " % (len(nums) + 1) + R).strip()
        except EOFError:
            break
        if not raw:
            if nums:
                break
            w(RD + "  need at least one." + R); continue
        n = norm_number(raw, cfg["cc"])
        if not n or n in nums:
            w(RD + "  bad/dup skipped (+%s)." % cfg["cc"] + R); continue
        nums.append(n)
        w(GR + "  + #%d → +%s" % (len(nums), n) + R)
    return nums

def load_file_numbers(cfg):
    banner()
    w(B + CY + "  LOAD FROM FILE" + R); rule()
    w(GY + "  txt/csv, এক লাইনে এক নাম্বার। /sdcard path ও চলবে।" + R)
    p = input(GY + "  path : " + R).strip().strip("'\"")
    if not p or not os.path.exists(p):
        w(RD + "  not found." + R); pause(); return []
    nums = []
    try:
        with open(p, errors="ignore") as f:
            for l in f:
                n = norm_number(l, cfg["cc"])
                if n and n not in nums:
                    nums.append(n)
    except Exception as e:
        w(RD + "  %s" % e + R); pause(); return []
    w(GR + "  loaded %d." % len(nums) + R); pause()
    return nums

def run(cfg, preset=None, resume=False):
    if not cfg["password"]:
        banner(); w(RD + "  set password first [3]." + R); pause(); return
    nums = collect_numbers(cfg, preset)
    if not nums:
        return
    if resume:
        done = load_done()
        before = len(nums)
        nums = [n for n in nums if n not in done]
        if before != len(nums):
            w(YL + "  resume: %d already done skipped." % (before - len(nums)) + R)

    proxies = load_proxies()
    banner()
    w(B + GR + "  ENGINE STARTED" + R); rule()
    w(GY + "  queue: " + R + CY + str(len(nums)) + R + GY + "  cc: " + R + YL + cfg["cc"] + R)
    w(GY + "  proxies: " + R + YL + str(len(proxies)) + R +
      ("" if proxies else YL + " (direct IP)" + R))
    rule(); w()

    ok = cf = fail = 0
    for i, num in enumerate(nums, 1):
        w(GY + "  ── [%d/%d] +%s" % (i, len(nums), num) + R)
        sp = Spin("creating account"); sp.start()
        try:
            r = create_account(num, cfg["password"], cfg, proxies)
        except KeyboardInterrupt:
            sp.stop(); w(YL + "\n  interrupted." + R); break
        except Exception as e:
            r = {"status": "FAIL", "name": "-", "pass": cfg["password"], "phone": num,
                 "uid": "", "cookies": {}, "err": type(e).__name__}
        sp.stop()
        acc_box(i, r)
        mark_done(num)
        if r["status"] == "OK":
            ok += 1
        elif r["status"] == "CONFIRM":
            cf += 1
            push_pending(r)
        else:
            fail += 1
        w()
        if i < len(nums):
            d = cfg.get("delay", 8)
            w(GY + "  %ds delay..." % d + R)
            time.sleep(d)
            w()

    rule("━", WIDTH + 2, CY)
    w(B + "  DONE  " + R + GR + "%d ready" % ok + R + GY + "  " + R +
      YL + "%d needs code" % cf + R + GY + "  " + R + RD + "%d fail" % fail + R)
    rule("━", WIDTH + 2, CY)
    w(GY + "  uid+pass নিয়ে ব্রাউজারে লগইন → IP connect → SMS code → confirm" + R)
    pause()

def confirm_queue(cfg):
    items = load_pending()
    banner()
    w(B + CY + "  CONFIRM QUEUE" + R); rule()
    if not items:
        w(GY + "  empty." + R); pause(); return
    w(GY + "  %d pending.  0=skip  q=quit" % len(items) + R); w()
    left, done = [], 0
    for idx, it in enumerate(items, 1):
        w(GY + "  ── [%d/%d] +%s  %s" % (idx, len(items), it["phone"], it["name"]) + R)
        while True:
            try:
                code = input(YL + "     code ❯ " + R).strip()
            except EOFError:
                left.extend(items[idx - 1:]); break
            if code.lower() == "q":
                left.extend(items[idx - 1:]); break
            if code == "0":
                left.append(it); break
            if not code.isdigit():
                w(RD + "     digits only." + R); continue
            sp = Spin("confirming"); sp.start()
            res = do_confirm(it, code, cfg)
            sp.stop()
            if res["status"] == "OK":
                it["uid"] = res.get("uid") or resolve_uid(res.get("cookies", {}), cfg)
                it["cookies"] = res.get("cookies", {})
                it["confirmed"] = True
                store(it, printer_id(), "OK",
                      "; ".join("%s=%s" % kv for kv in it["cookies"].items()))
                save_success(it)
                w(GR + "     ✔ VERIFIED  UID: %s" % (it["uid"] or "-") + R)
                done += 1
                break
            if res["status"] == "WRONG":
                w(RD + "     ✘ wrong code" + R); continue
            if res["status"] == "RETRY":
                w(YL + "     ↻ next step" + R); continue
            w(RD + "     ✘ %s" % res.get("err", "-") + R)
            left.append(it)
            break
        w()
    save_pending(left)
    rule("━", WIDTH + 2, CY)
    w(B + "  verified: " + R + GR + str(done) + R + GY + "  left: " + R + YL + str(len(left)) + R)
    rule("━", WIDTH + 2, CY)
    pause()

def main():
    ap = argparse.ArgumentParser(add_help=True)
    ap.add_argument("-n", "--numbers", help="numbers file (skip menu)")
    ap.add_argument("-c", "--cc", help="country code")
    ap.add_argument("-p", "--password", help="account password")
    ap.add_argument("-P", "--proxy", help="default proxy")
    ap.add_argument("-d", "--delay", type=int, help="delay seconds")
    ap.add_argument("-r", "--resume", action="store_true", help="skip already processed")
    ap.add_argument("--diag", action="store_true")
    ap.add_argument("--confirm", action="store_true")
    ap.add_argument("--export", action="store_true")
    a = ap.parse_args()

    cfg = load_cfg()
    base_cookies()
    if a.cc:
        cfg["cc"] = re.sub(r"\D", "", a.cc) or cfg["cc"]
    if a.password:
        cfg["password"] = a.password
    if a.proxy:
        cfg["proxy"] = a.proxy
    if a.delay is not None:
        cfg["delay"] = a.delay
    if a.cc or a.password or a.proxy or a.delay is not None:
        save_cfg(cfg)

    if a.diag:
        diagnose(cfg); return
    if a.confirm:
        confirm_queue(cfg); return
    if a.export:
        export_csv(); return
    if a.numbers:
        nums = []
        with open(a.numbers, errors="ignore") as f:
            for l in f:
                n = norm_number(l, cfg["cc"])
                if n and n not in nums:
                    nums.append(n)
        run(cfg, nums, a.resume); return

    while True:
        ch = menu(cfg)
        if ch == "1":
            run(cfg)
        elif ch == "2":
            confirm_queue(cfg)
        elif ch == "3":
            change_password(cfg)
        elif ch == "4":
            view_password(cfg)
        elif ch == "5":
            settings(cfg)
        elif ch == "6":
            n = load_file_numbers(cfg)
            if n:
                run(cfg, n)
        elif ch == "7":
            diagnose(cfg)
        elif ch == "8":
            export_csv()
        elif ch == "9":
            export_login_sheet()
        elif ch == "d":
            deps_check(cfg)
        elif ch == "0":
            clr(); w(CY + "\n  bye\n" + R); sys.exit(0)

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        w(RD + "\n\n  stopped.\n" + R)
        sys.exit(0)

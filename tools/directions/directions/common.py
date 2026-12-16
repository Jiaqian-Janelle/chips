"""Shared helpers: paths, HTTP with retries, text cleaning, house-style rules.

Standard library only, so it runs on the python3 that ships with macOS (3.9+).
"""
import datetime as dt
import gzip
import hashlib
import html
import json
import os
import re
import ssl
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CONFIG = os.path.join(ROOT, "config")
DATA = os.path.join(ROOT, "data")
PRIVATE = os.path.join(ROOT, "private")
SITE = os.path.join(ROOT, "site", "directions")

UA = "chips-directions/1.0 (research crawler for jiaqian-janelle.github.io/chips; contact via GitHub Jiaqian-Janelle)"


def load_json(name):
    with open(os.path.join(CONFIG, name), encoding="utf-8") as f:
        return json.load(f)


def settings():
    return load_json("settings.json")


def ensure_dirs():
    for d in (DATA, os.path.join(DATA, "raw"), PRIVATE, SITE):
        os.makedirs(d, exist_ok=True)


def log(*a):
    print(*a, flush=True)


def today():
    return dt.date.today()


# ---------------------------------------------------------------- HTTP

def _ssl_context():
    ctx = ssl.create_default_context()
    try:
        import certifi  # optional, fixes python.org builds without system certs
        ctx.load_verify_locations(certifi.where())
    except Exception:
        pass
    return ctx


_CTX = _ssl_context()
_last_call = {}


def http_get(url, headers=None, timeout=30, retries=3, min_interval=0.0, host_key=None, backoff=5):
    """GET a URL and return text. Retries on 429/5xx and network errors.

    min_interval spaces calls to the same host (arXiv asks for 3 s).
    Returns None after the last failure instead of raising, so one bad source never stops a run.
    """
    key = host_key or urllib.parse.urlparse(url).netloc
    for attempt in range(retries):
        wait = min_interval - (time.time() - _last_call.get(key, 0))
        if wait > 0:
            time.sleep(wait)
        _last_call[key] = time.time()
        req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept-Encoding": "gzip", **(headers or {})})
        try:
            with urllib.request.urlopen(req, timeout=timeout, context=_CTX) as r:
                raw = r.read()
                if r.headers.get("Content-Encoding") == "gzip":
                    raw = gzip.decompress(raw)
                charset = r.headers.get_content_charset() or "utf-8"
                return raw.decode(charset, errors="replace")
        except urllib.error.HTTPError as e:
            if e.code in (429, 500, 502, 503, 504) and attempt < retries - 1:
                ra = e.headers.get("Retry-After") if e.headers else None
                wait = backoff * (attempt + 1)
                if ra and ra.isdigit():
                    wait = max(wait, min(int(ra), 300))
                time.sleep(wait)
                continue
            log(f"    http {e.code}: {url[:120]}")
            return None
        except ssl.SSLError as e:
            log(f"    SSL error for {url[:80]}: {e}")
            log("    Fix on macOS: run 'Install Certificates.command' in your Python folder, or: pip3 install certifi")
            return None
        except Exception as e:  # network, timeout
            if attempt < retries - 1:
                time.sleep(3 * (attempt + 1))
                continue
            log(f"    failed: {url[:120]} ({type(e).__name__})")
            return None
    return None


# ---------------------------------------------------------------- text

TAG = re.compile(r"<[^>]+>")
WS = re.compile(r"\s+")


def clean_text(s, limit=None):
    if not s:
        return ""
    s = html.unescape(TAG.sub(" ", s))
    s = WS.sub(" ", s).strip()
    if limit and len(s) > limit:
        s = s[:limit].rsplit(" ", 1)[0] + "…"
    return s


def doc_id(*parts):
    return hashlib.sha1("|".join(p or "" for p in parts).encode("utf-8")).hexdigest()[:16]


def norm_title(t):
    return re.sub(r"[^a-z0-9]+", " ", (t or "").lower()).strip()


def parse_date(s):
    """Parse the date formats found in arXiv, OpenAlex and RSS feeds. Returns YYYY-MM-DD or None."""
    if not s:
        return None
    s = s.strip()
    m = re.match(r"(\d{4})-(\d{2})-(\d{2})", s)
    if m:
        return m.group(0)
    try:
        from email.utils import parsedate_to_datetime
        return parsedate_to_datetime(s).date().isoformat()
    except Exception:
        pass
    for fmt in ("%d %b %Y", "%B %d, %Y", "%b %d, %Y", "%Y/%m/%d"):
        try:
            return dt.datetime.strptime(s[:20], fmt).date().isoformat()
        except Exception:
            pass
    return None


# ---------------------------------------------------------------- house style

def no_semicolons(text):
    """Site rule: no semicolons in visible text.

    Inside brackets a semicolon becomes a comma. Elsewhere it ends the sentence.
    """
    if not text or ";" not in text:
        return text
    out, depth, i = [], 0, 0
    while i < len(text):
        ch = text[i]
        if ch in "([":
            depth += 1
        elif ch in ")]":
            depth = max(0, depth - 1)
        if ch == ";":
            nxt = text[i + 1:i + 2]
            if depth > 0:
                out.append(",")
                i += 1
                continue
            out.append(".")
            i += 1
            while i < len(text) and text[i] == " ":
                out.append(" ")
                i += 1
            if i < len(text) and text[i].islower():
                out.append(text[i].upper())
                i += 1
            continue
        out.append(ch)
        i += 1
    return "".join(out)


def scrub(obj):
    """Apply house style to every string in a JSON-like structure."""
    if isinstance(obj, str):
        return no_semicolons(obj)
    if isinstance(obj, list):
        return [scrub(x) for x in obj]
    if isinstance(obj, dict):
        return {k: (v if k in ("u", "url") else scrub(v)) for k, v in obj.items()}
    return obj


def read_jsonl(path):
    out = []
    if not os.path.exists(path):
        return out
    with open(path, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                try:
                    out.append(json.loads(line))
                except Exception:
                    pass
    return out


def write_jsonl(path, rows):
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    os.replace(tmp, path)


def append_jsonl(path, rows):
    with open(path, "a", encoding="utf-8") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")


def die(msg, code=1):
    log("ERROR: " + msg)
    sys.exit(code)

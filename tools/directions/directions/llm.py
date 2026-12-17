"""Minimal Claude Messages API client on the standard library.

Key lookup order: ANTHROPIC_API_KEY in the environment, then ~/.chips-directions.env, then .env in this folder
(either file holds a line ANTHROPIC_API_KEY=...).
Set DIRECTIONS_FAKE_LLM=1 to run the whole pipeline offline with placeholder answers (for testing only).
"""
import json
import os
import random
import re
import ssl
import threading
import time
import urllib.error
import urllib.request

from . import common as C

API = "https://api.anthropic.com/v1/messages"
FAKE = os.environ.get("DIRECTIONS_FAKE_LLM") == "1"
_fake_handler = None
_lock = threading.Lock()
usage = {}  # model -> {"input": n, "output": n}


def set_fake_handler(fn):
    global _fake_handler
    _fake_handler = fn


def api_key():
    k = os.environ.get("ANTHROPIC_API_KEY", "").strip()
    if k:
        return k
    for p in (os.path.expanduser("~/.chips-directions.env"), os.path.join(C.ROOT, ".env")):
        if os.path.exists(p):
            for line in open(p, encoding="utf-8"):
                m = re.match(r"\s*(?:export\s+)?ANTHROPIC_API_KEY\s*=\s*['\"]?([^'\"\s]+)", line)
                if m:
                    return m.group(1)
    return ""


_tok = {"value": "", "at": 0.0}


def cli_token(force=False):
    """Short-lived token from a Claude Console sign-in (`ant auth login`), refreshed every 5 minutes.
    `ant auth print-credentials` renews the token itself when it is about to expire."""
    import shutil
    import subprocess
    with _lock:
        if not force and _tok["value"] and time.time() - _tok["at"] < 300:
            return _tok["value"]
        if not shutil.which("ant"):
            return ""
        try:
            out = subprocess.run(["ant", "auth", "print-credentials", "--access-token"],
                                 capture_output=True, text=True, timeout=60)
        except Exception:
            return ""
        t = (out.stdout or "").strip().splitlines()
        _tok["value"] = t[-1].strip() if out.returncode == 0 and t else ""
        _tok["at"] = time.time()
        return _tok["value"]


def _auth_headers(force=False):
    key = api_key()
    if key:
        return {"x-api-key": key}
    tok = cli_token(force)
    if tok:
        return {"Authorization": "Bearer " + tok}
    C.die("No Claude credentials. Either sign in with `ant auth login` (no key needed), "
          "or run: export ANTHROPIC_API_KEY=sk-ant-...")


def _record(model, u):
    with _lock:
        d = usage.setdefault(model, {"input": 0, "output": 0})
        d["input"] += u.get("input_tokens", 0) + u.get("cache_read_input_tokens", 0) + u.get("cache_creation_input_tokens", 0)
        d["output"] += u.get("output_tokens", 0)


def call(task, system, user, model, max_tokens=4000, retries=6):
    """Return the text of Claude's reply. Raises RuntimeError after the last retry."""
    if FAKE:
        if not _fake_handler:
            raise RuntimeError("fake mode without handler")
        out = _fake_handler(task, user)
        _record(model, {"input_tokens": len(system + user) // 4, "output_tokens": len(out) // 4})
        return out
    headers = _auth_headers()
    body = json.dumps({
        "model": model, "max_tokens": max_tokens, "system": system,
        "messages": [{"role": "user", "content": user}],
    }).encode("utf-8")
    ctx = ssl.create_default_context()
    try:
        import certifi
        ctx.load_verify_locations(certifi.where())
    except Exception:
        pass
    last = ""
    for attempt in range(retries):
        req = urllib.request.Request(API, data=body, method="POST", headers={
            **headers, "anthropic-version": "2023-06-01", "content-type": "application/json"})
        try:
            with urllib.request.urlopen(req, timeout=300, context=ctx) as r:
                res = json.loads(r.read().decode("utf-8"))
            _record(model, res.get("usage", {}))
            return "".join(b.get("text", "") for b in res.get("content", []) if b.get("type") == "text")
        except urllib.error.HTTPError as e:
            last = e.read().decode("utf-8", "replace")[:300]
            if e.code == 401 and "Authorization" in headers and attempt < retries - 1:
                headers = _auth_headers(force=True)  # sign-in token expired: renew once and retry
                continue
            if e.code in (401, 403):
                C.die("Claude API rejected the credentials (HTTP %d). Check ANTHROPIC_API_KEY, or run `ant auth login` again. %s" % (e.code, last))
            if e.code == 404 or (e.code == 400 and "model" in last):
                C.die("Model '%s' was not found. Change 'models' in config/settings.json. %s" % (model, last))
            if e.code in (429, 500, 502, 503, 529):
                wait = min(60, 4 * 2 ** attempt) + random.random() * 2
                ra = e.headers.get("retry-after")
                if ra and ra.isdigit():
                    wait = max(wait, int(ra))
                time.sleep(wait)
                continue
            raise RuntimeError("Claude API HTTP %d: %s" % (e.code, last))
        except Exception as e:  # network
            last = repr(e)
            time.sleep(min(60, 4 * 2 ** attempt))
    raise RuntimeError("Claude API failed after %d tries: %s" % (retries, last))


def parse_json(text):
    """Pull the first JSON object or array out of a reply, tolerating prose or code fences around it."""
    if text is None:
        raise ValueError("empty reply")
    t = text.strip()
    t = re.sub(r"^```(?:json)?\s*|\s*```$", "", t)
    try:
        return json.loads(t)
    except ValueError:
        pass
    starts = [i for i in (t.find("{"), t.find("[")) if i >= 0]
    if not starts:
        raise ValueError("no JSON in reply")
    s = min(starts)
    close = "}" if t[s] == "{" else "]"
    e = t.rfind(close)
    return json.loads(t[s:e + 1])


def parse_objects(text):
    """Every complete flat JSON object in a reply, for replies cut off before the closing bracket."""
    out = []
    for m in re.finditer(r"\{[^{}]*\}", text or ""):
        try:
            out.append(json.loads(m.group(0)))
        except ValueError:
            pass
    return out


def cost(prices):
    total, lines = 0.0, []
    for m, u in usage.items():
        p = prices.get(m) or {}
        c = u["input"] / 1e6 * p.get("input", 0) + u["output"] / 1e6 * p.get("output", 0)
        total += c
        lines.append(f"{m}: {u['input']:,} in, {u['output']:,} out" + (f", about ${c:.2f}" if p else ""))
    return total, lines

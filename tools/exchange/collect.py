"""Daily price bars for the chips exchange page.

Usage: python3 tools/exchange/collect.py [--out tools/exchange/prices.json]
Reads tools/exchange/tickers.json and writes one year of daily open, high, low, close and volume per symbol.
Source: Yahoo Finance chart API, with Stooq as a fallback for US-listed symbols.
Standard library only. A symbol that fails keeps its previous data, so one bad source never empties the page.
"""
import argparse
import datetime as dt
import json
import os
import time
import urllib.error
import urllib.parse
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
UA = "Mozilla/5.0 (Macintosh; Intel Mac OS X 14_6) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.6 Safari/605.1.15"


DEAD = {}      # source -> consecutive failures. After 6 in a row the source is skipped for the rest of the run.
LAST_ERR = {}


def get(url, tries=2, src="other"):
    if DEAD.get(src, 0) >= 6:
        return None
    for i in range(tries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "application/json,text/csv,*/*"})
            with urllib.request.urlopen(req, timeout=15) as r:
                DEAD[src] = 0
                return r.read().decode("utf-8", "replace")
        except urllib.error.HTTPError as e:
            LAST_ERR[src] = "HTTP %d" % e.code
            if e.code in (429, 500, 502, 503, 504) and i < tries - 1:
                time.sleep(3)
                continue
            break
        except Exception as e:
            LAST_ERR[src] = type(e).__name__ + ": " + str(e)[:80]
            if i < tries - 1:
                time.sleep(2)
                continue
            break
    DEAD[src] = DEAD.get(src, 0) + 1
    return None


def parse_yahoo(text):
    try:
        res = json.loads(text)["chart"]["result"][0]
    except Exception:
        return None
    ts = res.get("timestamp") or []
    q = (res.get("indicators", {}).get("quote") or [{}])[0]
    meta = res.get("meta", {})
    off = meta.get("gmtoffset", 0) or 0
    bars = []
    for i, t in enumerate(ts):
        c = (q.get("close") or [None])[i] if i < len(q.get("close") or []) else None
        if c is None:
            continue
        d = dt.datetime.utcfromtimestamp(t + off).date().isoformat()
        o, h, l, v = (q.get(k)[i] if q.get(k) and i < len(q.get(k)) else None for k in ("open", "high", "low", "volume"))
        bars.append([d, _r(o if o is not None else c), _r(h if h is not None else c), _r(l if l is not None else c), _r(c), int(v or 0)])
    # one bar per day, the last one wins (Yahoo sometimes repeats today's bar)
    by = {}
    for b in bars:
        by[b[0]] = b
    bars = [by[k] for k in sorted(by)]
    if not bars:
        return None
    return {"currency": meta.get("currency", ""), "exchange": meta.get("exchangeName", ""), "bars": bars}


def parse_stooq(text):
    lines = [l for l in (text or "").strip().splitlines() if l]
    if len(lines) < 2 or not lines[0].lower().startswith("date"):
        return None
    bars = []
    for l in lines[1:]:
        p = l.split(",")
        try:
            bars.append([p[0], _r(float(p[1])), _r(float(p[2])), _r(float(p[3])), _r(float(p[4])), int(float(p[5])) if len(p) > 5 and p[5] else 0])
        except Exception:
            pass
    return {"currency": "USD", "exchange": "", "bars": bars} if bars else None


def _r(x):
    return None if x is None else round(float(x), 4)


def fetch(sym):
    url = "https://query1.finance.yahoo.com/v8/finance/chart/%s?%s" % (urllib.parse.quote(sym), urllib.parse.urlencode({"range": "1y", "interval": "1d", "includePrePost": "false"}))
    d = parse_yahoo(get(url, src="yahoo") or "")
    if d:
        return d, "yahoo"
    url2 = url.replace("query1.", "query2.")
    d = parse_yahoo(get(url2, src="yahoo2") or "")
    if d:
        return d, "yahoo"
    if "." not in sym and not sym.startswith("^"):
        d = parse_stooq(get("https://stooq.com/q/d/l/?s=%s.us&i=d" % sym.lower(), src="stooq") or "")
        if d:
            cut = (dt.date.today() - dt.timedelta(days=372)).isoformat()
            d["bars"] = [b for b in d["bars"] if b[0] >= cut]
            return d, "stooq"
    return None, None


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=os.path.join(HERE, "prices.json"))
    a = ap.parse_args(argv)
    cfg = json.load(open(os.path.join(HERE, "tickers.json"), encoding="utf-8"))
    old = json.load(open(a.out, encoding="utf-8")) if os.path.exists(a.out) else {"series": {}}
    series = dict(old.get("series", {}))
    failed = []
    syms = [(i["sym"], i.get("fallback")) for i in cfg["indices"]] + [(c["sym"], None) for c in cfg["companies"]]
    for sym, fb in syms:
        d, src = fetch(sym)
        if not d and fb:
            d, src = fetch(fb)
            if d:
                d["proxy"] = fb
        if d:
            d["source"] = src
            series[sym] = d
            print(f"  {sym:12} {src:6} {len(d['bars'])} bars, last {d['bars'][-1][0]} close {d['bars'][-1][4]}", flush=True)
        else:
            failed.append(sym)
            print(f"  {sym:12} FAILED " + json.dumps(LAST_ERR) + ("  (keeping previous data)" if sym in series else ""), flush=True)
        time.sleep(0.6)
    out = {"collected": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"), "failed": failed, "series": series}
    with open(a.out, "w", encoding="utf-8") as f:
        json.dump(out, f, separators=(",", ":"))
    ok = len(syms) - len(failed)
    print(f"Prices: {ok} of {len(syms)} symbols. Failed: {', '.join(failed) or 'none'}")
    if ok < len(syms) * 0.6:
        raise SystemExit("Too many symbols failed. Not updating the page.")


if __name__ == "__main__":
    main()

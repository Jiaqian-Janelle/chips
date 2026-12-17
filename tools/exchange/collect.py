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


# ---------------------------------------------------------------- Marketstack (licensed source, needs MARKETSTACK_KEY)

MS = {"base": None, "requests": 0, "last_error": ""}
MS_BASES = ["https://api.marketstack.com/v2", "http://api.marketstack.com/v2", "https://api.marketstack.com/v1", "http://api.marketstack.com/v1"]


def ms_call(path, params, key):
    """GET a Marketstack endpoint. Finds a working base URL on the first call (plan, version, https) and reuses it."""
    bases = [MS["base"]] if MS["base"] else MS_BASES
    for base in bases:
        url = base + path + "?" + urllib.parse.urlencode({**params, "access_key": key})
        MS["requests"] += 1
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "chips-exchange/1.0", "Accept": "application/json"})
            with urllib.request.urlopen(req, timeout=40) as r:
                res = json.loads(r.read().decode("utf-8", "replace"))
        except urllib.error.HTTPError as e:
            body = e.read().decode("utf-8", "replace")[:300]
            MS["last_error"] = f"{base}{path}: HTTP {e.code} {body}"
            print("    marketstack:", MS["last_error"], flush=True)
            if e.code in (401,):
                return None
            continue
        except Exception as e:
            MS["last_error"] = f"{base}{path}: {type(e).__name__} {str(e)[:120]}"
            print("    marketstack:", MS["last_error"], flush=True)
            continue
        if isinstance(res, dict) and res.get("error"):
            MS["last_error"] = f"{base}{path}: {json.dumps(res['error'])[:300]}"
            print("    marketstack:", MS["last_error"], flush=True)
            continue
        MS["base"] = base
        return res
    return None


def ms_discover(cfg, key, path):
    """Work out the Marketstack spelling of every symbol. Sends all candidate spellings in one or two requests."""
    mapping = json.load(open(path, encoding="utf-8")) if os.path.exists(path) else {}
    items = cfg["indices"] + cfg["companies"]
    need = [i for i in items if i["sym"] not in mapping]
    if not need:
        return mapping
    cands = []
    for i in need:
        cands += i.get("ms_candidates") or [i["sym"]]
    found, answered = {}, False
    since = (dt.date.today() - dt.timedelta(days=7)).isoformat()
    for k in range(0, len(cands), 100):
        res = ms_call("/eod", {"symbols": ",".join(cands[k:k + 100]), "date_from": since, "limit": 1000}, key)
        answered = answered or res is not None
        for row in (res or {}).get("data", []) or []:
            sym = (row.get("symbol") or "").upper()
            if sym:
                found[sym] = row
    if not answered:
        return mapping  # the API did not answer, so nothing is learned and nothing is saved
    for i in need:
        mapping[i["sym"]] = None  # remembered as not available, so later runs do not spend requests on it
        for c in i.get("ms_candidates") or [i["sym"]]:
            if c.upper() in found:
                mapping[i["sym"]] = c
                break
    with open(path, "w", encoding="utf-8") as f:
        json.dump(mapping, f, indent=1)
    missing = [i["sym"] for i in items if not mapping.get(i["sym"])]
    print(f"  marketstack symbols: {len(items) - len(missing)} of {len(items)} found. Missing: {', '.join(missing) or 'none'}", flush=True)
    return mapping


def ms_history(ms_syms, date_from, key):
    """Daily bars for many symbols, paging through results. Returns {ms_symbol: {currency, exchange, bars}}."""
    out = {}
    for k in range(0, len(ms_syms), 100):
        chunk = ms_syms[k:k + 100]
        offset, total = 0, None
        while total is None or offset < total:
            res = ms_call("/eod", {"symbols": ",".join(chunk), "date_from": date_from, "limit": 1000, "offset": offset, "sort": "ASC"}, key)
            if not res:
                break
            rows = res.get("data") or []
            pg = res.get("pagination") or {}
            total = pg.get("total", len(rows))
            for r in rows:
                sym = (r.get("symbol") or "").upper()
                c = r.get("close")
                if not sym or c is None:
                    continue
                o = out.setdefault(sym, {"currency": r.get("price_currency") or "", "exchange": r.get("exchange") or "", "bars": []})
                o["bars"].append([(r.get("date") or "")[:10], _r(r.get("open") if r.get("open") is not None else c), _r(r.get("high") if r.get("high") is not None else c),
                                  _r(r.get("low") if r.get("low") is not None else c), _r(c), int(r.get("volume") or 0)])
            if not rows:
                break
            offset += len(rows)
            if MS["requests"] > 80:
                print("  marketstack: stopping at 80 requests in one run to protect the monthly quota", flush=True)
                return out
    return out


def merge_bars(old, new):
    by = {b[0]: b for b in (old or [])}
    for b in new:
        by[b[0]] = b
    cut = (dt.date.today() - dt.timedelta(days=380)).isoformat()
    return [by[d] for d in sorted(by) if d >= cut]


def collect_marketstack(cfg, key, series):
    mapping = {k: v for k, v in ms_discover(cfg, key, os.path.join(HERE, "ms_symbols.json")).items() if v}
    if not mapping:
        print("  marketstack: no symbols resolved. Last error:", MS["last_error"], flush=True)
        return series, [i["sym"] for i in cfg["indices"] + cfg["companies"]]
    have_hist = all(len((series.get(s) or {}).get("bars") or []) > 200 for s in mapping)
    if have_hist:
        last = min(series[s]["bars"][-1][0] for s in mapping)
        date_from = (dt.date.fromisoformat(last) - dt.timedelta(days=5)).isoformat()
    else:
        date_from = (dt.date.today() - dt.timedelta(days=372)).isoformat()
    got = ms_history(list(dict.fromkeys(mapping.values())), date_from, key)
    failed = []
    for i in cfg["indices"] + cfg["companies"]:
        ms = mapping.get(i["sym"])
        d = got.get((ms or "").upper())
        if d and d["bars"]:
            prev = series.get(i["sym"], {})
            proxy = ms if ms and "." not in ms and "-" not in ms and i["sym"].startswith("^") else None
            series[i["sym"]] = {"currency": d["currency"] or prev.get("currency", ""), "exchange": d["exchange"] or prev.get("exchange", ""),
                                "bars": merge_bars(prev.get("bars"), d["bars"]), "source": "marketstack", **({"proxy": proxy} if proxy else {})}
            b = series[i["sym"]]["bars"]
            print(f"  {i['sym']:12} marketstack {ms:14} {len(b)} bars, last {b[-1][0]} close {b[-1][4]}", flush=True)
        else:
            failed.append(i["sym"])
            print(f"  {i['sym']:12} FAILED marketstack ({ms or 'no symbol'})", flush=True)
    print(f"  marketstack requests this run: {MS['requests']}", flush=True)
    return series, failed


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=os.path.join(HERE, "prices.json"))
    a = ap.parse_args(argv)
    cfg = json.load(open(os.path.join(HERE, "tickers.json"), encoding="utf-8"))
    old = json.load(open(a.out, encoding="utf-8")) if os.path.exists(a.out) else {"series": {}}
    series = dict(old.get("series", {}))
    failed = []
    syms = [(i["sym"], i.get("fallback")) for i in cfg["indices"]] + [(c["sym"], None) for c in cfg["companies"]]
    key = os.environ.get("MARKETSTACK_KEY", "").strip()
    if key:
        series, failed = collect_marketstack(cfg, key, series)
        syms = []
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
    total = len(cfg["indices"]) + len(cfg["companies"])
    ok = total - len(failed)
    print(f"Prices: {ok} of {total} symbols. Failed: {', '.join(failed) or 'none'}")
    if ok < total * 0.6:
        raise SystemExit("Too many symbols failed. Not updating the page.")


if __name__ == "__main__":
    main()

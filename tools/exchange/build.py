"""Build exchange/data.json for the chips exchange page.

Usage: python3 tools/exchange/build.py [--prices tools/exchange/prices.json] [--corpus path/to/directions/corpus.jsonl]
Every number on the page is computed here from the price bars. The daily note is written by Claude from those
numbers when ANTHROPIC_API_KEY is set, otherwise a plain numbers-only note is used.
"""
import argparse
import datetime as dt
import json
import math
import os
import re
import statistics as stats
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
OUT = os.path.join(REPO, "exchange", "data.json")


def pct(a, b):
    return None if a is None or b in (None, 0) else round((a / b - 1) * 100, 2)


def no_semis(s):
    if not isinstance(s, str):
        return s
    s = re.sub(r"\(([^()]*)\)", lambda m: "(" + m.group(1).replace(";", ",") + ")", s)
    return re.sub(r";\s*([a-z])", lambda m: ". " + m.group(1).upper(), s).replace(";", ".")


def scrub(o):
    if isinstance(o, str):
        return no_semis(o)
    if isinstance(o, list):
        return [scrub(x) for x in o]
    if isinstance(o, dict):
        return {k: (v if k in ("u", "url") else scrub(v)) for k, v in o.items()}
    return o


def metrics(bars):
    closes = [b[4] for b in bars]
    vols = [b[5] for b in bars]
    dates = [b[0] for b in bars]
    n = len(closes)
    last = closes[-1]

    def back(k):
        return closes[-1 - k] if n > k else None

    year = dates[-1][:4]
    prior = [c for d, c in zip(dates, closes) if d < year + "-01-01"]
    rets = [math.log(closes[i] / closes[i - 1]) for i in range(max(1, n - 20), n) if closes[i - 1]]
    gains = [max(0, closes[i] - closes[i - 1]) for i in range(max(1, n - 14), n)]
    losses = [max(0, closes[i - 1] - closes[i]) for i in range(max(1, n - 14), n)]
    rsi = None
    if gains and (sum(gains) + sum(losses)) > 0:
        rsi = round(100 * sum(gains) / (sum(gains) + sum(losses)), 1)
    hi, lo = max(b[2] for b in bars), min(b[3] for b in bars)
    ma50 = stats.mean(closes[-50:]) if n >= 50 else None
    ma200 = stats.mean(closes[-200:]) if n >= 200 else None
    v20 = stats.mean(vols[-21:-1]) if n > 21 and any(vols[-21:-1]) else None
    return {
        "last": last, "date": dates[-1], "d1": pct(last, back(1)), "w1": pct(last, back(5)), "m1": pct(last, back(21)),
        "m3": pct(last, back(63)), "m6": pct(last, back(126)), "ytd": pct(last, prior[-1] if prior else None), "y1": pct(last, closes[0]),
        "hi52": hi, "lo52": lo, "off_hi": pct(last, hi), "vol20": round(stats.pstdev(rets) * math.sqrt(252) * 100, 1) if len(rets) > 5 else None,
        "ma50": round(ma50, 4) if ma50 else None, "ma200": round(ma200, 4) if ma200 else None,
        "above50": (last > ma50) if ma50 else None, "above200": (last > ma200) if ma200 else None,
        "rsi14": rsi, "vol_ratio": round(vols[-1] / v20, 2) if v20 else None,
    }


def heatmap_revenue(index_html):
    """Latest-quarter revenue ($B) and growth (%) from the Silicon Atlas market map."""
    out = {}
    try:
        s = open(index_html, encoding="utf-8").read()
    except OSError:
        return out
    for m in re.finditer(r'\{k:"([^"]+)",items:(\[\[.*?\]\])\}', s):
        try:
            for name, rev, g in json.loads(m.group(2)):
                out[name] = {"rev_q": rev, "rev_growth": g, "segment_map": m.group(1)}
        except ValueError:
            pass
    return out


def news_for(companies, corpus, days=30):
    if not corpus or not os.path.exists(corpus):
        return {}, []
    cut = (dt.date.today() - dt.timedelta(days=days)).isoformat()
    rows = []
    with open(corpus, encoding="utf-8") as f:
        for line in f:
            try:
                d = json.loads(line)
            except ValueError:
                continue
            if d.get("side") == "industry" and d.get("date", "") >= cut:
                rows.append(d)
    rows.sort(key=lambda d: d["date"], reverse=True)
    per, tape, seen = {}, [], set()
    pats = {c["sym"]: re.compile(r"\b" + re.escape(c["name"].split(" (")[0]) + r"\b") for c in companies}
    for d in rows:
        key = re.sub(r"[^a-z0-9]+", " ", d["title"].lower())[:90]
        if key in seen:
            continue
        seen.add(key)
        item = {"t": d["title"][:160], "u": d["url"], "d": d["date"], "src": d.get("venue") or d.get("source", "")}
        hit = False
        for c in companies:
            if d.get("source") == c["news"] or pats[c["sym"]].search(d["title"]):
                lst = per.setdefault(c["sym"], [])
                if len(lst) < 6:
                    lst.append(item)
                hit = True
        if hit and len(tape) < 40:
            tape.append({**item, "co": d.get("source", "")})
    return per, tape


NOTE_SYS = """You write the daily market note for a public page that tracks listed chip companies, like an exchange screen.
You get computed figures: index moves, segment returns, breadth, the largest movers, volume spikes, physical price signals and recent headlines.
Reply with JSON only:
{"headline": "<one sentence, max 16 words>",
 "note": "<4-6 short sentences on what moved and why it may matter. Link moves to headlines only when the headline clearly concerns that company>",
 "segments": {"<segment name>": "<one sentence>"},
 "watch": ["<3 short items to watch, each under 14 words>"]}
Write in English. Professional, plain, short sentences. Never use semicolons. Use only the numbers given. Do not predict prices or give investment advice."""


def claude_note(payload):
    key = os.environ.get("ANTHROPIC_API_KEY", "").strip()
    if not key:
        return None
    body = json.dumps({"model": os.environ.get("EXCHANGE_MODEL", "claude-sonnet-5-5"), "max_tokens": 3000, "system": NOTE_SYS,
                       "messages": [{"role": "user", "content": json.dumps(payload, ensure_ascii=False)}]}).encode()
    req = urllib.request.Request("https://api.anthropic.com/v1/messages", data=body, method="POST", headers={
        "x-api-key": key, "anthropic-version": "2023-06-01", "content-type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=180) as r:
            res = json.loads(r.read().decode())
        text = "".join(b.get("text", "") for b in res.get("content", []))
        text = re.sub(r"^```(?:json)?\s*|\s*```$", "", text.strip())
        s, e = text.find("{"), text.rfind("}")
        return json.loads(text[s:e + 1])
    except Exception as ex:
        print("  note: Claude call failed, using the plain note:", str(ex)[:200])
        return None


def plain_note(m):
    sox = m["indices"].get("^SOX", {})
    segs = sorted(m["segments"], key=lambda s: (s["d1"] if s["d1"] is not None else -999), reverse=True)
    up, dn = m["breadth"]["advancers"], m["breadth"]["decliners"]
    lead = segs[0] if segs else None
    head = "Chip shares " + ("rose" if (sox.get("d1") or 0) >= 0 else "fell") + f" {abs(sox.get('d1') or 0):.1f}% on the day"
    note = (f"The PHLX Semiconductor index moved {sox.get('d1', 0):+.1f}% and is {sox.get('ytd', 0):+.1f}% this year. "
            f"{up} of the tracked companies rose and {dn} fell. "
            + (f"{lead['name']} led the segments at {lead['d1']:+.1f}%." if lead and lead["d1"] is not None else ""))
    return {"headline": head, "note": note, "segments": {}, "watch": [], "plain": True}


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--prices", default=os.path.join(HERE, "prices.json"))
    ap.add_argument("--corpus", default="")
    ap.add_argument("--out", default=OUT)
    a = ap.parse_args(argv)
    cfg = json.load(open(os.path.join(HERE, "tickers.json"), encoding="utf-8"))
    sig = json.load(open(os.path.join(HERE, "signals.json"), encoding="utf-8"))
    P = json.load(open(a.prices, encoding="utf-8"))
    series = P["series"]
    rev = heatmap_revenue(os.path.join(REPO, "index.html"))

    indices = {}
    for i in cfg["indices"]:
        s = series.get(i["sym"])
        if s and s.get("bars"):
            indices[i["sym"]] = {"name": i["name"], "proxy": s.get("proxy"), **metrics(s["bars"]),
                                 "spark": [b[4] for b in s["bars"][-126:]], "bars": s["bars"]}

    cos = []
    for c in cfg["companies"]:
        s = series.get(c["sym"])
        if not s or len(s.get("bars") or []) < 5:
            continue
        r = rev.get(c["name"], {})
        cos.append({"sym": c["sym"], "name": c["name"], "segment": c["segment"], "ccy": s.get("currency", ""), "exch": s.get("exchange", ""),
                    **metrics(s["bars"]), "rev_q": r.get("rev_q"), "rev_growth": r.get("rev_growth"), "bars": s["bars"]})

    # master calendar: the US index dates, else the union of dates
    base = (series.get("^SOX") or series.get("SOXX") or {}).get("bars") or []
    cal = [b[0] for b in base][-252:] or sorted({b[0] for c in cos for b in c["bars"]})[-252:]

    def ffill(bars):
        by = {b[0]: b[4] for b in bars}
        out, lastv = [], None
        ds = sorted(by)
        j = 0
        for d in cal:
            while j < len(ds) and ds[j] <= d:
                lastv = by[ds[j]]
                j += 1
            out.append(lastv)
        return out

    segs = []
    for name in dict.fromkeys(c["segment"] for c in cfg["companies"]):
        members = [c for c in cos if c["segment"] == name]
        lines = []
        for c in members:
            f = ffill(c["bars"])
            first = next((v for v in f if v), None)
            if first:
                lines.append([(v / first * 100) if v else None for v in f])
        idx = []
        for k in range(len(cal)):
            vals = [l[k] for l in lines if l[k] is not None]
            idx.append(round(stats.mean(vals), 2) if vals else None)

        def r(key):
            v = [c[key] for c in members if c.get(key) is not None]
            return round(stats.mean(v), 2) if v else None

        segs.append({"name": name, "n": len(members), "d1": r("d1"), "w1": r("w1"), "m1": r("m1"), "m3": r("m3"), "ytd": r("ytd"), "y1": r("y1"),
                     "rev_q": round(sum(c["rev_q"] or 0 for c in members), 2), "index": idx,
                     "best": max(members, key=lambda c: c["d1"] if c["d1"] is not None else -999)["sym"] if members else None,
                     "worst": min(members, key=lambda c: c["d1"] if c["d1"] is not None else 999)["sym"] if members else None})

    d1s = [c["d1"] for c in cos if c["d1"] is not None]
    breadth = {"advancers": sum(1 for x in d1s if x > 0), "decliners": sum(1 for x in d1s if x < 0), "unchanged": sum(1 for x in d1s if x == 0),
               "above50_pct": round(100 * sum(1 for c in cos if c["above50"]) / max(1, sum(1 for c in cos if c["above50"] is not None))),
               "above200_pct": round(100 * sum(1 for c in cos if c["above200"]) / max(1, sum(1 for c in cos if c["above200"] is not None))),
               "near_high": sum(1 for c in cos if c["off_hi"] is not None and c["off_hi"] >= -2),
               "median_vol20": round(stats.median([c["vol20"] for c in cos if c["vol20"]]), 1) if cos else None}
    sox = indices.get("^SOX", {})
    for c in cos:
        c["rs_m3"] = round(c["m3"] - sox["m3"], 2) if c.get("m3") is not None and sox.get("m3") is not None else None

    per_news, tape = news_for(cfg["companies"], a.corpus)
    for c in cos:
        c["news"] = per_news.get(c["sym"], [])

    def top(key, k=5, rev_=True):
        v = [c for c in cos if c.get(key) is not None]
        v.sort(key=lambda c: c[key], reverse=rev_)
        return [{"sym": c["sym"], "name": c["name"], key: c[key]} for c in v[:k]]

    movers = {"d1_up": top("d1"), "d1_dn": top("d1", rev_=False), "m1_up": top("m1"), "m1_dn": top("m1", rev_=False),
              "vol_spikes": [{"sym": c["sym"], "name": c["name"], "vol_ratio": c["vol_ratio"], "d1": c["d1"]}
                             for c in sorted([c for c in cos if (c["vol_ratio"] or 0) >= 1.8], key=lambda c: -c["vol_ratio"])[:6]]}

    as_of = sox.get("date") or max((c["date"] for c in cos), default=dt.date.today().isoformat())
    m = {"as_of": as_of, "built": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"), "collected": P.get("collected"),
         "failed": P.get("failed", []), "calendar": cal, "indices": indices, "segments": segs, "breadth": breadth, "movers": movers,
         "companies": cos, "tape": tape, "signals": sig["groups"]}

    payload = {"as_of": as_of,
               "indices": {v["name"]: {k: v.get(k) for k in ("last", "d1", "m1", "ytd", "y1")} for v in indices.values()},
               "segments": [{k: s[k] for k in ("name", "d1", "w1", "m1", "ytd")} for s in segs], "breadth": breadth,
               "movers": movers, "headlines": [{"title": t["t"], "date": t["d"], "company": t["co"]} for t in tape[:25]],
               "signals": [{"item": i["item"], "value": i["value"], "unit": i["unit"], "dir": i["dir"]} for g in sig["groups"] for i in g["items"]]}
    if P.get("simulated"):
        m["simulated"] = True
        m["note"] = {"headline": "Simulated prices while the live data feed is set up",
                     "note": "Prices, returns, indices and movers on this screen are simulated. Each company is shown as an index that starts at 100 one year ago, not as a share price. Company names, revenue, growth, physical signals and headlines are real. Live end-of-day prices will replace the simulation once a licensed data source is connected.",
                     "watch": ["Price figures are simulated, not market data", "Revenue and growth come from the Silicon Atlas market map", "Headlines come from Directions"],
                     "segments": {}, "plain": False}
    else:
        m["note"] = claude_note(payload) or plain_note(m)
    m = scrub(m)
    os.makedirs(os.path.dirname(a.out), exist_ok=True)
    with open(a.out, "w", encoding="utf-8") as f:
        json.dump(m, f, separators=(",", ":"), ensure_ascii=False)
    print(f"exchange/data.json: {len(cos)} companies, {len(indices)} indices, as of {as_of}, {os.path.getsize(a.out)//1024} KB, "
          f"note: {'simulated' if m.get('simulated') else 'plain' if m['note'].get('plain') else 'Claude'}")


if __name__ == "__main__":
    main()

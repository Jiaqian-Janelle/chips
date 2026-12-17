"""Simulated price bars for Silicon Exchange, used until a licensed price source is connected.

Usage: python3 tools/exchange/simulate.py [--out tools/exchange/prices.json]
Every symbol gets a random walk that starts at 100 on a fixed date, seeded by the symbol, so past bars never change
and each weekday adds one new bar. Values are an index, not a share price. The page labels them as simulated.
"""
import argparse
import datetime as dt
import hashlib
import json
import math
import os
import random

HERE = os.path.dirname(os.path.abspath(__file__))
EPOCH = dt.date(2025, 1, 2)


def walk(sym, end):
    seed = int(hashlib.sha1(sym.encode()).hexdigest()[:8], 16)
    rnd = random.Random(seed)
    vol = 0.012 + (seed % 1000) / 1000 * 0.022          # 1.2% to 3.4% daily
    drift = -0.0004 + (seed % 997) / 997 * 0.0016       # mild trend, different per symbol
    p, d, bars = 100.0, EPOCH, []
    while d <= end:
        if d.weekday() < 5:
            o = p
            p = max(5.0, p * math.exp(rnd.gauss(drift, vol)))
            h = max(o, p) * (1 + abs(rnd.gauss(0, vol / 2)))
            l = min(o, p) * (1 - abs(rnd.gauss(0, vol / 2)))
            v = int(rnd.uniform(2e6, 4e7))
            bars.append([d.isoformat(), round(o, 2), round(h, 2), round(l, 2), round(p, 2), v])
        d += dt.timedelta(days=1)
    return bars


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=os.path.join(HERE, "prices.json"))
    a = ap.parse_args(argv)
    cfg = json.load(open(os.path.join(HERE, "tickers.json"), encoding="utf-8"))
    # the last completed weekday
    end = dt.date.today()
    while end.weekday() >= 5:
        end -= dt.timedelta(days=1)
    cut = (end - dt.timedelta(days=372)).isoformat()
    series = {}
    for i in cfg["indices"] + cfg["companies"]:
        if i["sym"] in ("^TNX", "^VIX"):
            continue  # a simulated yield or volatility index would be meaningless
        bars = [b for b in walk(i["sym"], end) if b[0] >= cut]
        # rebase so the first visible bar is 100
        k = 100 / bars[0][4]
        bars = [[b[0], round(b[1] * k, 2), round(b[2] * k, 2), round(b[3] * k, 2), round(b[4] * k, 2), b[5]] for b in bars]
        series[i["sym"]] = {"currency": "", "exchange": "Simulated", "bars": bars, "source": "simulated"}
    out = {"collected": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"), "failed": [], "simulated": True, "series": series}
    with open(a.out, "w", encoding="utf-8") as f:
        json.dump(out, f, separators=(",", ":"))
    print(f"Simulated {len(series)} symbols to {end}")


if __name__ == "__main__":
    main()

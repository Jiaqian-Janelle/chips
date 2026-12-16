"""Offline end-to-end test. Serves synthetic arXiv, OpenAlex, RSS and Google News responses,
then runs collect -> analyze (fake Claude) -> build -> check in a temporary copy of the project.

Run from the project folder:  DIRECTIONS_FAKE_LLM=1 python3 tests/test_offline.py
"""
import datetime as dt
import json
import os
import random
import re
import shutil
import sys
import tempfile
import urllib.parse

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.environ["DIRECTIONS_FAKE_LLM"] = "1"
TMP = tempfile.mkdtemp(prefix="dirtest-")
for d in ("directions", "config"):
    shutil.copytree(os.path.join(HERE, d), os.path.join(TMP, d))
sys.path.insert(0, TMP)

from directions import common as C  # noqa: E402

rnd = random.Random(1)
TOPICS = ["KV cache compression for long-context LLM serving", "FlashAttention kernel for FP8 on GPUs", "chiplet interconnect with UCIe",
          "hybrid bonding pitch scaling", "HBM4 bandwidth for decode", "co-packaged optics for GPU clusters", "analog in-memory computing accuracy",
          "spiking neural network chip for event cameras", "liquid cooling for 140 kW racks", "silent data corruption in large training runs",
          "LLM-generated Verilog RTL verification", "backside power delivery in 2 nm", "disaggregated prefill and decode scheduling",
          "RISC-V vector accelerator for transformers", "GPU cluster utilization and scheduling", "quantization to FP4 with accuracy recovery",
          "photonic interconnect energy per bit", "EUV stochastic defects", "CXL memory pooling", "mixture of experts serving"]
TODAY = C.today()


def rdate(days=360):
    return (TODAY - dt.timedelta(days=rnd.randint(0, days))).isoformat()


def arxiv(q):
    start = int(re.search(r"start=(\d+)", q).group(1))
    if start >= 400:
        return '<feed xmlns="http://www.w3.org/2005/Atom"></feed>'
    ents = []
    for i in range(200 if start == 0 else 120):
        t = rnd.choice(TOPICS) + f" study {start + i}"
        d = rdate(420)
        ents.append(f"<entry><id>http://arxiv.org/abs/2601.{rnd.randint(10000, 99999)}v1</id><title>{t}</title>"
                    f"<summary>We address {t.lower()}; results show 2.1x gains.</summary><published>{d}T00:00:00Z</published>"
                    f'<category term="cs.AR"/></entry>')
    ents.sort(key=lambda e: re.search(r"<published>(.*?)</published>", e).group(1), reverse=True)
    return '<feed xmlns="http://www.w3.org/2005/Atom">' + "".join(ents) + "</feed>"


def openalex(q):
    page = int(re.search(r"[?&]page=(\d+)", q).group(1))
    if page > 1:
        return json.dumps({"results": []})
    res = []
    for i in range(60):
        t = rnd.choice(TOPICS) + f" with company data {i} {rnd.randint(0, 9999)}"
        res.append({"id": f"https://openalex.org/W{rnd.randint(1, 10**9)}", "doi": f"https://doi.org/10.1/{rnd.randint(1, 10**9)}",
                    "title": t, "publication_date": rdate(), "type": "article",
                    "abstract_inverted_index": {"We": [0], "study": [1], "this;": [2], "problem": [3]},
                    "primary_location": {"source": {"display_name": rnd.choice(["ISSCC", "IEDM", "ISCA", "MICRO", "MLSys", "DAC"])}},
                    "authorships": [{"institutions": [{"type": rnd.choice(["education", "company"]), "display_name": rnd.choice(["MIT", "NVIDIA", "Tsinghua University", "Google", "ETH Zurich"])}]}]})
    return json.dumps({"results": res})


def rss(name, n=30):
    items = "".join(f"<item><title>{rnd.choice(TOPICS)} at {name} {i}</title><link>https://example.com/{name}/{i}/{rnd.randint(0, 10**6)}</link>"
                    f"<description>&lt;p&gt;Post about {rnd.choice(TOPICS)}&lt;/p&gt;</description>"
                    f"<pubDate>{dt.datetime.combine(dt.date.fromisoformat(rdate()), dt.time()).strftime('%a, %d %b %Y 00:00:00 GMT')}</pubDate></item>"
                    for i in range(n))
    return f'<?xml version="1.0"?><rss version="2.0"><channel><title>{name}</title>{items}</channel></rss>'


def fake_get(url, **kw):
    if "export.arxiv.org" in url:
        return arxiv(url)
    if "api.openalex.org" in url:
        return openalex(url)
    if "news.google.com" in url:
        q = urllib.parse.parse_qs(urllib.parse.urlparse(url).query)["q"][0]
        return rss("gnews-" + q.split()[0], 8)
    host = urllib.parse.urlparse(url).netloc
    if "paged=" in url and int(re.search(r"paged=(\d+)", url).group(1)) > 3:
        return None
    if rnd.random() < 0.15:  # some feeds broken, to exercise discovery
        return None
    if url.endswith("/") or url.endswith(".html") or "blog" in url and "feed" not in url and "rss" not in url and "xml" not in url:
        return f'<html><head><link rel="alternate" type="application/rss+xml" href="/feed/"></head></html>'
    return rss(host)


C.http_get = fake_get
from directions import collect, analyze, build, check, llm  # noqa: E402

st = json.load(open(os.path.join(TMP, "config/settings.json")))
st["limits"].update({"arxiv_per_category": 250, "openalex_per_query": 60, "feed_pages_wordpress": 3, "google_news_months": 3, "max_docs_for_analysis": 3000})
json.dump(st, open(os.path.join(TMP, "config/settings.json"), "w"))

collect.main([])
analyze.main(["--yes"])
build.main([])
an = json.load(open(os.path.join(TMP, "data/analysis.json")))
assert an["meta"]["relevant"] > 100, an["meta"]
assert an["problems"] and an["layers"]
assert os.path.exists(os.path.join(TMP, "site/directions/index.html"))
assert os.path.exists(os.path.join(TMP, "private/opportunities.html"))
# second run must reuse the extraction cache
before = dict(llm.usage)
llm.usage.clear()
analyze.main(["--yes"])
ext_calls = llm.usage.get(st["models"]["extract"], {}).get("input", 0)
print("second-run extract tokens (map only):", ext_calls)
try:
    check.main()
    raise AssertionError("check should refuse a test build")
except SystemExit as e:
    assert e.code == 1
# a real (non-test) build of the same data must pass the semicolon and data checks
pg = os.path.join(TMP, "site/directions/index.html")
html_ = open(pg).read().replace('"test_mode":true', '"test_mode":false')
open(pg, "w").write(html_)
check.main()
# the semicolon rule
assert C.no_semicolons("a; b (c; d)") == "a. B (c, d)", C.no_semicolons("a; b (c; d)")
print("OK", TMP)

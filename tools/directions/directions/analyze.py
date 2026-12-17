"""Turn the corpus into directions: what problems academia and industry are working on.

Usage: python3 -m directions.analyze [--yes] [--recanon] [--days N]

1. extract    Claude reads every document (batches of 25) and returns the layer, the problem it addresses,
              the approach, any quantified claim and the maturity. Cached in data/extract_cache.jsonl.
2. canon      Per layer, Claude merges the free-text problems into 6-14 named problems. Kept stable across
              runs in data/canon.json (rebuild with --recanon) so weekly momentum compares like with like.
3. stats      Counts, monthly series, momentum and gaps are computed in code, never by the model.
4. write      Claude writes the public commentary from those numbers, and a private opportunities report
              from config/context.md.
Outputs: data/analysis.json (public) and private/opportunities.json (never published).
"""
import argparse
import datetime as dt
import json
import os
import re
import sys
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor, as_completed

from . import common as C
from . import llm

EXTRACT_VERSION = "v2"
STYLE = ("Write in English. Professional, plain, short sentences. Never use semicolons. "
         "Use only the numbers given to you. Do not invent figures, companies or results.")


# ---------------------------------------------------------------- 0. corpus

def load_corpus(days, cap, cached=()):
    """Documents in the window, capped for cost.

    Sampling is stable from run to run: company posts and press are always kept, documents already
    analysed are always kept (they cost nothing), and the rest are picked by a hash of their id,
    so next week's run reuses this week's work and only pays for genuinely new documents.
    """
    cutoff = (C.today() - dt.timedelta(days=days)).isoformat()
    docs = [d for d in C.read_jsonl(os.path.join(C.DATA, "corpus.jsonl")) if d.get("date", "") >= cutoff]
    docs.sort(key=lambda d: d["date"], reverse=True)
    total = len(docs)
    if total <= cap:
        return docs, total, cutoff
    cached = set(cached)
    keep = [d for d in docs if d["channel"] in ("company", "press") or d["id"] in cached]
    kept = {d["id"] for d in keep}
    rest = [d for d in docs if d["id"] not in kept]
    room = max(0, cap - len(keep))
    share = room / max(1, len(rest))
    keep += [d for d in rest if int(d["id"][:8], 16) / 0xFFFFFFFF < share]
    keep.sort(key=lambda d: d["date"], reverse=True)
    return keep[:max(cap, len(kept))], total, cutoff


# ---------------------------------------------------------------- 1. extract

def extract_prompt(layers):
    lay = "\n".join(f"- {l['id']}: {l['name']}. {l['desc']}" for l in layers)
    return f"""You classify documents about semiconductors, AI hardware and AI infrastructure software.
For each document decide:
- relevant: true if it is about chips, chip manufacturing, AI hardware, or the systems software that runs AI on hardware (kernels, compilers, serving, scheduling, runtimes, clusters). False for pure ML theory, applications with no hardware or systems angle, finance-only news, or unrelated topics.
- layer: exactly one id from this list:
{lay}
- problem: the problem or bottleneck the work tries to solve, as a short noun phrase of 3-10 words. Name the problem, not the method. Good: "KV-cache memory footprint in long-context serving", "heat removal in 3D-stacked dies". Bad: "a new framework", "our method".
- approach: the method or product, 3-10 words.
- claim: the main quantified result if one is stated, under 12 words, else "".
- maturity: one of research, prototype, product, deployment.
Reply with a compact JSON array only, no indentation, one object per line, one object per document: {{"i": <index>, "relevant": true|false, "layer": "...", "problem": "...", "approach": "...", "claim": "...", "maturity": "..."}}.
Never use semicolons."""


def run_extract(docs, layers, st, assume_yes):
    path = os.path.join(C.DATA, "extract_cache.jsonl")
    cache = {r["id"]: r for r in C.read_jsonl(path) if r.get("v") == EXTRACT_VERSION}
    todo = [d for d in docs if d["id"] not in cache]
    model = st["models"]["extract"]
    if todo:
        chars = sum(len(d["title"]) + len(d.get("summary", "")) for d in todo)
        est_in = chars / 3.6 + len(todo) * 40 + (len(todo) / st["llm"]["extract_batch"]) * 900
        est_out = len(todo) * 75
        p = st["price_per_million_tokens"].get(model, {})
        est = est_in / 1e6 * p.get("input", 0) + est_out / 1e6 * p.get("output", 0)
        C.log(f"Extraction: {len(todo)} new documents ({len(docs) - len(todo)} cached). "
              f"Estimated {est_in/1e6:.1f}M input and {est_out/1e6:.2f}M output tokens on {model}, about ${est:.2f}.")
        if not assume_yes and not llm.FAKE and sys.stdin.isatty():
            if input("Continue? [y/N] ").strip().lower() not in ("y", "yes"):
                C.die("Stopped before analysis. Nothing was spent.", 0)
    system = extract_prompt(layers)
    valid = {l["id"] for l in layers}
    B = st["llm"]["extract_batch"]
    batches = [todo[i:i + B] for i in range(0, len(todo), B)]

    def work(batch):
        lines = []
        for i, d in enumerate(batch):
            txt = d.get("summary") or ""
            lines.append(json.dumps({"i": i, "type": d["channel"], "from": d.get("source", ""),
                                     "title": d["title"], "text": txt[:900]}, ensure_ascii=False))
        out = llm.call("extract", system, "Documents:\n" + "\n".join(lines), model, max_tokens=250 * len(batch) + 1000)
        try:
            rows = llm.parse_json(out)
        except ValueError:
            rows = llm.parse_objects(out)  # a cut-off reply still yields its complete objects
        if isinstance(rows, dict):  # tolerate {"documents": [...]} and similar wrappers
            rows = next((v for v in rows.values() if isinstance(v, list)), [])
        if not isinstance(rows, list) or not rows:
            raise RuntimeError("reply had no document list: " + (out or "")[:200])
        res = []
        for r in rows:
            try:
                d = batch[int(r["i"])]
            except Exception:
                continue
            ok = bool(r.get("relevant")) and r.get("layer") in valid and (r.get("problem") or "").strip()
            res.append({"id": d["id"], "v": EXTRACT_VERSION, "relevant": bool(ok),
                        "layer": r.get("layer") if ok else None,
                        "problem": C.no_semicolons((r.get("problem") or "").strip())[:120],
                        "approach": C.no_semicolons((r.get("approach") or "").strip())[:120],
                        "claim": C.no_semicolons((r.get("claim") or "").strip())[:120],
                        "maturity": r.get("maturity") if r.get("maturity") in ("research", "prototype", "product", "deployment") else "research"})
        if len(res) < len(batch) // 2:
            raise RuntimeError(f"only {len(res)} of {len(batch)} documents answered: " + (out or "")[:200])
        got = {x["id"] for x in res}
        for d in batch:  # documents the model skipped are marked so they are not retried forever
            if d["id"] not in got:
                res.append({"id": d["id"], "v": EXTRACT_VERSION, "relevant": False, "layer": None, "problem": "", "approach": "", "claim": "", "maturity": ""})
        return res

    done = 0
    failed = 0
    with ThreadPoolExecutor(max_workers=st["llm"]["concurrency"]) as ex:
        futs = [ex.submit(work, b) for b in batches]
        for f in as_completed(futs):
            try:
                res = f.result()
            except Exception as e:
                failed += 1
                if failed <= 5:
                    C.log(f"  batch failed: {str(e)[:400]}")
                continue
            C.append_jsonl(path, res)
            for r in res:
                cache[r["id"]] = r
            done += 1
            if done % 10 == 0 or done == len(batches):
                C.log(f"  extracted {done}/{len(batches)} batches")
    if failed:
        C.log(f"  {failed} of {len(batches)} batches failed. Their documents are retried next run.")
        if failed > max(2, 0.1 * len(batches)):
            C.die(f"Too many failed batches ({failed} of {len(batches)}). Stopping so a thin page is not published. "
                  "The batches that worked are cached, so the next run continues from here.")
    return cache


# ---------------------------------------------------------------- 2. canonical problems

def norm_phrase(p):
    return re.sub(r"\s+", " ", re.sub(r"[^a-z0-9+\-/ ]", " ", p.lower())).strip()


CANON_SYS = """You organise research and industry activity into a stable list of problems.
You get free-text problem phrases from one layer of the chip and AI-infrastructure stack, with how often each appears in academic papers (A) and in industry posts and news (I).
Merge them into 6 to 14 distinct problems that together cover at least 85% of the mentions. Each problem is something people are trying to solve, named plainly in 3-8 words (e.g. "Memory bandwidth for LLM decode", "Heat removal in stacked dies"). Avoid vague names like "Efficiency" or "Performance".
Reply with JSON only: {"problems": [{"pid": "<layer>-<short-slug>", "name": "...", "desc": "<one sentence on what the problem is and why it matters>"}]}. Never use semicolons."""

MAP_SYS = """You assign short problem phrases to the closest problem in a fixed list.
Reply with JSON only: {"map": {"<phrase index>": "<pid or other>"}}. Use "other" only when nothing in the list fits."""


def run_canon(layers, docs, ext, st, recanon):
    path = os.path.join(C.DATA, "canon.json")
    canon = {}
    if os.path.exists(path) and not recanon:
        canon = json.load(open(path, encoding="utf-8"))
    model_s, model_e = st["models"]["synthesize"], st["models"]["extract"]
    side_of = {d["id"]: d["side"] for d in docs}
    for layer in layers:
        lid = layer["id"]
        phrases = Counter()
        sides = defaultdict(Counter)
        for d in docs:
            r = ext.get(d["id"])
            if r and r["relevant"] and r["layer"] == lid:
                n = norm_phrase(r["problem"])
                if n:
                    phrases[n] += 1
                    sides[n][side_of[d["id"]]] += 1
        if not phrases:
            continue
        entry = canon.get(lid) or {}
        if not entry.get("problems"):
            top = [p for p, _ in phrases.most_common(320)]
            listing = "\n".join(f"{p} (A {sides[p]['academia']}, I {sides[p]['industry']})" for p in top)
            out = llm.call("canon", CANON_SYS, f"Layer: {layer['name']} ({layer['desc']})\nLayer id: {lid}\nPhrases:\n{listing}",
                           model_s, max_tokens=6000)
            probs = llm.parse_json(out).get("problems", [])
            seen = set()
            clean = []
            for p in probs:
                pid = re.sub(r"[^a-z0-9\-]", "", (p.get("pid") or "").lower()) or f"{lid}-{len(clean)}"
                if not pid.startswith(lid + "-"):
                    pid = f"{lid}-{pid}"
                if pid in seen:
                    continue
                seen.add(pid)
                clean.append({"pid": pid, "name": C.no_semicolons(p.get("name", "")).strip(), "desc": C.no_semicolons(p.get("desc", "")).strip()})
            entry = {"problems": clean, "map": {}, "built": C.today().isoformat()}
            C.log(f"  {lid}: {len(clean)} problems")
        todo = [p for p in phrases if p not in entry["map"]]
        if todo:
            plist = "\n".join(f"{p['pid']}: {p['name']}. {p['desc']}" for p in entry["problems"])
            valid = {p["pid"] for p in entry["problems"]}
            B = st["llm"]["map_batch"]
            chunks = [todo[i:i + B] for i in range(0, len(todo), B)]

            def work(chunk):
                body = "Problems:\n" + plist + "\n\nPhrases:\n" + "\n".join(f"{i}: {p}" for i, p in enumerate(chunk))
                m = llm.parse_json(llm.call("map", MAP_SYS, body, model_e, max_tokens=40 * len(chunk) + 800)).get("map", {})
                return {chunk[int(k)]: (v if v in valid else "other") for k, v in m.items() if str(k).isdigit() and int(k) < len(chunk)}

            with ThreadPoolExecutor(max_workers=st["llm"]["concurrency"]) as ex:
                for f in as_completed([ex.submit(work, c) for c in chunks]):
                    try:
                        entry["map"].update(f.result())
                    except Exception as e:
                        C.log(f"  mapping batch failed for {lid}: {str(e)[:120]}")
        canon[lid] = entry
        with open(path, "w", encoding="utf-8") as f:
            json.dump(canon, f, ensure_ascii=False, indent=1)
    return canon


# ---------------------------------------------------------------- 3. statistics

def months_back(n):
    t = C.today()
    y, m, out = t.year, t.month, []
    for _ in range(n):
        out.append(f"{y:04d}-{m:02d}")
        m -= 1
        if m == 0:
            y, m = y - 1, 12
    return out[::-1]


def compute(layers, docs, ext, canon, st, total_collected, cutoff):
    recent_cut = (C.today() - dt.timedelta(days=st["momentum_recent_days"])).isoformat()
    months = months_back(max(1, min(24, st["window_days"] // 30)))
    rel = []
    for d in docs:
        r = ext.get(d["id"])
        if not (r and r["relevant"]):
            continue
        e = canon.get(r["layer"], {})
        pid = e.get("map", {}).get(norm_phrase(r["problem"]), "other")
        rel.append((d, r, pid if pid != "other" else f"{r['layer']}-other"))

    tot = Counter(d["side"] for d, _, _ in rel)
    tot_recent = Counter(d["side"] for d, _, _ in rel if d["date"] >= recent_cut)
    tot_prior = {s: tot[s] - tot_recent[s] for s in ("academia", "industry")}

    def momentum(rec, pri, side):
        # change in share of that side's attention, recent window vs earlier, with +1 smoothing.
        # None when the side has too few documents for a meaningful rate.
        if rec + pri < 10:
            return None
        a = (rec + 1) / (tot_recent[side] + 10)
        b = (pri + 1) / (tot_prior[side] + 10)
        return round((a / b - 1) * 100)

    probs = {}
    for lid, e in canon.items():
        for p in e.get("problems", []):
            probs[p["pid"]] = {**p, "layer": lid}
    for l in layers:
        probs.setdefault(f"{l['id']}-other", {"pid": f"{l['id']}-other", "name": "Other " + l["name"].lower(), "desc": "Work in this layer that fits none of the named problems.", "layer": l["id"]})

    agg = {pid: {"n": Counter(), "recent": Counter(), "ch": Counter(), "series": {"academia": Counter(), "industry": Counter()},
                 "orgs": Counter(), "co_papers": 0, "papers": 0, "approaches": Counter(), "claims": [], "maturity": Counter(), "ex": {"academia": [], "industry": []}}
           for pid in probs}
    for d, r, pid in rel:
        a = agg[pid]
        s = d["side"]
        a["n"][s] += 1
        if d["date"] >= recent_cut:
            a["recent"][s] += 1
        a["ch"][d["channel"]] += 1
        a["series"][s][d["date"][:7]] += 1
        a["maturity"][r["maturity"]] += 1
        if r["approach"]:
            a["approaches"][r["approach"]] += 1
        if r["claim"]:
            a["claims"].append(r["claim"])
        if s == "academia":
            a["papers"] += 1
            if "company" in (d.get("org_types") or []):
                a["co_papers"] += 1
            for o in (d.get("orgs") or [])[:3]:
                a["orgs"][o] += 1
        else:
            a["orgs"][d.get("source") or ""] += 1
        if len(a["ex"][s]) < 8:
            a["ex"][s].append({"t": d["title"][:180], "u": d["url"], "d": d["date"], "src": d.get("venue") or d.get("source", ""),
                               "ap": r["approach"], "cl": r["claim"]})

    out_probs = []
    for pid, p in probs.items():
        a = agg[pid]
        if sum(a["n"].values()) == 0:
            continue
        ac, ic = a["n"]["academia"], a["n"]["industry"]
        row = {
            "pid": pid, "layer": p["layer"], "name": p["name"], "desc": p["desc"],
            "academia": ac, "industry": ic,
            "a_share": round(100 * ac / max(1, tot["academia"]), 2), "i_share": round(100 * ic / max(1, tot["industry"]), 2),
            "a_mom": momentum(a["recent"]["academia"], ac - a["recent"]["academia"], "academia"),
            "i_mom": momentum(a["recent"]["industry"], ic - a["recent"]["industry"], "industry"),
            "series_a": [a["series"]["academia"].get(m, 0) for m in months],
            "series_i": [a["series"]["industry"].get(m, 0) for m in months],
            "channels": dict(a["ch"]),
            "company_paper_pct": round(100 * a["co_papers"] / a["papers"]) if a["papers"] else None,
            "top_orgs": [o for o, _ in a["orgs"].most_common(6) if o],
            "approaches": [x for x, _ in a["approaches"].most_common(8)],
            "claims": a["claims"][:6],
            "maturity": dict(a["maturity"]),
            "examples": a["ex"],
            "other": pid.endswith("-other"),
        }
        out_probs.append(row)

    # quadrant against the median share among named problems
    named = [p for p in out_probs if not p["other"]]
    if named:
        ma = sorted(p["a_share"] for p in named)[len(named) // 2]
        mi = sorted(p["i_share"] for p in named)[len(named) // 2]
        for p in out_probs:
            hi_a, hi_i = p["a_share"] >= ma, p["i_share"] >= mi
            p["quad"] = "both" if hi_a and hi_i else "research" if hi_a else "industry" if hi_i else "niche"
            if p["quad"] == "niche" and ((p["a_mom"] or 0) >= 40 or (p["i_mom"] or 0) >= 40) and (p["academia"] + p["industry"]) >= 5:
                p["quad"] = "emerging"

    out_layers = []
    for l in layers:
        ps = [p for p in out_probs if p["layer"] == l["id"]]
        ac = sum(p["academia"] for p in ps)
        ic = sum(p["industry"] for p in ps)
        out_layers.append({
            "id": l["id"], "name": l["name"], "desc": l["desc"], "academia": ac, "industry": ic,
            "a_share": round(100 * ac / max(1, tot["academia"]), 1), "i_share": round(100 * ic / max(1, tot["industry"]), 1),
            "a_mom": momentum(sum(agg[p["pid"]]["recent"]["academia"] for p in ps), ac - sum(agg[p["pid"]]["recent"]["academia"] for p in ps), "academia"),
            "i_mom": momentum(sum(agg[p["pid"]]["recent"]["industry"] for p in ps), ic - sum(agg[p["pid"]]["recent"]["industry"] for p in ps), "industry"),
            "series_a": [sum(p["series_a"][i] for p in ps) for i in range(len(months))],
            "series_i": [sum(p["series_i"][i] for p in ps) for i in range(len(months))],
        })

    ch_all = Counter(d["channel"] for d, _, _ in rel)
    srcs = Counter((d.get("source") if d["side"] == "industry" else (d.get("venue") or "arXiv")) for d, _, _ in rel)
    co = sum(1 for d, _, _ in rel if d["side"] == "academia" and "company" in (d.get("org_types") or []))
    with_aff = sum(1 for d, _, _ in rel if d["side"] == "academia" and d.get("org_types"))
    meta = {
        "as_of": C.today().isoformat(), "window_from": cutoff, "window_days": st["window_days"],
        "recent_days": st["momentum_recent_days"], "months": months,
        "collected": total_collected, "analysed": len(docs), "relevant": len(rel),
        "academia": tot["academia"], "industry": tot["industry"], "channels": dict(ch_all),
        "sources": len(srcs), "top_sources": srcs.most_common(25),
        "company_paper_pct": round(100 * co / with_aff) if with_aff else None,
        "problems": len([p for p in out_probs if not p["other"]]),
    }
    return {"meta": meta, "layers": out_layers, "problems": out_probs}


# ---------------------------------------------------------------- 4. commentary

LAYER_SYS = """You write the commentary for one layer of a public research page called Directions. It shows what academia (papers and preprints) and industry (company blogs, newsrooms, trade press and news) are each working on in chips and AI infrastructure.
You get the layer's problems with counts, share of each side's attention, momentum (change in share over the recent window, in percent), common approaches, quantified claims and example titles.
Reply with JSON only:
{"headline": "<one sentence, max 16 words, the main finding>",
 "academia": "<2-3 sentences: what researchers concentrate on and how>",
 "industry": "<2-3 sentences: what companies concentrate on and ship>",
 "gap": "<1-2 sentences: where the two sides diverge or converge>",
 "watch": ["<3 short items to watch, each under 14 words>"],
 "problems": {"<pid>": "<one sentence on the state of this problem>"}}
""" + STYLE

TOP_SYS = """You write the opening summary of a public research page called Directions, about what academia and industry are each working on across the chip and AI-infrastructure stack.
You get every layer's headline and the problems with counts, shares and momentum.
Reply with JSON only:
{"headline": "<one sentence, max 18 words>",
 "summary": "<3-4 sentences>",
 "academia_focus": "<2 sentences>",
 "industry_focus": "<2 sentences>",
 "top": [{"pid": "<pid>", "why": "<one sentence why it is a direction to watch>"}]}
Pick 8 to 10 entries for "top", mixing problems that are large, fast-rising, or where the two sides diverge.
""" + STYLE

OPP_SYS = """You are a strategy analyst for a small team. You get their private context, then evidence on what academia and industry are working on across chips and AI infrastructure (problems with counts, shares, momentum, approaches, active organisations).
Find 8 to 12 concrete opportunities for this team. Favour gaps: problems where research is ahead of industry, problems industry is paying for where research shows a working approach, and things they can prototype and measure quickly in their planned infrastructure sandbox (attention, schedulers, runtimes, kernels, serving, memory).
Reply with JSON only:
{"summary": "<3 sentences>",
 "opportunities": [{"title": "<max 10 words>", "kind": "<sandbox experiment | data product | model feature | partnership | research bet>",
   "pids": ["<evidence pid>"], "why_now": "<2 sentences citing the numbers given>", "who": "<organisations already active, from the evidence>",
   "sandbox_test": "<how to test it in the infrastructure sandbox, or empty>", "risk": "<1 sentence>", "first_step": "<1 sentence, doable in two weeks>"}]}
""" + STYLE


def brief_problem(p):
    return {"pid": p["pid"], "name": p["name"], "desc": p["desc"], "papers": p["academia"], "industry_items": p["industry"],
            "academia_share_pct": p["a_share"], "industry_share_pct": p["i_share"],
            "academia_momentum_pct": p["a_mom"], "industry_momentum_pct": p["i_mom"],
            "papers_with_company_author_pct": p["company_paper_pct"], "active": p["top_orgs"][:5],
            "approaches": p["approaches"][:6], "claims": p["claims"][:4],
            "example_titles": [e["t"] for e in p["examples"]["academia"][:3] + p["examples"]["industry"][:3]]}


def write_commentary(res, st):
    model = st["models"]["synthesize"]
    briefs = {}

    def one(layer):
        ps = [brief_problem(p) for p in res["problems"] if p["layer"] == layer["id"]]
        if not ps:
            return layer["id"], None
        body = json.dumps({"layer": layer["name"], "papers": layer["academia"], "industry_items": layer["industry"],
                           "academia_momentum_pct": layer["a_mom"], "industry_momentum_pct": layer["i_mom"],
                           "recent_window_days": res["meta"]["recent_days"], "problems": ps}, ensure_ascii=False)
        return layer["id"], llm.parse_json(llm.call("layer", LAYER_SYS, body, model, max_tokens=6000))

    with ThreadPoolExecutor(max_workers=st["llm"]["concurrency"]) as ex:
        for f in as_completed([ex.submit(one, l) for l in res["layers"]]):
            try:
                lid, b = f.result()
                if b:
                    briefs[lid] = C.scrub(b)
            except Exception as e:
                C.log(f"  layer commentary failed: {str(e)[:160]}")
    for l in res["layers"]:
        l["brief"] = briefs.get(l["id"])
        for p in res["problems"]:
            if p["layer"] == l["id"] and l["brief"]:
                p["note"] = (l["brief"].get("problems") or {}).get(p["pid"], "")
    body = json.dumps({"meta": {k: res["meta"][k] for k in ("academia", "industry", "relevant", "recent_days")},
                       "layers": [{"id": l["id"], "name": l["name"], "papers": l["academia"], "industry_items": l["industry"],
                                   "headline": (l.get("brief") or {}).get("headline", "")} for l in res["layers"]],
                       "problems": [{k: v for k, v in brief_problem(p).items() if k not in ("example_titles", "claims", "desc")}
                                    for p in res["problems"] if not p["other"]]}, ensure_ascii=False)
    try:
        top = C.scrub(llm.parse_json(llm.call("top", TOP_SYS, body, model, max_tokens=6000)))
        valid = {p["pid"] for p in res["problems"]}
        top["top"] = [t for t in top.get("top", []) if t.get("pid") in valid]
    except Exception as e:
        C.log(f"  summary failed: {str(e)[:160]}")
        top = None
    res["overview"] = top
    return res


def write_opportunities(res, st):
    ctx_path = os.path.join(C.CONFIG, "context.md")
    ctx = open(ctx_path, encoding="utf-8").read() if os.path.exists(ctx_path) else ""
    body = "PRIVATE CONTEXT:\n" + ctx + "\n\nEVIDENCE:\n" + json.dumps(
        {"layers": [{"id": l["id"], "name": l["name"], "headline": (l.get("brief") or {}).get("headline", "")} for l in res["layers"]],
         "problems": [brief_problem(p) for p in res["problems"] if not p["other"]]}, ensure_ascii=False)
    try:
        opp = C.scrub(llm.parse_json(llm.call("opp", OPP_SYS, body, st["models"]["synthesize"], max_tokens=10000)))
    except Exception as e:
        C.log(f"  opportunities failed: {str(e)[:160]}")
        return None
    opp["as_of"] = res["meta"]["as_of"]
    names = {p["pid"]: p["name"] for p in res["problems"]}
    for o in opp.get("opportunities", []):
        o["evidence"] = [{"pid": x, "name": names.get(x, x)} for x in o.get("pids", []) if x in names]
    with open(os.path.join(C.PRIVATE, "opportunities.json"), "w", encoding="utf-8") as f:
        json.dump(opp, f, ensure_ascii=False, indent=1)
    return opp


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--yes", action="store_true", help="do not ask before spending API credit")
    ap.add_argument("--recanon", action="store_true", help="rebuild the problem lists from scratch")
    ap.add_argument("--days", type=int)
    ap.add_argument("--no-private", action="store_true")
    a = ap.parse_args(argv)
    C.ensure_dirs()
    st = C.settings()
    if a.days:
        st["window_days"] = a.days
    if os.environ.get("DIRECTIONS_CONCURRENCY", "").isdigit():
        st["llm"]["concurrency"] = int(os.environ["DIRECTIONS_CONCURRENCY"])
    if llm.FAKE:
        from . import fake
        llm.set_fake_handler(fake.handler)
    layers = C.load_json("taxonomy.json")["layers"]
    cached = [r["id"] for r in C.read_jsonl(os.path.join(C.DATA, "extract_cache.jsonl")) if r.get("v") == EXTRACT_VERSION]
    docs, total, cutoff = load_corpus(st["window_days"], st["limits"]["max_docs_for_analysis"], cached)
    if not docs:
        C.die("The corpus is empty. Run the collector first: python3 -m directions.collect")
    C.log(f"Analysing {len(docs)} of {total} documents since {cutoff}")
    ext = run_extract(docs, layers, st, a.yes)
    n_rel = sum(1 for d in docs if ext.get(d["id"], {}).get("relevant"))
    C.log(f"Relevant: {n_rel} of {len(docs)}")
    if n_rel == 0:
        C.die("No relevant documents after extraction.")
    C.log("Naming problems per layer")
    canon = run_canon(layers, docs, ext, st, a.recanon)
    C.log("Computing statistics")
    res = compute(layers, docs, ext, canon, st, total, cutoff)
    C.log("Writing commentary")
    res = write_commentary(res, st)
    with open(os.path.join(C.DATA, "analysis.json"), "w", encoding="utf-8") as f:
        json.dump(C.scrub(res), f, ensure_ascii=False)
    if not a.no_private:
        C.log("Writing private opportunities")
        write_opportunities(res, st)
    total_cost, lines = llm.cost(st["price_per_million_tokens"])
    for line in lines:
        C.log("  " + line)
    C.log(f"Claude API this run: about ${total_cost:.2f} (estimate from config prices)")


if __name__ == "__main__":
    main()

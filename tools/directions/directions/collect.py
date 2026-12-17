"""Collect papers (academia) and company blogs, newsrooms and press (industry).

Usage: python3 -m directions.collect [--days 365] [--only arxiv,openalex,feeds,news]
Writes data/corpus.jsonl (merged with earlier runs, deduplicated) and data/collect_log.json.
"""
import argparse
import datetime as dt
import json
import os
import re
import urllib.parse
import xml.etree.ElementTree as ET

from . import common as C

ATOM = "{http://www.w3.org/2005/Atom}"


# ---------------------------------------------------------------- arXiv

def _arxiv_query(q, start, n):
    url = ("https://export.arxiv.org/api/query?" + urllib.parse.urlencode(
        {"search_query": q, "start": start, "max_results": n, "sortBy": "submittedDate", "sortOrder": "descending"}))
    return C.http_get(url, min_interval=3.5, timeout=60, retries=6, backoff=20)


def _parse_arxiv(xml_text, label):
    out = []
    try:
        root = ET.fromstring(xml_text)
    except ET.ParseError:
        return out, None
    oldest = None
    for e in root.findall(ATOM + "entry"):
        title = C.clean_text(e.findtext(ATOM + "title"))
        date = C.parse_date(e.findtext(ATOM + "published"))
        url = (e.findtext(ATOM + "id") or "").strip()
        if not title or not date:
            continue
        oldest = date if oldest is None or date < oldest else oldest
        cats = [c.get("term") for c in e.findall(ATOM + "category")]
        out.append({
            "id": C.doc_id("arxiv", url.split("/abs/")[-1].split("v")[0]),
            "side": "academia", "channel": "preprint", "source": "arXiv " + label,
            "title": title, "summary": C.clean_text(e.findtext(ATOM + "summary"), 1200),
            "url": url, "date": date, "venue": "arXiv", "cats": cats[:4], "org_types": [], "orgs": [],
        })
    return out, oldest


def collect_arxiv(src, cutoff, limits):
    docs, stats = [], {}
    cap = limits["arxiv_per_category"]
    jobs = [(c, "cat:" + c, None) for c in src["take_all"]]
    strict = set(src.get("strict_categories", []))
    for c in src["filtered"]:
        kw = src["strict_keywords"] if c in strict else src["filter_keywords"]
        kw_re = re.compile("|".join(re.escape(k.lower()) for k in kw))
        for i in range(0, len(kw), 10):
            part = " OR ".join('abs:"%s"' % k if " " in k else "abs:" + k for k in kw[i:i + 10])
            jobs.append((c, "cat:%s AND (%s)" % (c, part), kw_re))
    for label, q, kw_re in jobs:
        got, start = 0, 0
        while stats.get(label, 0) + got < cap:
            text = _arxiv_query(q, start, 200)
            if not text:
                break
            batch, oldest = _parse_arxiv(text, label)
            if not batch:
                break
            for d in batch:
                if d["date"] < cutoff:
                    continue
                if kw_re is not None and not kw_re.search((d["title"] + " " + d["summary"]).lower()):
                    continue
                docs.append(d)
                got += 1
            start += 200
            if oldest and oldest < cutoff:
                break
        stats[label] = stats.get(label, 0) + got
        C.log(f"  arXiv {label}: +{got} (total {stats[label]})")
    return docs, stats


# ---------------------------------------------------------------- OpenAlex

def _abstract(inv):
    if not inv:
        return ""
    pos = {}
    for word, idxs in inv.items():
        for i in idxs:
            pos[i] = word
    return " ".join(pos[i] for i in sorted(pos))


def collect_openalex(taxonomy, cutoff, limits, email):
    docs, stats = [], {}
    key = os.environ.get("OPENALEX_API_KEY", "")
    email = email or os.environ.get("OPENALEX_EMAIL", "")
    for layer in taxonomy["layers"]:
        n_layer = 0
        for q in layer["queries"]:
            got, page = 0, 1
            while got < limits["openalex_per_query"]:
                params = {
                    "search": q,
                    "filter": "from_publication_date:%s,type:article|preprint" % cutoff,
                    "per_page": 100, "page": page, "sort": "publication_date:desc",
                    "select": "id,doi,title,publication_date,abstract_inverted_index,primary_location,authorships,type",
                }
                if email:
                    params["mailto"] = email
                if key:
                    params["api_key"] = key
                text = C.http_get("https://api.openalex.org/works?" + urllib.parse.urlencode(params), min_interval=1.0, retries=6, backoff=15)
                if not text:
                    break
                try:
                    res = json.loads(text).get("results", [])
                except ValueError:
                    break
                if not res:
                    break
                for w in res:
                    title = C.clean_text(w.get("title"))
                    date = w.get("publication_date")
                    if not title or not date or date < cutoff:
                        continue
                    loc = w.get("primary_location") or {}
                    srcd = loc.get("source") or {}
                    insts = [i for a in (w.get("authorships") or []) for i in (a.get("institutions") or [])]
                    types = sorted({i.get("type") for i in insts if i.get("type")})
                    names = []
                    for i in insts:
                        nm = i.get("display_name")
                        if nm and nm not in names:
                            names.append(nm)
                    venue = srcd.get("display_name") or ""
                    docs.append({
                        "id": C.doc_id("oa", C.norm_title(title)),
                        "side": "academia", "channel": "preprint" if w.get("type") == "preprint" or "arxiv" in venue.lower() else "paper",
                        "source": "OpenAlex", "title": title,
                        "summary": C.clean_text(_abstract(w.get("abstract_inverted_index")), 1200),
                        "url": w.get("doi") or loc.get("landing_page_url") or w.get("id"),
                        "date": date, "venue": venue, "org_types": types, "orgs": names[:4],
                        "query_layer": layer["id"],
                    })
                    got += 1
                page += 1
                if len(res) < 100:
                    break
            n_layer += got
        stats[layer["id"]] = n_layer
        C.log(f"  OpenAlex {layer['id']}: {n_layer}")
    return docs, stats


# ---------------------------------------------------------------- RSS / Atom

def _find(el, *names):
    for n in names:
        v = el.find(n)
        if v is not None:
            return v
    return None


def parse_feed(text):
    """Return a list of (title, link, summary, date) from RSS 2.0 or Atom."""
    items = []
    try:
        root = ET.fromstring(text.encode("utf-8") if isinstance(text, str) else text)
    except ET.ParseError:
        return items
    for it in root.iter():
        tag = it.tag.split("}")[-1]
        if tag not in ("item", "entry"):
            continue
        kids = {c.tag.split("}")[-1]: c for c in it}
        title = C.clean_text(kids["title"].text if "title" in kids else "")
        link = ""
        if "link" in kids:
            link = kids["link"].get("href") or (kids["link"].text or "")
        for c in it:
            if c.tag.split("}")[-1] == "link" and c.get("rel") in (None, "alternate") and c.get("href"):
                link = c.get("href")
                break
        summ = ""
        for k in ("description", "summary", "encoded", "content"):
            if k in kids and (kids[k].text or "").strip():
                summ = kids[k].text
                break
        date = None
        for k in ("pubDate", "published", "updated", "date"):
            if k in kids and kids[k].text:
                date = C.parse_date(kids[k].text)
                if date:
                    break
        src = kids["source"].text if "source" in kids and kids["source"].text else ""
        if title and link:
            items.append((title, link.strip(), C.clean_text(summ, 1200), date, src))
    return items


def discover_feed(home):
    page = C.http_get(home, timeout=20, retries=1)
    if not page:
        return None
    for m in re.finditer(r"<link[^>]+>", page, re.I):
        tag = m.group(0)
        if re.search(r'rel=["\']alternate', tag, re.I) and re.search(r"(rss|atom)\+xml", tag, re.I):
            href = re.search(r'href=["\']([^"\']+)', tag)
            if href:
                return urllib.parse.urljoin(home, html_unescape(href.group(1)))
    return None


def html_unescape(s):
    import html
    return html.unescape(s)


def collect_feeds(entries, cutoff, limits, side_channel):
    docs, stats = [], {}
    for e in entries:
        feed = e.get("feed")
        text = C.http_get(feed, timeout=25, retries=2) if feed else None
        if not text or not parse_feed(text):
            found = discover_feed(e["home"]) if e.get("home") else None
            if found and found != feed:
                feed = found
                text = C.http_get(feed, timeout=25, retries=2)
        n = 0
        pages = [text] if text else []
        if text and e.get("wordpress"):
            for p in range(2, limits["feed_pages_wordpress"] + 1):
                items = parse_feed(pages[-1])
                if not items or min((i[3] or "9999") for i in items) < cutoff:
                    break
                sep = "&" if "?" in feed else "?"
                more = C.http_get(f"{feed}{sep}paged={p}", timeout=25, retries=1)
                if not more or not parse_feed(more):
                    break
                pages.append(more)
        for t in pages:
            for title, link, summ, date, _ in parse_feed(t):
                if not date or date < cutoff:
                    continue
                docs.append({
                    "id": C.doc_id("feed", link), "side": "industry", "channel": side_channel,
                    "source": e["name"], "title": title, "summary": summ, "url": link, "date": date,
                    "venue": e["name"], "org_types": ["company"] if side_channel == "company" else [], "orgs": [e["name"]] if side_channel == "company" else [],
                })
                n += 1
        stats[e["name"]] = n
        C.log(f"  {side_channel} {e['name']}: {n}" + ("" if text else "  (no feed found, Google News only)"))
    return docs, stats


def month_slices(end, n, cutoff):
    """Calendar-month windows (after, before) back from `end`, newest first, clipped to the cutoff."""
    out, y, m = [], end.year, end.month
    for _ in range(n):
        start = dt.date(y, m, 1)
        nxt = dt.date(y + (m == 12), m % 12 + 1, 1)
        before = min(nxt, end + dt.timedelta(days=1))
        out.append((max(start.isoformat(), cutoff), before.isoformat()))
        if start.isoformat() <= cutoff:
            break
        m -= 1
        if m == 0:
            y, m = y - 1, 12
    return out


def collect_news(entries, cutoff, limits):
    """Google News RSS, one query per company per month, so a full year is covered."""
    docs, stats = [], {}
    months = month_slices(C.today(), limits["google_news_months"], cutoff)
    for e in entries:
        q = e.get("news_query")
        if not q:
            continue
        n = 0
        for a, b in months:
            url = "https://news.google.com/rss/search?" + urllib.parse.urlencode(
                {"q": f"{q} after:{a} before:{b}", "hl": "en-US", "gl": "US", "ceid": "US:en"})
            text = C.http_get(url, min_interval=1.5, timeout=25, retries=2)
            if not text:
                continue
            for title, link, summ, date, src in parse_feed(text):
                if not date or date < cutoff:
                    continue
                pub = src or (title.rsplit(" - ", 1)[-1] if " - " in title else "")
                clean_title = title.rsplit(" - ", 1)[0] if " - " in title else title
                docs.append({
                    "id": C.doc_id("news", C.norm_title(clean_title)), "side": "industry", "channel": "news",
                    "source": e["name"], "title": clean_title, "summary": "", "url": link, "date": date,
                    "venue": pub, "org_types": [], "orgs": [e["name"]],
                })
                n += 1
        stats[e["name"]] = n
        C.log(f"  news {e['name']}: {n}")
    return docs, stats


# ---------------------------------------------------------------- merge

def merge(old, new):
    """Deduplicate by id and by normalised title. Papers found in both arXiv and OpenAlex keep the
    arXiv link and gain OpenAlex's institution data."""
    by_id, by_title = {}, {}
    for d in old + new:
        t = C.norm_title(d["title"])
        if d["id"] in by_id:
            continue
        if t in by_title and len(t) > 25:
            keep = by_title[t]
            if d.get("org_types") and not keep.get("org_types"):
                keep["org_types"], keep["orgs"] = d["org_types"], d.get("orgs", [])
            if d.get("venue") and keep.get("venue") == "arXiv" and d["venue"] != "arXiv":
                keep["venue"] = d["venue"]
            if not keep.get("summary") and d.get("summary"):
                keep["summary"] = d["summary"]
            continue
        by_id[d["id"]] = d
        by_title[t] = d
    return list(by_id.values())


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--days", type=int)
    ap.add_argument("--only", default="arxiv,openalex,feeds,news")
    a = ap.parse_args(argv)
    C.ensure_dirs()
    st = C.settings()
    days = a.days or st["window_days"]
    cutoff = (C.today() - dt.timedelta(days=days)).isoformat()
    src = C.load_json("sources.json")
    tax = C.load_json("taxonomy.json")
    limits = st["limits"]
    only = set(a.only.split(","))
    C.log(f"Collecting from {cutoff} to {C.today()} ({days} days)")

    new, log = [], {"run": C.today().isoformat(), "cutoff": cutoff, "stats": {}}
    if "arxiv" in only:
        C.log("arXiv (3 s between requests, this is the slow part)")
        d, s = collect_arxiv(src["arxiv"], cutoff, limits); new += d; log["stats"]["arxiv"] = s
    if "openalex" in only:
        C.log("OpenAlex")
        d, s = collect_openalex(tax, cutoff, limits, st.get("contact_email")); new += d; log["stats"]["openalex"] = s
    if "feeds" in only:
        C.log("Company blogs and newsrooms")
        d, s = collect_feeds(src["industry"], cutoff, limits, "company"); new += d; log["stats"]["company"] = s
        C.log("Trade press")
        d, s = collect_feeds(src["press"], cutoff, limits, "press"); new += d; log["stats"]["press"] = s
    if "news" in only:
        C.log("Google News (company announcements)")
        d, s = collect_news(src["industry"], cutoff, limits); new += d; log["stats"]["news"] = s

    path = os.path.join(C.DATA, "corpus.jsonl")
    old = C.read_jsonl(path)
    merged = merge(old, new)
    C.write_jsonl(path, merged)
    log["new_rows"] = len(new)
    log["corpus"] = len(merged)
    with open(os.path.join(C.DATA, "collect_log.json"), "w", encoding="utf-8") as f:
        json.dump(log, f, indent=1)
    by = {}
    for d in merged:
        by[d["channel"]] = by.get(d["channel"], 0) + 1
    C.log(f"Corpus: {len(merged)} documents " + json.dumps(by))
    if len(merged) == 0:
        C.die("Nothing was collected. Check your internet connection and run again.")


if __name__ == "__main__":
    main()

"""Check the public page before it can be published.

- no semicolons in visible text, attributes or data strings (site house rule)
- not an offline test build
- data block parses and has content
Writes site/.checked when everything passes. publish.sh refuses to run without it.
Usage: python3 -m directions.check
"""
import json
import os
import re
from html.parser import HTMLParser

from . import common as C


class _P(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.stack, self.hits, self.data = [], [], None

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag in ("script", "style"):
            self.stack.append((tag, a.get("id")))
        for k in ("title", "alt", "aria-label", "content", "data-tip", "placeholder"):
            if a.get(k) and ";" in a[k] and k != "content":
                self.hits.append(f"attribute {k}: {a[k][:80]}")
            if k == "content" and a.get("name") == "description" and ";" in (a.get(k) or ""):
                self.hits.append("meta description")

    def handle_endtag(self, tag):
        if self.stack and self.stack[-1][0] == tag:
            self.stack.pop()

    def handle_data(self, d):
        if self.stack:
            if self.stack[-1] == ("script", "data"):
                self.data = (self.data or "") + d
            return
        if ";" in d:
            self.hits.append("text: " + d.strip()[:80])


def _walk(o, path, hits):
    if isinstance(o, str):
        if ";" in o:
            hits.append(f"data {path}: {o[:80]}")
    elif isinstance(o, list):
        for i, x in enumerate(o):
            _walk(x, f"{path}[{i}]", hits)
    elif isinstance(o, dict):
        for k, v in o.items():
            if k not in ("u", "url"):
                _walk(v, f"{path}.{k}", hits)


def main():
    page = os.path.join(C.SITE, "index.html")
    flag = os.path.join(os.path.dirname(C.SITE), ".checked")
    if os.path.exists(flag):
        os.remove(flag)
    if not os.path.exists(page):
        C.die("No page to check. Run the build first.")
    p = _P()
    p.feed(open(page, encoding="utf-8").read())
    problems = list(p.hits)
    try:
        data = json.loads(p.data or "")
    except ValueError:
        data = None
        problems.append("data block does not parse")
    if data:
        _walk(data, "data", problems)
        if data.get("meta", {}).get("test_mode"):
            problems.append("this is an offline test build (DIRECTIONS_FAKE_LLM=1). Rebuild with a real API key before publishing")
        if not data.get("problems"):
            problems.append("no problems in the data")
        rel = data.get("meta", {}).get("relevant", 0)
        if rel < 300:
            problems.append(f"only {rel} relevant documents. The analysis probably failed part-way, so the page would be misleading")
    if problems:
        C.log(f"CHECK FAILED ({len(problems)}):")
        for x in problems[:30]:
            C.log("  - " + x)
        raise SystemExit(1)
    with open(flag, "w") as f:
        f.write(C.today().isoformat())
    C.log("Check passed: no semicolons in visible text or data, real analysis, data present.")


if __name__ == "__main__":
    main()

"""Offline stand-in for Claude, used only when DIRECTIONS_FAKE_LLM=1 (tests and dry runs).
It returns well-formed placeholder answers so every step of the pipeline can be exercised without an API key.
Its words are not analysis. Never publish a page built in this mode.
"""
import json
import re

RULES = [
    ("kernels", r"attention|kernel|quantiz|compiler|triton|fusion|flash"),
    ("systems", r"serving|kv cache|schedul|runtime|batch|decode|prefill|cluster|parallel"),
    ("memory", r"hbm|dram|memory|nand|cxl|mram|sram"),
    ("packaging", r"chiplet|bonding|packag|interposer|ucie|substrate"),
    ("interconnect", r"optic|photonic|serdes|interconnect|network|nvlink"),
    ("paradigms", r"neuromorph|spiking|in-memory|analog|wafer-scale|probabilistic"),
    ("power", r"power|thermal|cooling|energy|voltage"),
    ("reliability", r"reliab|fault|corruption|aging|security|test"),
    ("eda", r"rtl|verilog|eda|placement|routing|synthesis|verification"),
    ("process", r"euv|lithograph|transistor|gate-all-around|backside|fab|yield"),
    ("datacenter", r"data ?cent|rack|grid|utiliz"),
    ("architecture", r"accelerat|gpu|npu|tpu|risc-v|systolic|dataflow|sparsity|fp4|fp8"),
]


def _layer(text):
    t = text.lower()
    for lid, rx in RULES:
        if re.search(rx, t):
            return lid
    return None


def handler(task, user):
    if task == "extract":
        out = []
        for line in user.splitlines():
            if not line.startswith("{"):
                continue
            d = json.loads(line)
            lid = _layer(d["title"] + " " + d.get("text", ""))
            words = re.findall(r"[A-Za-z][A-Za-z\-]+", d["title"])
            out.append({"i": d["i"], "relevant": lid is not None, "layer": lid or "architecture",
                        "problem": " ".join(words[:4]).lower() or "unknown", "approach": " ".join(words[4:8]).lower(),
                        "claim": "", "maturity": "research" if d["type"] in ("preprint", "paper") else "product"})
        return json.dumps(out)
    if task == "canon":
        lid = re.search(r"Layer id: (\S+)", user).group(1)
        return json.dumps({"problems": [{"pid": f"{lid}-p{i}", "name": f"Placeholder problem {i} in {lid}",
                                         "desc": "Placeholder description from the offline test mode."} for i in range(4)]})
    if task == "map":
        pids = re.findall(r"^(\S+-p\d): ", user, re.M)
        ph = re.findall(r"^(\d+): (.*)$", user, re.M)
        return json.dumps({"map": {i: pids[len(p) % len(pids)] if pids else "other" for i, p in ph}})
    if task == "layer":
        d = json.loads(user)
        return json.dumps({"headline": "Offline test headline for " + d["layer"],
                           "academia": "Test mode text. Researchers focus on the listed problems.",
                           "industry": "Test mode text. Companies focus on shipping products.",
                           "gap": "Test mode text about the gap.",
                           "watch": ["First item to watch", "Second item to watch", "Third item to watch"],
                           "problems": {p["pid"]: "Test note for this problem." for p in d["problems"]}})
    if task == "top":
        d = json.loads(user)
        return json.dumps({"headline": "Offline test run, not real analysis",
                           "summary": "This page was built in offline test mode. The numbers are real counts of the test corpus. The words are placeholders.",
                           "academia_focus": "Placeholder.", "industry_focus": "Placeholder.",
                           "top": [{"pid": p["pid"], "why": "Placeholder reason."} for p in d["problems"][:8]]})
    if task == "opp":
        return json.dumps({"summary": "Offline test mode. Placeholder opportunities.",
                           "opportunities": [{"title": f"Placeholder opportunity {i}", "kind": "sandbox experiment", "pids": [],
                                              "why_now": "Placeholder.", "who": "", "sandbox_test": "Placeholder.", "risk": "Placeholder.",
                                              "first_step": "Placeholder."} for i in range(3)]})
    return "{}"

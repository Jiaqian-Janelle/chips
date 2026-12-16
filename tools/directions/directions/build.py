"""Render site/directions/index.html (public) and private/opportunities.html (never published).

Usage: python3 -m directions.build
"""
import datetime as dt
import html
import json
import os

from . import common as C
from . import llm


def _date_long(iso):
    d = dt.date.fromisoformat(iso)
    return f"{d.day} {d.strftime('%b %Y')}"


def build_public(res):
    m = res["meta"]
    ov = res.get("overview") or {}
    data = json.dumps(res, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    title = "Directions: what academia and industry are working on"
    desc = (f"Directions maps {m['relevant']:,} papers, company posts and news from the past {m['window_days']} days "
            f"to the problems academia and industry are each trying to solve across chips and AI infrastructure. Data as of {_date_long(m['as_of'])}.")
    lead = ov.get("summary") or "What researchers and companies are each trying to solve, from materials to data-centre software."
    head = ov.get("headline") or "Where research and industry are pointing"
    page = TEMPLATE
    for k, v in {
        "{{TITLE}}": html.escape(title), "{{DESC}}": html.escape(C.no_semicolons(desc)),
        "{{ASOF}}": _date_long(m["as_of"]), "{{DAYS}}": str(m["window_days"]),
        "{{LEAD}}": html.escape(C.no_semicolons(lead)), "{{HEAD}}": html.escape(C.no_semicolons(head)),
        "{{DATA}}": data,
    }.items():
        page = page.replace(k, v)
    os.makedirs(C.SITE, exist_ok=True)
    with open(os.path.join(C.SITE, "index.html"), "w", encoding="utf-8") as f:
        f.write(page)
    return os.path.join(C.SITE, "index.html")


def _pct(v):
    return "n/a" if v is None else f"{v:+d}%"


def build_private(res, opp):
    if not opp:
        return None
    esc = html.escape
    probs = {p["pid"]: p for p in res["problems"]}
    cards = []
    for i, o in enumerate(opp.get("opportunities", []), 1):
        ev = "".join(
            f"<li>{esc(e['name'])} <span class=mu>· papers {probs[e['pid']]['academia']}, industry {probs[e['pid']]['industry']}, "
            f"momentum A {_pct(probs[e['pid']]['a_mom'])} I {_pct(probs[e['pid']]['i_mom'])}</span></li>"
            for e in o.get("evidence", []) if e["pid"] in probs)
        cards.append(f"""<article class=card><div class=k>{i:02d} · {esc(o.get('kind',''))}</div><h2>{esc(o.get('title',''))}</h2>
<p><b>Why now.</b> {esc(o.get('why_now',''))}</p><p><b>Who is active.</b> {esc(o.get('who',''))}</p>
{f"<p><b>Sandbox test.</b> {esc(o['sandbox_test'])}</p>" if o.get('sandbox_test') else ''}
<p><b>Risk.</b> {esc(o.get('risk',''))}</p><p><b>First step.</b> {esc(o.get('first_step',''))}</p>
{f"<ul class=ev>{ev}</ul>" if ev else ''}</article>""")
    page = f"""<!DOCTYPE html><html lang=en><head><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1">
<meta name=robots content="noindex,nofollow"><title>Opportunities (private)</title>
<style>:root{{color-scheme:dark;--bg:#0A0D11;--p1:#10161C;--ln:#22303B;--ink:#E8EEF2;--mu:#93A1AD;--te:#3DD6C8;--cu:#E8915A}}
body{{margin:0;background:var(--bg);color:var(--ink);font:16px/1.6 "IBM Plex Sans",system-ui,-apple-system,sans-serif}}
.wrap{{max-width:980px;margin:0 auto;padding:40px max(4vw,16px)}}h1{{font-size:clamp(28px,4vw,42px);margin:8px 0}}
.priv{{display:inline-block;border:1px solid var(--cu);color:var(--cu);border-radius:999px;padding:3px 12px;font-size:13px}}
.mu{{color:var(--mu)}}.card{{background:var(--p1);border:1px solid var(--ln);border-radius:12px;padding:20px;margin-top:16px}}
.card h2{{margin:4px 0 10px;font-size:21px}}.card p{{margin:6px 0}}.k{{font-size:13px;color:var(--te);text-transform:uppercase;letter-spacing:.06em}}
.ev{{margin:10px 0 0;padding-left:18px;font-size:14.5px}}</style></head><body><div class=wrap>
<span class=priv>Private · not for the public site</span><h1>Opportunities from Directions</h1>
<p class=mu>As of {esc(_date_long(res['meta']['as_of']))}. Built from {res['meta']['relevant']:,} documents and config/context.md.</p>
<p>{esc(opp.get('summary',''))}</p>{''.join(cards)}</div></body></html>"""
    path = os.path.join(C.PRIVATE, "opportunities.html")
    with open(path, "w", encoding="utf-8") as f:
        f.write(page)
    md = [f"# Opportunities (private), {res['meta']['as_of']}", "", opp.get("summary", ""), ""]
    for i, o in enumerate(opp.get("opportunities", []), 1):
        md += [f"## {i}. {o.get('title','')} ({o.get('kind','')})", "", f"- Why now: {o.get('why_now','')}", f"- Who: {o.get('who','')}",
               f"- Sandbox test: {o.get('sandbox_test','')}", f"- Risk: {o.get('risk','')}", f"- First step: {o.get('first_step','')}",
               "- Evidence: " + ", ".join(e["name"] for e in o.get("evidence", [])), ""]
    with open(os.path.join(C.PRIVATE, "opportunities.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(md))
    return path


def main(argv=None):
    C.ensure_dirs()
    p = os.path.join(C.DATA, "analysis.json")
    if not os.path.exists(p):
        C.die("No data/analysis.json yet. Run the analysis first.")
    res = json.load(open(p, encoding="utf-8"))
    if llm.FAKE or os.environ.get("DIRECTIONS_FAKE_LLM") == "1":
        res.setdefault("meta", {})["test_mode"] = True
    out = build_public(res)
    C.log("Public page:  " + out)
    op = os.path.join(C.PRIVATE, "opportunities.json")
    if os.path.exists(op):
        priv = build_private(res, json.load(open(op, encoding="utf-8")))
        if priv:
            C.log("Private file: " + priv)


TEMPLATE = r"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{{TITLE}}</title>
<meta name="description" content="{{DESC}}">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=IBM+Plex+Sans:wght@400;500;600;700&family=IBM+Plex+Mono:wght@400;500&display=swap">
<style>
/* VOICE: a research radar: every number is a count of documents, every claim links to its sources.
   IDEA: two lenses on one stack. Academia (papers, preprints) in cyan, industry (company posts, press, news) in copper.
   LAYOUT: 1240px column, KPI strip, ranked directions, gap map, layer tabs, rising lists, method, sources. */
:root{color-scheme:dark;--bg:#0A0D11;--p1:#10161C;--p2:#151D25;--ln:#22303B;--ink:#E8EEF2;--mu:#93A1AD;--ac:#3DD6C8;--in:#E8915A;--up:#62D394;--dn:#eb6263;
--fb:"IBM Plex Sans",system-ui,-apple-system,"Segoe UI",sans-serif;--fm:"IBM Plex Mono",ui-monospace,Menlo,monospace}
*{box-sizing:border-box;min-width:0}
html{scroll-behavior:smooth;scroll-padding-top:60px}
body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.6 var(--fb);overflow-x:clip;-webkit-font-smoothing:antialiased;font-variant-numeric:tabular-nums}
a{color:var(--ac)}
h1,h2,h3{margin:0;letter-spacing:-.015em;font-weight:600;text-wrap:balance}
h2{font-size:clamp(23px,2.8vw,32px);line-height:1.15}
h3{font-size:17px;line-height:1.3}
p{margin:0}
.wrap{max-width:1240px;margin:0 auto;padding:0 max(4vw,16px)}
.band{padding:clamp(36px,4.5vw,64px) 0;border-top:1px solid var(--ln)}
.lead{color:var(--mu);max-width:78ch;margin-top:10px}
.src{font-size:12.5px;line-height:1.5;color:var(--mu)}
.panel{background:var(--p1);border:1px solid var(--ln);border-radius:12px;padding:18px}
.ac{color:var(--ac)}.in{color:var(--in)}.up{color:var(--up)}.dn{color:var(--dn)}.mu{color:var(--mu)}
.mono{font-family:var(--fm)}
:focus-visible{outline:2px solid var(--ac);outline-offset:2px}
header.top{padding:40px 0 26px;background:radial-gradient(90% 130% at 85% 0%,#11202A 0%,var(--bg) 62%)}
.back{font-size:14px;color:var(--mu);text-decoration:none}.back:hover{color:var(--ink)}
.pill{display:inline-flex;flex-wrap:wrap;gap:8px;align-items:center;font-size:13px;color:#C9D3DB;border:1px solid var(--ln);border-radius:999px;padding:5px 12px;background:rgba(16,22,28,.7)}
.live{width:8px;height:8px;border-radius:50%;background:var(--up);box-shadow:0 0 0 3px rgba(98,211,148,.2)}
header h1{font-size:clamp(30px,4.6vw,50px);line-height:1.06;margin:14px 0 10px}
.test{margin-top:12px;border:1px solid var(--dn);color:var(--dn);border-radius:10px;padding:10px 14px;font-weight:600}
.kpis{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,170px),1fr));gap:10px;margin-top:22px}
.kpi{background:var(--p1);border:1px solid var(--ln);border-radius:12px;padding:14px 16px}
.kpi .v{font:500 28px/1.1 var(--fm)}
.kpi .l{font-size:13px;color:var(--mu);margin-top:6px;line-height:1.35}
nav.bar{position:sticky;top:0;z-index:20;background:rgba(10,13,17,.92);backdrop-filter:blur(10px);-webkit-backdrop-filter:blur(10px);border-bottom:1px solid var(--ln)}
nav.bar .wrap{display:flex;gap:2px;overflow-x:auto;scrollbar-width:none}
nav.bar a{flex:none;padding:13px 12px;color:var(--mu);text-decoration:none;font-weight:500;font-size:15px;border-bottom:2px solid transparent;white-space:nowrap}
nav.bar a:hover{color:var(--ink)}
.two{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,420px),1fr));gap:14px;margin-top:22px}
.lg{display:flex;gap:16px;flex-wrap:wrap;font-size:13px;color:var(--mu);margin-top:8px}
.lg i{display:inline-block;width:12px;height:3px;border-radius:2px;margin-right:6px;vertical-align:middle}
svg{display:block;width:100%;height:auto;overflow:visible}
svg text{font-family:var(--fb);fill:var(--mu);font-size:12px}
.grid line{stroke:var(--ln)}
/* top directions */
.tops{display:grid;gap:10px;margin-top:22px}
.dir{display:grid;grid-template-columns:44px minmax(0,1.6fr) minmax(0,1fr) 150px;gap:16px;align-items:center;background:var(--p1);border:1px solid var(--ln);border-radius:12px;padding:14px 16px}
.dir .rk{font:500 22px/1 var(--fm);color:var(--mu)}
.dir h3 a{color:inherit;text-decoration:none}.dir h3 a:hover{color:var(--ac)}
.tag{display:inline-block;font-size:12px;color:var(--mu);border:1px solid var(--ln);border-radius:999px;padding:1px 9px;margin-right:6px}
.why{color:#C9D3DB;font-size:14.5px;margin-top:4px}
.dv{display:grid;grid-template-columns:1fr 1fr;gap:0;font-size:12.5px}
.dv .bar{height:10px;border-radius:2px}
.dv .a{display:flex;justify-content:flex-end;border-right:1px solid var(--ln);padding-right:4px}
.dv .i{padding-left:4px}
.dv .n{display:flex;justify-content:space-between;margin-top:4px;color:var(--mu)}
.mom{font:500 13px/1.4 var(--fm)}
@media (max-width:820px){.dir{grid-template-columns:34px 1fr}.dir .dvw,.dir .spw{grid-column:2}.dir .spw{max-width:200px}}
/* heat */
.tw{border:1px solid var(--ln);border-radius:12px;overflow:hidden;background:var(--p1)}
.scroll{overflow-x:auto}
table{border-collapse:collapse;width:100%;font-size:14px}
th,td{text-align:left;padding:9px 12px;border-bottom:1px solid var(--ln);vertical-align:top}
th{font-size:12px;font-weight:600;color:var(--mu);text-transform:uppercase;letter-spacing:.05em;background:var(--p2)}
td.n,th.n{text-align:right;font-family:var(--fm);white-space:nowrap}
tr:last-child td{border-bottom:0}
.hc{border-radius:4px;padding:2px 6px;display:inline-block;min-width:54px;text-align:right}
/* layers */
.tabs{display:flex;flex-wrap:wrap;gap:6px;margin-top:20px}
.tabs button{font:inherit;font-size:14px;color:var(--mu);background:var(--p1);border:1px solid var(--ln);border-radius:999px;padding:6px 12px;cursor:pointer}
.tabs button[aria-selected=true]{color:var(--bg);background:var(--ac);border-color:var(--ac)}
.lbody{margin-top:16px;display:grid;gap:14px}
.lhead{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,300px),1fr));gap:14px}
.lhead .panel p{color:#C9D3DB;font-size:15px}
.watch{margin:8px 0 0;padding-left:18px;color:#C9D3DB;font-size:14.5px}
details{border-top:1px solid var(--ln);padding:6px 0}
details summary{cursor:pointer;color:var(--mu);font-size:13px}
.ex{list-style:none;margin:8px 0 0;padding:0;display:grid;gap:6px;font-size:13.5px}
.ex li{line-height:1.4}.ex .s{color:var(--mu);font-size:12px}
.pname{font-weight:600}.pnote{color:#C9D3DB;font-size:13.5px;margin-top:2px}
/* rising */
.rl{list-style:none;margin:12px 0 0;padding:0;display:grid;gap:6px}
.rl li{display:grid;grid-template-columns:1fr auto;gap:10px;font-size:14.5px;border-bottom:1px solid var(--ln);padding-bottom:6px}
#tip{position:fixed;z-index:50;pointer-events:none;background:#0E141A;border:1px solid var(--ln);border-radius:8px;padding:8px 10px;font-size:13px;max-width:300px;opacity:0;transition:opacity .1s;line-height:1.4}
footer{border-top:1px solid var(--ln);padding:26px 0 40px;color:var(--mu);font-size:13px}
footer .wrap{display:flex;flex-wrap:wrap;gap:8px 20px;justify-content:space-between}
@media (prefers-reduced-motion:reduce){*{transition:none!important}html{scroll-behavior:auto}}
</style>
</head>
<body>
<header class="top"><div class="wrap">
 <a class="back" href="../">← Silicon Atlas</a>
 <div style="margin-top:16px"><span class="pill"><span class="live" aria-hidden="true"></span>Directions · data as of {{ASOF}} · past {{DAYS}} days · refreshed weekly</span></div>
 <h1>What academia and industry are each trying to solve</h1>
 <p class="lead">{{LEAD}}</p>
 <div id="testbanner"></div>
 <div class="kpis" id="kpis"></div>
</div></header>
<nav class="bar" aria-label="Sections"><div class="wrap">
 <a href="#overview">Overview</a><a href="#top">Top directions</a><a href="#map">Gap map</a><a href="#heat">Heat by layer</a><a href="#layers">Layers</a><a href="#rising">Rising</a><a href="#method">Method</a><a href="#sources">Sources</a><a href="../" style="color:var(--ac)">Silicon Atlas →</a>
</div></nav>
<main>
<section class="band" id="overview" style="border-top:0"><div class="wrap">
 <h2>{{HEAD}}</h2>
 <div class="two">
  <div class="panel"><h3 class="ac">Academia</h3><p id="focA" style="margin-top:6px;color:#C9D3DB"></p></div>
  <div class="panel"><h3 class="in">Industry</h3><p id="focI" style="margin-top:6px;color:#C9D3DB"></p></div>
 </div>
 <div class="panel" style="margin-top:14px">
  <h3>Documents per month by side</h3>
  <div class="lg"><span><i style="background:var(--ac)"></i>Academia: papers and preprints</span><span><i style="background:var(--in)"></i>Industry: company posts, press and news</span></div>
  <div id="vol" style="margin-top:8px"></div>
  <p class="src" style="margin-top:6px">Relevant documents only. The latest month is partial.</p>
 </div>
</div></section>

<section class="band" id="top"><div class="wrap">
 <h2>Top directions</h2>
 <p class="lead">Problems picked for size, speed of growth, or a gap between the two sides. Bars compare document counts. Momentum is the change in each side's share of attention over the last <span id="rd"></span> days against the months before.</p>
 <div class="tops" id="tops"></div>
</div></section>

<section class="band" id="map"><div class="wrap">
 <h2>Gap map: research attention against industry attention</h2>
 <p class="lead">Each dot is a problem. Further right means a larger share of papers. Higher means a larger share of industry posts and news. Dot size is the total count. Dots far right and low are where research is ahead of industry. Dots high and left are where industry leads.</p>
 <div class="panel" style="margin-top:20px"><div id="scatter"></div>
  <div class="lg" id="qlg"></div></div>
</div></section>

<section class="band" id="heat"><div class="wrap">
 <h2>Heat by layer</h2>
 <p class="lead">Share of each side's documents in every layer of the stack, and how that share is moving.</p>
 <div class="tw scroll" style="margin-top:20px"><table><thead><tr><th>Layer</th><th class="n">Papers</th><th class="n">Share of papers</th><th class="n">Academia momentum</th><th class="n">Industry items</th><th class="n">Share of industry</th><th class="n">Industry momentum</th><th>12-month trend</th></tr></thead><tbody id="heatT"></tbody></table></div>
</div></section>

<section class="band" id="layers"><div class="wrap">
 <h2>Layers</h2>
 <p class="lead">Choose a layer to see its problems, what each side is doing about them, and the documents behind each count.</p>
 <div class="tabs" role="tablist" id="tabs"></div>
 <div class="lbody" id="lbody"></div>
</div></section>

<section class="band" id="rising"><div class="wrap">
 <h2>Rising fastest</h2>
 <p class="lead">Problems whose share of attention grew most in the last <span class="rd2"></span> days. Only problems with at least eight documents on that side are ranked.</p>
 <div class="two">
  <div class="panel"><h3 class="ac">In academia</h3><ul class="rl" id="riseA"></ul></div>
  <div class="panel"><h3 class="in">In industry</h3><ul class="rl" id="riseI"></ul></div>
 </div>
</div></section>

<section class="band" id="method"><div class="wrap">
 <h2>Method</h2>
 <div class="two">
  <div class="panel"><h3>What is counted</h3><p class="src" style="margin-top:6px;font-size:14px" id="m1"></p></div>
  <div class="panel"><h3>How problems are named</h3><p class="src" style="margin-top:6px;font-size:14px">Claude reads each document and states the problem it tries to solve, the approach and any quantified claim. Within each layer the free-text problems are merged into a fixed list of named problems, which stays stable from week to week so momentum compares like with like. All counts, shares and momentum figures are computed in code. The commentary is written by Claude from those numbers and is reviewed weekly.</p></div>
  <div class="panel"><h3>Limits</h3><p class="src" style="margin-top:6px;font-size:14px">Counts measure attention, not importance or quality. Company blogs and news over-represent firms that publish often. Many papers have company co-authors, so the academia side includes some industry research. Large corpora are sampled by month before analysis, and the sample size is stated above.</p></div>
 </div>
</div></section>

<section class="band" id="sources"><div class="wrap">
 <h2>Sources</h2>
 <p class="lead" id="srcLead"></p>
 <div class="tw scroll" style="margin-top:18px"><table><thead><tr><th>Source or venue</th><th class="n">Documents</th></tr></thead><tbody id="srcT"></tbody></table></div>
 <p class="src" style="margin-top:12px">Papers: <a href="https://arxiv.org/">arXiv</a> and <a href="https://openalex.org/">OpenAlex</a>. Industry: company engineering blogs and newsrooms, trade press (Semiconductor Engineering, IEEE Spectrum, The Next Platform, ServeTheHome, Chips and Cheese, SemiAnalysis) and Google News for company announcements. Every example in the Layers section links to its source.</p>
</div></section>
</main>
<footer><div class="wrap"><span>Part of <a href="../">Silicon Atlas</a> · <a href="../economics/">Chip Economics</a> · <a href="../companies/">Chip Companies by Country</a></span><span>Data as of {{ASOF}} · counts of public documents · not investment advice</span></div></footer>
<div id="tip" role="tooltip"></div>
<script id="data" type="application/json">{{DATA}}</script>
<script>
const D=JSON.parse(document.getElementById("data").textContent);
const M=D.meta,P=D.problems,L=D.layers,O=D.overview||{};
const $=s=>document.querySelector(s);
const esc=s=>String(s==null?"":s).replace(/[&<>"']/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
const fmt=n=>n==null?"–":Number(n).toLocaleString("en-US");
const sg=n=>n==null?"–":(n>0?"+":"")+n+"%";
const mc=n=>n>=15?"up":n<=-15?"dn":"mu";
const LN=Object.fromEntries(L.map(l=>[l.id,l.name]));
const tip=$("#tip");
function showTip(e,h){tip.innerHTML=h;tip.style.opacity=1;const r=tip.getBoundingClientRect();let x=e.clientX+14,y=e.clientY+14;if(x+r.width>innerWidth-8)x=e.clientX-r.width-14;if(y+r.height>innerHeight-8)y=e.clientY-r.height-14;tip.style.left=x+"px";tip.style.top=y+"px"}
function hideTip(){tip.style.opacity=0}
function bindTips(root){root.querySelectorAll("[data-tip]").forEach(el=>{el.addEventListener("mousemove",e=>showTip(e,el.dataset.tip));el.addEventListener("mouseleave",hideTip);el.addEventListener("focus",e=>{const r=el.getBoundingClientRect();showTip({clientX:r.right,clientY:r.top},el.dataset.tip)});el.addEventListener("blur",hideTip)})}
if(M.test_mode)$("#testbanner").innerHTML='<div class="test">Offline test build. The words are placeholders. Do not publish.</div>';
document.querySelectorAll("#rd,.rd2").forEach(e=>e.textContent=M.recent_days);

/* KPIs */
const named=P.filter(p=>!p.other);
const riseAll=named.filter(p=>p.academia+p.industry>=10).map(p=>({p,m:Math.max(p.a_mom??-999,p.i_mom??-999)})).filter(x=>x.m>-999).sort((a,b)=>b.m-a.m)[0];
const ch=M.channels||{};
const K=[[fmt(M.relevant),"documents mapped to a problem, from "+fmt(M.collected)+" collected"],
 [fmt(M.academia),"papers and preprints",'ac'],[fmt(M.industry),"company posts, press and news",'in'],
 [fmt(M.problems),"named problems across "+L.length+" layers"],
 [M.company_paper_pct==null?"–":M.company_paper_pct+"%","of papers with a company author"],
 [riseAll?sg(riseAll.m):"–",riseAll?"fastest riser: "+riseAll.p.name:"fastest riser",'up']];
$("#kpis").innerHTML=K.map(k=>`<div class="kpi"><div class="v ${k[2]||""}">${esc(k[0])}</div><div class="l">${esc(k[1])}</div></div>`).join("");
$("#focA").textContent=O.academia_focus||"";$("#focI").textContent=O.industry_focus||"";

/* line chart */
function lines(series,months,w,h,opts){opts=opts||{};const pad={l:opts.small?2:40,r:opts.small?2:10,t:opts.small?2:10,b:opts.small?2:24};
 const max=Math.max(1,...series.flatMap(s=>s.v));const X=i=>pad.l+(w-pad.l-pad.r)*(months.length<2?0:i/(months.length-1));const Y=v=>h-pad.b-(h-pad.t-pad.b)*v/max;
 let g="";if(!opts.small){for(let k=0;k<=4;k++){const v=max*k/4,y=Y(v);g+=`<g class="grid"><line x1="${pad.l}" x2="${w-pad.r}" y1="${y}" y2="${y}"/></g><text x="${pad.l-6}" y="${y+4}" text-anchor="end">${Math.round(v)}</text>`}
  months.forEach((m,i)=>{if(i%2===0||months.length<8)g+=`<text x="${X(i)}" y="${h-6}" text-anchor="middle">${m.slice(2).replace("-","/")}</text>`})}
 const paths=series.map(s=>`<path d="${s.v.map((v,i)=>(i?"L":"M")+X(i).toFixed(1)+","+Y(v).toFixed(1)).join("")}" fill="none" stroke="${s.c}" stroke-width="${opts.small?1.6:2.2}" stroke-linejoin="round"/>`).join("");
 let hits="";if(!opts.small)months.forEach((m,i)=>{hits+=`<rect x="${X(i)-(w-pad.l-pad.r)/months.length/2}" y="${pad.t}" width="${(w-pad.l-pad.r)/months.length}" height="${h-pad.t-pad.b}" fill="transparent" data-tip="<b>${m}</b><br>${series.map(s=>esc(s.n)+": "+fmt(s.v[i])).join("<br>")}"/>`});
 return `<svg viewBox="0 0 ${w} ${h}" role="img" aria-label="${esc(opts.label||"trend")}">${g}${paths}${hits}</svg>`}
const sa=M.months.map((_,i)=>L.reduce((s,l)=>s+l.series_a[i],0)),si=M.months.map((_,i)=>L.reduce((s,l)=>s+l.series_i[i],0));
$("#vol").innerHTML=lines([{n:"Academia",v:sa,c:"var(--ac)"},{n:"Industry",v:si,c:"var(--in)"}],M.months,900,240,{label:"Documents per month, academia and industry"});
bindTips($("#vol"));

/* top directions */
const byId=Object.fromEntries(P.map(p=>[p.pid,p]));
let tops=(O.top||[]).filter(t=>byId[t.pid]).map(t=>({p:byId[t.pid],why:t.why}));
if(!tops.length)tops=named.slice().sort((a,b)=>(b.academia+b.industry)-(a.academia+a.industry)).slice(0,10).map(p=>({p,why:p.desc}));
const tmax=Math.max(1,...tops.flatMap(t=>[t.p.academia,t.p.industry]));
$("#tops").innerHTML=tops.map((t,i)=>{const p=t.p;return `<div class="dir"><div class="rk">${String(i+1).padStart(2,"0")}</div>
<div><span class="tag">${esc(LN[p.layer])}</span><h3 style="margin-top:4px"><a href="#layers" data-layer="${p.layer}">${esc(p.name)}</a></h3><p class="why">${esc(t.why)}</p></div>
<div class="dvw"><div class="dv" role="img" aria-label="${p.academia} papers, ${p.industry} industry items"><div class="a"><div class="bar" style="width:${100*p.academia/tmax}%;background:var(--ac)"></div></div><div class="i"><div class="bar" style="width:${100*p.industry/tmax}%;background:var(--in)"></div></div></div>
<div class="dv"><div class="n" style="justify-content:flex-end;padding-right:4px"><span class="ac">${fmt(p.academia)} papers</span></div><div class="n" style="padding-left:4px"><span class="in">${fmt(p.industry)} industry</span></div></div>
<div class="mom" style="margin-top:4px"><span class="${mc(p.a_mom)}">A ${sg(p.a_mom)}</span> · <span class="${mc(p.i_mom)}">I ${sg(p.i_mom)}</span></div></div>
<div class="spw" data-tip="<b>${esc(p.name)}</b><br>Monthly papers (cyan) and industry items (copper)">${lines([{n:"Academia",v:p.series_a,c:"var(--ac)"},{n:"Industry",v:p.series_i,c:"var(--in)"}],M.months,150,44,{small:1,label:"Monthly trend"})}</div></div>`}).join("");
bindTips($("#tops"));

/* scatter */
const QC={both:"#C9D3DB",research:"var(--ac)",industry:"var(--in)",emerging:"var(--up)",niche:"#5B6B78"};
const QN={both:"Both sides active",research:"Research ahead",industry:"Industry-led",emerging:"Small but rising fast",niche:"Niche"};
(function(){const w=900,h=460,pad={l:54,r:16,t:14,b:44};const pts=named;const xm=Math.max(1,...pts.map(p=>p.a_share)),ym=Math.max(1,...pts.map(p=>p.i_share));
 const X=v=>pad.l+(w-pad.l-pad.r)*v/xm,Y=v=>h-pad.b-(h-pad.t-pad.b)*v/ym;const smax=Math.max(1,...pts.map(p=>p.academia+p.industry));
 let g="";for(let k=0;k<=4;k++){g+=`<g class="grid"><line x1="${X(xm*k/4)}" x2="${X(xm*k/4)}" y1="${pad.t}" y2="${h-pad.b}"/><line x1="${pad.l}" x2="${w-pad.r}" y1="${Y(ym*k/4)}" y2="${Y(ym*k/4)}"/></g><text x="${X(xm*k/4)}" y="${h-pad.b+18}" text-anchor="middle">${(xm*k/4).toFixed(1)}%</text><text x="${pad.l-8}" y="${Y(ym*k/4)+4}" text-anchor="end">${(ym*k/4).toFixed(1)}%</text>`}
 g+=`<text x="${(w+pad.l)/2}" y="${h-4}" text-anchor="middle">Share of all papers</text><text transform="translate(14,${(h-pad.b)/2}) rotate(-90)" text-anchor="middle">Share of all industry items</text>`;
 const dots=pts.slice().sort((a,b)=>(b.academia+b.industry)-(a.academia+a.industry)).map(p=>{const r=4+14*Math.sqrt((p.academia+p.industry)/smax);
  return `<circle cx="${X(p.a_share).toFixed(1)}" cy="${Y(p.i_share).toFixed(1)}" r="${r.toFixed(1)}" fill="${QC[p.quad]||"#888"}" fill-opacity=".55" stroke="${QC[p.quad]||"#888"}" tabindex="0" data-tip="<b>${esc(p.name)}</b><br>${esc(LN[p.layer])}<br>${fmt(p.academia)} papers (${p.a_share}%) · ${fmt(p.industry)} industry (${p.i_share}%)<br>Momentum A ${sg(p.a_mom)} · I ${sg(p.i_mom)}<br><i>${QN[p.quad]||""}</i>"/>`}).join("");
 const placed=[];const lab=pts.slice().sort((a,b)=>(b.academia+b.industry)-(a.academia+a.industry)).slice(0,14).map(p=>{const x=X(p.a_share),y=Y(p.i_share)-9,right=x>w*0.62,nm=p.name.length>34?p.name.slice(0,32)+"…":p.name,lw=nm.length*6.2,x0=right?x-8-lw:x+8;
  if(placed.some(q=>Math.abs(q.y-y)<14&&x0<q.x1&&x0+lw>q.x0))return "";placed.push({x0,x1:x0+lw,y});
  return `<text x="${right?x-8:x+8}" y="${y}" text-anchor="${right?"end":"start"}" style="fill:#C9D3DB;font-size:11.5px">${esc(nm)}</text>`}).join("");
 $("#scatter").innerHTML=`<svg viewBox="0 0 ${w} ${h}" role="img" aria-label="Scatter of problems by research and industry share">${g}${dots}${lab}</svg>`;
 $("#qlg").innerHTML=Object.keys(QN).map(k=>`<span><i style="background:${QC[k]};height:10px;width:10px;border-radius:50%"></i>${QN[k]}</span>`).join("");bindTips($("#scatter"))})();

/* heat table */
const hmA=Math.max(1,...L.map(l=>l.a_share)),hmI=Math.max(1,...L.map(l=>l.i_share));
const cell=(v,m,c)=>`<span class="hc" style="background:color-mix(in srgb, ${c} ${Math.round(8+60*v/m)}%, transparent)">${v}%</span>`;
$("#heatT").innerHTML=L.map(l=>`<tr><td style="min-width:210px"><a href="#layers" data-layer="${l.id}" style="color:inherit">${esc(l.name)}</a></td><td class="n">${fmt(l.academia)}</td><td class="n">${cell(l.a_share,hmA,"var(--ac)")}</td><td class="n ${mc(l.a_mom)}">${sg(l.a_mom)}</td><td class="n">${fmt(l.industry)}</td><td class="n">${cell(l.i_share,hmI,"var(--in)")}</td><td class="n ${mc(l.i_mom)}">${sg(l.i_mom)}</td><td style="width:150px">${lines([{n:"A",v:l.series_a,c:"var(--ac)"},{n:"I",v:l.series_i,c:"var(--in)"}],M.months,140,30,{small:1})}</td></tr>`).join("");

/* layers */
function ex(list){return list.map(e=>`<li><a href="${esc(e.u)}" rel="noopener">${esc(e.t)}</a><div class="s">${esc(e.src)} · ${esc(e.d)}${e.ap?" · "+esc(e.ap):""}${e.cl?" · "+esc(e.cl):""}</div></li>`).join("")}
function showLayer(id){document.querySelectorAll("#tabs button").forEach(b=>b.setAttribute("aria-selected",b.dataset.id===id));
 const l=L.find(x=>x.id===id),b=l.brief||{},ps=P.filter(p=>p.layer===id).sort((a,c)=>a.other-c.other||(c.academia+c.industry)-(a.academia+a.industry));
 $("#lbody").innerHTML=`<div class="panel"><p class="mu" style="font-size:14px">${esc(l.desc)}</p><h3 style="margin-top:6px;font-size:20px">${esc(b.headline||l.name)}</h3>
 <div class="kpis" style="margin-top:12px"><div class="kpi"><div class="v ac">${fmt(l.academia)}</div><div class="l">papers · ${l.a_share}% of all</div></div><div class="kpi"><div class="v in">${fmt(l.industry)}</div><div class="l">industry items · ${l.i_share}% of all</div></div><div class="kpi"><div class="v ${mc(l.a_mom)}">${sg(l.a_mom)}</div><div class="l">academia momentum</div></div><div class="kpi"><div class="v ${mc(l.i_mom)}">${sg(l.i_mom)}</div><div class="l">industry momentum</div></div></div>
 <div style="margin-top:12px">${lines([{n:"Academia",v:l.series_a,c:"var(--ac)"},{n:"Industry",v:l.series_i,c:"var(--in)"}],M.months,900,180,{label:l.name+" per month"})}</div></div>
 <div class="lhead"><div class="panel"><h3 class="ac">Academia</h3><p style="margin-top:6px">${esc(b.academia||"")}</p></div><div class="panel"><h3 class="in">Industry</h3><p style="margin-top:6px">${esc(b.industry||"")}</p></div><div class="panel"><h3>Gap and what to watch</h3><p style="margin-top:6px">${esc(b.gap||"")}</p><ul class="watch">${(b.watch||[]).map(w=>"<li>"+esc(w)+"</li>").join("")}</ul></div></div>
 <div class="tw scroll"><table><thead><tr><th>Problem</th><th class="n">Papers</th><th class="n">Industry</th><th class="n">A mom.</th><th class="n">I mom.</th><th class="n">Company-authored papers</th><th>Most active</th></tr></thead><tbody>${ps.map(p=>`<tr><td style="min-width:280px"><div class="pname">${esc(p.name)}</div><div class="pnote">${esc(p.note||p.desc)}</div>
 ${p.approaches.length?`<div class="src" style="margin-top:4px">Approaches: ${esc(p.approaches.slice(0,5).join(" · "))}</div>`:""}
 <details><summary>Documents behind this count</summary>${p.examples.academia.length?`<div class="src ac" style="margin-top:6px">Papers</div><ul class="ex">${ex(p.examples.academia)}</ul>`:""}${p.examples.industry.length?`<div class="src in" style="margin-top:8px">Industry</div><ul class="ex">${ex(p.examples.industry)}</ul>`:""}</details></td>
 <td class="n ac">${fmt(p.academia)}</td><td class="n in">${fmt(p.industry)}</td><td class="n ${mc(p.a_mom)}">${sg(p.a_mom)}</td><td class="n ${mc(p.i_mom)}">${sg(p.i_mom)}</td><td class="n">${p.company_paper_pct==null?"–":p.company_paper_pct+"%"}</td><td style="font-size:13px;color:var(--mu);min-width:160px">${esc(p.top_orgs.slice(0,4).join(" · "))}</td></tr>`).join("")}</tbody></table></div>`;
 bindTips($("#lbody"))}
$("#tabs").innerHTML=L.map(l=>`<button role="tab" data-id="${l.id}" aria-selected="false">${esc(l.name)}</button>`).join("");
$("#tabs").addEventListener("click",e=>{const b=e.target.closest("button");if(b)showLayer(b.dataset.id)});
document.addEventListener("click",e=>{const a=e.target.closest("a[data-layer]");if(a)showLayer(a.dataset.layer)});
const firstL=L.slice().sort((a,b)=>(b.academia+b.industry)-(a.academia+a.industry))[0];if(firstL)showLayer(firstL.id);

/* rising */
function rise(k,n,el){const r=named.filter(p=>p[n]>=8).sort((a,b)=>b[k]-a[k]).slice(0,10);
 $(el).innerHTML=r.length?r.map(p=>`<li><span>${esc(p.name)} <span class="mu" style="font-size:12.5px">· ${esc(LN[p.layer])}</span></span><span class="mom ${mc(p[k])}">${sg(p[k])}</span></li>`).join(""):'<li class="mu">Not enough documents yet.</li>'}
rise("a_mom","academia","#riseA");rise("i_mom","industry","#riseI");

/* method + sources */
const chn={preprint:"preprints",paper:"published papers",company:"company blog and newsroom posts",press:"trade-press articles",news:"news items"};
$("#m1").textContent=`Documents published from ${M.window_from} to ${M.as_of}. ${fmt(M.collected)} were collected and ${fmt(M.analysed)} analysed. ${fmt(M.relevant)} were about a chip or AI-infrastructure problem: `+Object.entries(ch).map(([k,v])=>fmt(v)+" "+(chn[k]||k)).join(", ")+". Academia means papers and preprints. Industry means company posts, trade press and news.";
$("#srcLead").textContent=`${fmt(M.sources)} sources and venues contributed. The 25 largest are listed.`;
$("#srcT").innerHTML=(M.top_sources||[]).map(([s,n])=>`<tr><td>${esc(s)}</td><td class="n">${fmt(n)}</td></tr>`).join("");
</script>
</body>
</html>
"""

if __name__ == "__main__":
    main()

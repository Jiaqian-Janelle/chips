#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Build a self-contained robotics-companies landscape page (index.html).
Grouped by category; within each category ranked by revenue (or valuation/funding
for pre-revenue players, clearly labelled). Data as of Dec 2026."""
import json, html

ASOF = "December 2026"

# cat order + labels
CATS = [
 ("industrial", "Industrial robot arms", "Articulated / SCARA / delta arms for factories. Ranked by robotics-segment revenue."),
 ("humanoid",   "Humanoid robots",       "General-purpose bipedal/dexterous robots. Mostly pre-revenue \u2014 ranked by valuation (or latest funding)."),
 ("brain",      "Robot AI / foundation models", "The \u201crobot brain\u201d software layer (VLA / world / perception models). Ranked by valuation."),
 ("warehouse",  "Warehouse & logistics (AMR)", "Fulfilment/automation systems & mobile robots. Ranked by revenue."),
 ("surgical",   "Surgical & medical",    "Robotic surgery / orthopedics. Ranked by robotics revenue (or installed base)."),
 ("consumer",   "Consumer & home",       "Cleaning robots (vacuum/mop/lawn/pool). Ranked by revenue, with global share."),
 ("drone",      "Drones & aerial",       "Aerial robotics / autonomous flight. Ranked by revenue (mostly estimated)."),
 ("field",      "Agriculture & field",   "Autonomous tractors, field & inspection robots. Ranked by relevant revenue."),
]

# conf: hi (reported) / med (approx) / est (estimate)
# basis: revenue | valuation | funding | est
# sitekind (optional): "news" when `site` is news coverage, not an official page; absent = official
C = [
 # ================= INDUSTRIAL =================
 dict(cat="industrial", n="FANUC", hq="Oshino, Japan", founded=1972, sort=2400,
   rev="~$2.4B robot div (FY2025) \u00b7 co. ~$5.7B", basis="revenue", conf="hi",
   prod="CR/CRX cobots, M/R-series arms, CNC, ROBODRILL", share="~8\u201311% global industrial",
   site="https://www.fanuc.co.jp/en/", demo="https://www.youtube.com/watch?v=i02bOZOVJH4", paper="https://www.fanuc.co.jp/en/product/catalog/pdf/robot/RCRALL(E)-08.pdf",
   note="World's largest industrial-robot maker; robot div = 44% of sales."),
 dict(cat="industrial", n="ABB Robotics", hq="Zurich, Switzerland", founded=1988, sort=2300,
   rev="~$2.3B robotics & discrete auto (2025)", basis="revenue", conf="hi",
   prod="IRB arms, GoFa/SWIFTI cobots, OmniCore, AMRs", share="~13\u201321% global (leader)",
   site="https://new.abb.com/products/robotics", demo="https://www.youtube.com/watch?v=ZrLe4LpUKb0", paper="https://global.abb/group/en/investors",
   note="Agreed Oct 2025 to sell robotics division to SoftBank for ~$5.4B."),
 dict(cat="industrial", n="Yaskawa (Motoman)", hq="Kitakyushu, Japan", founded=1915, sort=1600,
   rev="~$1.6B robotics seg (est) \u00b7 co. ~$4B", basis="est", conf="med",
   prod="Motoman arms, HC cobots, motion control/servo", share="~5\u20138% global",
   site="https://www.yaskawa-global.com/", demo="https://www.youtube.com/watch?v=Bwjq8p1QaQ4", paper="https://knowledge.motoman.com/hc/en-us/article_attachments/33290029554706",
   note="Three segments: motion control, robotics, systems engineering."),
 dict(cat="industrial", n="KUKA", hq="Augsburg, Germany", founded=1898, sort=1200,
   rev="~\u20ac1.0B (~$1.2B) robotics (2025)", basis="revenue", conf="hi",
   prod="KR arms, LBR iiwa cobot, KMR mobile", share="~9% global",
   site="https://www.kuka.com/", demo="https://www.youtube.com/watch?v=DUrKvPSOL8U", paper="https://www.kuka.com/online-catalog",
   note="Owned by China's Midea Group since 2016."),
 dict(cat="industrial", n="Kawasaki Robotics", hq="Kobe, Japan", founded=1969, sort=2200,
   rev="~$2.2B robotics (approx)", basis="est", conf="med",
   prod="RS/BX arms, duAro dual-arm cobot, Bisol humanoid R&D", share="~8\u20139% global",
   site="https://kawasakirobotics.com/", demo="https://www.youtube.com/watch?v=NKo5uCWZM8U", paper="https://kawasakirobotics.com/uploads/sites/2/2026/03/Kawasaki-Robotics-Report-2025_en.pdf",
   note="Also developing hydrogen-powered quadruped/humanoid concepts."),
 dict(cat="industrial", n="Universal Robots (Teradyne)", hq="Odense, Denmark", founded=2005, sort=900,
   rev="~$0.9B cobots (2025)", basis="est", conf="med",
   prod="UR3/5/10/20/30 collaborative arms", share="cobot market leader (~40%+)",
   site="https://www.universal-robots.com/", demo="https://video.universal-robots.com/automatica-ur20-announcement", paper="https://www.universal-robots.com/articles/ur/safety/safety-paper-the-standard-we-set/",
   note="The cobot pioneer; a Teradyne Robotics company."),
 dict(cat="industrial", n="EPSON Robots", hq="Suwa, Japan", founded=1942, sort=1800,
   rev="~$1.8B (robotics est)", basis="est", conf="est",
   prod="SCARA (world's top SCARA share), 6-axis arms", share="SCARA leader",
   site="https://www.epson.com/robots", demo="https://www.youtube.com/watch?v=FF8YPnaVEL4", paper="https://files.support.epson.com/far/docs/epson_robots_product_specifications_catalog.pdf",
   note="Dominant in precision SCARA for electronics assembly."),
 dict(cat="industrial", n="St\u00e4ubli Robotics", hq="Pf\u00e4ffikon, Switzerland", founded=1892, sort=1300,
   rev="~$1.3B (approx)", basis="est", conf="est",
   prod="TX/TS arms, cleanroom & medical robots, AMRs", share="niche high-precision",
   site="https://www.staubli.com/global/en/robotics.html", demo="https://www.youtube.com/watch?v=MD96ZnbwSh0", paper="https://www.staubli.com/content/dam/robotics/products/robots/tx2/TX2-robot-range-product-leaflet-EN.pdf",
   note="Premium precision robots; pharma/semiconductor focus."),
 dict(cat="industrial", n="DENSO Robotics", hq="Kariya, Japan", founded=1949, sort=1100,
   rev="~$1.1B (approx)", basis="est", conf="est",
   prod="VS/VP/COBOTTA 6-axis & SCARA", share="electronics/automotive",
   site="https://www.densorobotics.com/", demo="https://www.youtube.com/watch?v=hMNivNp5i3E", paper="https://www.denso.com/global/en/investors/",
   note="Grew out of Toyota-group automotive manufacturing."),
 dict(cat="industrial", n="Comau", hq="Turin, Italy", founded=1973, sort=1000,
   rev="~$1.0B (approx)", basis="est", conf="est",
   prod="NJ arms, Racer cobots, wearable exoskeletons", share="automotive body-in-white",
   site="https://www.comau.com/", demo="https://www.youtube.com/watch?v=wJiX_PbQ3wQ", paper="https://www.comau.com/wp-content/uploads/2025/07/Comau_Robotics_CompactCatalogue2025_EN.pdf",
   note="Automotive automation heritage (ex-Fiat/Stellantis)."),

 # ================= HUMANOID =================
 dict(cat="humanoid", n="Figure AI", hq="San Jose, CA, USA", founded=2022, sort=39000,
   rev="Valuation ~$39B \u00b7 raised ~$2.6B", basis="valuation", conf="hi",
   prod="Figure 02 / 03 humanoid, Helix VLA model", share="most valuable pure-play",
   site="https://www.figure.ai/", demo="https://www.figure.ai/news/helix", paper="https://figure.ai/news/helix-02",
   note="Series C $1B+ (Sep 2025) led by Nvidia; BMW pilot. CEO Brett Adcock."),
 dict(cat="humanoid", n="1X Technologies", hq="Moss, Norway / USA", founded=2014, sort=10000,
   rev="Valuation ~$10B \u00b7 raised ~$500M+", basis="valuation", conf="hi",
   prod="NEO home humanoid ($20k / $499-mo)", share="leading B2C humanoid",
   site="https://www.1x.tech/", demo="https://www.1x.tech/neo", paper="https://www.1x.tech/1x-world-model.pdf",
   note="OpenAI/Tiger/Samsung-backed; NEO production in California."),
 dict(cat="humanoid", n="NEURA Robotics", hq="Metzingen, Germany", founded=2019, sort=7000,
   rev="Valuation ~$7B \u00b7 raised ~$1.6B", basis="valuation", conf="hi",
   prod="4NE-1 humanoid, MiPA cognitive robots", share="European humanoid leader",
   site="https://neura-robotics.com/", demo="https://www.youtube.com/watch?v=EaRZLODHhng", paper="https://neura-robotics.com/products/4ne1/",
   note="Series C (Jun 2026) up to $1.4B, milestone-based."),
 dict(cat="humanoid", n="AgiBot (Zhiyuan)", hq="Shanghai, China", founded=2023, sort=6000,
   rev="Proposed IPO val ~$5.1\u20136.4B", basis="valuation", conf="med",
   prod="Yuanzheng / Lingxi humanoids, GO-1 model", share="China volume leader (10k+ units)",
   site="https://www.agibot.com/", demo="https://agibot-world.com/", paper="https://arxiv.org/abs/2503.06669",
   note="Co-founded by ex-Huawei 'Genius Youth' Peng Zhihui; HK IPO prep."),
 dict(cat="humanoid", n="Apptronik", hq="Austin, TX, USA", founded=2016, sort=5500,
   rev="Valuation ~$5.5B \u00b7 raised ~$1B", basis="valuation", conf="hi",
   prod="Apollo humanoid", share="Western commercial pilots",
   site="https://apptronik.com/", demo="https://apptronik.com/apollo/apollo-2", paper="https://apptronik.com/news-collection/apptronik-unveils-apollo",
   note="$520M Series A ext (Feb 2026); Google DeepMind partner; GXO/Mercedes."),
 dict(cat="humanoid", n="Sharpa Robotics", hq="Singapore / Shanghai", founded=2024, sort=3300,
   rev="Valuation ~$3.3B \u00b7 raised ~$618M", basis="valuation", conf="hi",
   prod="SharpaWave 22-DoF tactile hand, North humanoid, CraftNet VTLA", share="best-in-class dexterous hand",
   site="https://www.sharpa.com/", demo="https://www.youtube.com/watch?v=GcTUlOHvdOs", paper="https://arxiv.org/pdf/2609.07002",
   note="Founded by Hesai's leadership; NVIDIA Isaac GR00T hand partner. Alibaba/Tencent-backed."),
 dict(cat="humanoid", n="Agility Robotics", hq="Salem, OR, USA", founded=2015, sort=2120,
   rev="Valuation ~$2.1B \u00b7 raised ~$680M", basis="valuation", conf="hi",
   prod="Digit bipedal warehouse robot", share="first commercial deployment",
   site="https://www.agilityrobotics.com/", demo="https://www.agilityrobotics.com/videos/the-next-generation-of-digit-enabling-humans-to-be-more-human", paper="https://www.agilityrobotics.com/resources/spec-sheet",
   note="Digit deployed at Amazon/GXO; RoboFab Salem (10k/yr capacity)."),
 dict(cat="humanoid", n="Unitree", hq="Hangzhou, China", founded=2016, sort=5200,
   rev="IPO-bound (Shanghai) \u00b7 profitable", basis="est", conf="med",
   prod="G1 ($16k), R1, H1/H2 humanoids; Go2 quadruped", share="price & units-shipped leader",
   site="https://www.unitree.com/", demo="https://www.unitree.com/g1", paper="https://github.com/unitreerobotics/unifolm-world-model-action",
   note="Cheapest mass-market humanoids; Shanghai IPO cleared 2026."),
 dict(cat="humanoid", n="UBTech", hq="Shenzhen, China", founded=2012, sort=3000,
   rev="HK-listed (9880.HK)", basis="est", conf="med",
   prod="Walker S2/S3 industrial humanoid, education robots", share="China industrial pilots",
   site="https://www.ubtrobot.com/", demo="https://www.ubtrobot.com/en/humanoid/products/WalkerS2", paper="https://arxiv.org/pdf/2601.21199",
   note="First humanoid pure-play listed in HK; auto-factory pilots."),
 dict(cat="humanoid", n="Tesla (Optimus)", hq="Austin, TX, USA", founded=2021, sort=4000,
   rev="Part of Tesla (no standalone val)", basis="est", conf="med",
   prod="Optimus Gen 2/3 humanoid", share="largest production ambition (1M/yr)",
   site="https://www.tesla.com/we-robot", demo="https://www.youtube.com/watch?v=cpraXaw7dyc", paper="https://www.tesla.com/AI",
   note="Shares Tesla's FSD/Dojo AI stack; targeting mass production 2026."),
 dict(cat="humanoid", n="Boston Dynamics", hq="Waltham, MA, USA", founded=1992, sort=2500,
   rev="Hyundai-owned (no standalone val)", basis="est", conf="med",
   prod="Atlas (electric) humanoid, Spot, Stretch", share="30+ yrs, most experienced",
   site="https://bostondynamics.com/", demo="https://bostondynamics.com/atlas/", paper="https://bostondynamics.com/blog/large-behavior-models-atlas-find-new-footing/",
   note="Owned by Hyundai Motor Group; new all-electric Atlas."),
 dict(cat="humanoid", n="Fourier", hq="Shanghai, China", founded=2015, sort=1500,
   rev="VC-funded (China)", basis="est", conf="est",
   prod="GR-1 / GR-2 humanoid, rehab robotics", share="healthcare + humanoid",
   site="https://www.fftai.com/", demo="https://www.youtube.com/watch?v=3SeC4HII1t0", paper="https://www.fftai.com/pdf/en/gr2.pdf",
   note="Rehabilitation-robotics roots; open-source GR humanoid data."),
 dict(cat="humanoid", n="Sanctuary AI", hq="Vancouver, Canada", founded=2018, sort=1000,
   rev="Raised ~$140M+", basis="funding", conf="med",
   prod="Phoenix humanoid, Carbon control system", share="dexterous teleop+autonomy",
   site="https://www.sanctuary.ai/", demo="https://www.youtube.com/watch?v=X16Ht1ERjHk", paper="https://sanctuary.ai/news/sanctuary-ai-demonstrates-in-hand-manipulation-capabilities-for-improved-general-purpose-robot-dexterity",
   note="Focus on human-like hands and cognitive control."),

 # ================= BRAIN / FOUNDATION MODELS =================
 dict(cat="brain", n="Physical Intelligence (\u03c00)", hq="San Francisco, CA, USA", founded=2024, sort=2400,
   rev="Valuation ~$2.4B \u00b7 raised ~$400M+", basis="valuation", conf="hi",
   prod="\u03c00 / \u03c00.5 cross-embodiment VLA foundation models", share="leading robot-brain software",
   site="https://www.physicalintelligence.company/", demo="https://www.physicalintelligence.company/blog/pi0", paper="https://arxiv.org/abs/2410.24164",
   note="Hardware-agnostic policies; ex-Google/Stanford founders."),
 dict(cat="brain", n="Skild AI", hq="Pittsburgh, PA, USA", founded=2023, sort=1500,
   rev="Valuation ~$1.5B \u00b7 raised ~$300M+", basis="valuation", conf="med",
   prod="Skild Brain general robot foundation model", share="embodiment-agnostic brain",
   site="https://www.skild.ai/", demo="https://www.youtube.com/watch?v=lC1M_Zaje9o", paper="https://www.skild.ai/blogs/omni-bodied",
   note="CMU spin-out; SoftBank/Samsung/Nvidia-backed."),
 dict(cat="brain", n="Genesis AI", hq="Palo Alto, CA, USA", founded=2024, sort=1050,
   rev="Raised $105M seed", basis="funding", conf="hi",
   prod="Genesis physics engine, GENE-26.5 manipulation model, synthetic data", share="sim+data for robot FMs",
   site="https://genesis-embodied-ai.github.io/", demo="https://www.youtube.com/watch?v=6K_bGH54ltI", paper="https://genesis-embodied-ai.github.io/",
   note="$105M seed (Eclipse/Khosla); proprietary physics engine for synthetic data."),
 dict(cat="brain", n="Perceptron", hq="Bellevue, WA, USA", founded=2026, sort=22,
   rev="Raised ~$22.5M (Bessemer)", basis="funding", conf="med",
   prod="Isaac 0.5 open-weight physical-perception vision model", share="factory-floor vision",
   site="https://www.perceptron.inc/", demo="https://www.perceptron.inc/blog/introducing-isaac-0-5", paper="https://huggingface.co/PerceptronAI/Isaac-0.5",
   note="Ex-Meta FAIR founders; open-weight vision foundation models for industrial robots."),
 dict(cat="brain", n="NVIDIA (Isaac / GR00T)", hq="Santa Clara, CA, USA", founded=1993, sort=99999,
   rev="Platform (co. rev >$100B)", basis="est", conf="hi",
   prod="Isaac Sim/Lab, Jetson Thor, GR00T humanoid foundation model, Cosmos world model", share="de-facto robot dev platform",
   site="https://developer.nvidia.com/isaac", demo="https://www.youtube.com/watch?v=m1CH-mgpdYg", paper="https://arxiv.org/abs/2503.14734",
   note="The '3-computer' robotics stack powering most of the above."),

 # ================= WAREHOUSE / AMR =================
 dict(cat="warehouse", n="Symbotic", hq="Wilmington, MA, USA", founded=2007, sort=2247,
   rev="$2.25B revenue (FY2025, +26%)", basis="revenue", conf="hi",
   prod="AI-enabled pallet/case robotics, SymBot, storage structures", share="largest pure-play (Nasdaq: SYM)",
   site="https://www.symbotic.com/", demo="https://www.symbotic.com/symbotic-system/how-it-works", paper="https://ir.symbotic.com/",
   note="Walmart's key automation partner; acquired Walmart Advanced Systems & Robotics."),
 dict(cat="warehouse", n="Amazon Robotics", hq="North Reading, MA, USA", founded=2012, sort=2000,
   rev="Internal (1M+ robots deployed)", basis="est", conf="med",
   prod="Proteus AMR, Sparrow/Cardinal arms, Hercules, Sequoia, DeepFleet AI", share="largest operator by fleet",
   site="https://www.aboutamazon.com/news/operations", demo="https://aboutamazon.com/news/operations/amazon-introduces-new-robotics-solutions", paper="https://arxiv.org/pdf/2508.08574",
   note="World's largest mobile-robot fleet; not separately monetized (ex-Kiva)."),
 dict(cat="warehouse", n="Geek+", hq="Beijing, China", founded=2015, sort=700,
   rev="~$0.7B+ (est)", basis="est", conf="med",
   prod="Goods-to-person AMRs, sortation, forklift AMRs", share="global AMR volume leader",
   site="https://www.geekplus.com/", demo="https://www.youtube.com/watch?v=Gyf7zLQ-pRs", paper="https://www.geekplus.com/resources/product-brochures/pickingflyer-1",
   note="One of the largest AMR vendors by units shipped; HK IPO 2025."),
 dict(cat="warehouse", n="Exotec", hq="Lille, France", founded=2015, sort=500,
   rev="~$0.5B (est)", basis="est", conf="med",
   prod="Skypod 3D storage robots", share="European warehouse unicorn",
   site="https://www.exotec.com/", demo="https://www.youtube.com/watch?v=IRwyOPO6KR4", paper="https://www.exotec.com/app/uploads/2025/06/Exotec-EN-Innovate-in-warehouses-OK.pdf",
   note="Dense 3D goods-to-person; first French industrial-tech unicorn."),
 dict(cat="warehouse", n="Locus Robotics", hq="Wilmington, MA, USA", founded=2014, sort=400,
   rev="~$0.4B (est)", basis="est", conf="med",
   prod="LocusBots (collaborative picking AMRs)", share="2B+ units picked milestone",
   site="https://locusrobotics.com/", demo="https://www.youtube.com/watch?v=MDKPRkcknRA", paper="https://locusrobotics.com/resources/whitepaper/qks-r2g-physical-ai",
   note="Collaborative picking; RaaS (robots-as-a-service) model."),
 dict(cat="warehouse", n="GreyOrange", hq="Atlanta, USA / India", founded=2011, sort=300,
   rev="~$0.3B (est)", basis="est", conf="est",
   prod="GreyMatter software, Ranger AMRs", share="fulfilment orchestration",
   site="https://www.greyorange.com/", demo="https://www.youtube.com/watch?v=Y37hrJ_g-ho", paper="https://www.greyorange.com/wp-content/uploads/2024/07/Mutiagent-Orchestration-Explained.pdf",
   note="Software-led multi-agent orchestration + AMRs."),

 # ================= SURGICAL =================
 dict(cat="surgical", n="Intuitive Surgical", hq="Sunnyvale, CA, USA", founded=1995, sort=10100,
   rev="$10.1B revenue (2025, +21%)", basis="revenue", conf="hi",
   prod="da Vinci 5 surgical system, Ion lung biopsy", share="multi-specialty robotic-surgery leader",
   site="https://www.intuitive.com/", demo="https://www.intuitive.com/en-us/products-and-services/da-vinci/5", paper="https://www.intuitive.com/en-us/-/media/ISI/Intuitive/Pdf/maturing-clinical-evidence-outcomes-summary.pdf",
   note="~11,100 da Vinci systems installed; 3.1M+ procedures in 2025."),
 dict(cat="surgical", n="Stryker (Mako)", hq="Portage, MI, USA", founded=1941, sort=3000,
   rev="Mako within ~$23B co. revenue", basis="est", conf="med",
   prod="Mako 4 SmartRobotics (knee/hip/spine/shoulder)", share="orthopedic robotics leader (3,000+ installed)",
   site="https://www.stryker.com/", demo="https://www.stryker.com/us/en/joint-replacement/systems/mako-robotic-arm-assisted-surgery.html", paper="https://www.stryker.com/content/dam/commercial/usa/joint-replacement/met/JR-MTKA-BROC-2755300-EN_US.pdf",
   note="Mako now a recurring-revenue engine driving implant pull-through."),
 dict(cat="surgical", n="Medtronic (Hugo)", hq="Dublin, Ireland", founded=1949, sort=2000,
   rev="Hugo within ~$33B co. revenue", basis="est", conf="med",
   prod="Hugo RAS soft-tissue surgical robot", share="challenger to da Vinci",
   site="https://www.medtronic.com/", demo="https://www.medtronic.com/en-us/healthcare-professionals/specialties/surgical-robotics/hugo-robotic-assisted-surgery/products-and-system.html", paper="https://www.medtronic.com/en-us/healthcare-professionals/specialties/surgical-robotics/hugo-robotic-assisted-surgery/clinical-evidence.html",
   note="Expanding Hugo indications; key multi-specialty challenger."),
 dict(cat="surgical", n="Zimmer Biomet (ROSA)", hq="Warsaw, IN, USA", founded=1927, sort=1000,
   rev="ROSA within ~$8B co. revenue", basis="est", conf="med",
   prod="ROSA knee/hip/brain/spine robotics", share="orthopedic challenger",
   site="https://www.zimmerbiomet.com/", demo="https://www.zimmerbiomet.com/en/products-and-solutions/zb-edge/robotics.html", paper="https://www.zimmerbiomet.com/content/dam/zb-corporate/en/products/specialties/knee/rosa-knee/5324.1-GLBL-en%20ROSA%20Knee%20with%20OptimiZe%20Product%20Brochure-digital.pdf",
   note="ROSA robotics + Rosa Partnership placement model."),

 # ================= CONSUMER =================
 dict(cat="consumer", n="Roborock", hq="Beijing, China", founded=2014, sort=2800,
   rev="~$2.8B revenue (2025, +56%)", basis="revenue", conf="hi",
   prod="S/Qrevo/Saros vacuums, Saros Z70 arm vacuum", share="~21.7% global #1 (vacuum)",
   site="https://global.roborock.com/", demo="https://us.roborock.com/pages/roborock-saros-z70", paper="https://gl-files.roborock.com/product/center/images/Roborock%20Saros%2020%20FCC%20User%20Manual.41593654.pdf",
   note="#1 global vacuum by volume & revenue 2024\u20132025; 56% from overseas."),
 dict(cat="consumer", n="Ecovacs", hq="Suzhou, China", founded=1998, sort=2000,
   rev="~$2B+ (net profit ~2x in 2025)", basis="est", conf="med",
   prod="Deebot vacuums, Goat lawn robots, Winbot windows", share="~14.1% global #2",
   site="https://www.ecovacs.com/global", demo="https://www.youtube.com/watch?v=epJ-dknfY-0", paper="https://help.ecovacs.com/global/support/instruction-manual",
   note="Broad home-robot ecosystem (vacuum/lawn/window/pool)."),
 dict(cat="consumer", n="Dreame", hq="Suzhou, China", founded=2017, sort=1900,
   rev="~$1.9B+ (est)", basis="est", conf="med",
   prod="Vacuums, lawn/pool robots; #1 in Europe", share="~12.4% global; Q1'26 global #1",
   site="https://www.dreametech.com/", demo="https://www.youtube.com/watch?v=BhcecKIUqcA", paper="https://global.dreametech.com/pages/user-manuals-and-faqs",
   note="Fastest riser; took global #1 (vol+rev) in Q1 2026 per IDC."),
 dict(cat="consumer", n="Xiaomi", hq="Beijing, China", founded=2010, sort=1200,
   rev="Robots within ~$50B co. revenue", basis="est", conf="med",
   prod="Mijia / Roidmi vacuums", share="~10% global #4",
   site="https://www.mi.com/global/", demo="https://www.mi.com/global/product/xiaomi-robot-vacuum-6-pro/", paper="https://www.mi.com/global/product/xiaomi-robot-vacuum-6-pro/specs/",
   note="Value-for-money ecosystem play within the Xiaomi smart-home platform."),
 dict(cat="consumer", n="Narwal", hq="Shenzhen, China", founded=2016, sort=900,
   rev="~$0.9B (est)", basis="est", conf="est",
   prod="Freo mop-vacuum robots", share="~7.5% global #5",
   site="https://www.narwal.com/", demo="https://www.youtube.com/watch?v=0yLVWzks9rY", paper="https://us.narwal.com/pages/product-help-freo",
   note="Mopping-focused premium cleaning robots."),
 dict(cat="consumer", n="iRobot (Roomba)", hq="Bedford, MA, USA", founded=1990, sort=600,
   rev="Declining \u00b7 bankruptcy + sale (2025)", basis="est", conf="hi",
   prod="Roomba vacuums, Braava mops", share="pioneer; exited global top 5",
   site="https://www.irobot.com/", demo="https://www.youtube.com/watch?v=VPNQxulK4mE", paper="https://homesupport.irobot.com/s/article/845",
   note="Once ~80% share; filed bankruptcy 2025, acquired by China's Picea Robotics after Amazon deal collapsed."),

 # ================= DRONES =================
 dict(cat="drone", n="DJI", hq="Shenzhen, China", founded=2006, sort=4000,
   rev="~$4B+ (private, est)", basis="est", conf="med",
   prod="Mavic/Air/Mini consumer drones, Agras ag drones, Matrice enterprise", share="~70% consumer drones (dominant)",
   site="https://www.dji.com/", demo="https://www.youtube.com/channel/UCsNGtpqGsyw0U6qEG-WHadA", paper="https://www.dji.com/trust-center/resource/white-paper",
   note="Dominant global drone maker; faces US restriction pressure."),
 dict(cat="drone", n="Skydio", hq="San Mateo, CA, USA", founded=2014, sort=800,
   rev="Raised ~$740M+ (enterprise/defense)", basis="funding", conf="med",
   prod="X10 autonomous drones, Dock", share="leading US autonomous drone",
   site="https://www.skydio.com/", demo="https://www.youtube.com/watch?v=GRdM-BxlBQg", paper="https://www.skydio.com/x10/technical-specs",
   note="AI autonomous flight; defense + infrastructure inspection pivot."),
 dict(cat="drone", n="Zipline", hq="South San Francisco, CA, USA", founded=2011, sort=600,
   rev="Valuation ~$4.2B \u00b7 raised ~$900M", basis="valuation", conf="med",
   prod="P2 autonomous delivery drones", share="leading drone delivery",
   site="https://www.flyzipline.com/", demo="https://www.youtube.com/watch?v=airEzThGlx8", paper="https://go.zipline.com/about/zipline-safety-fact-sheet",
   note="Millions of commercial deliveries (medical + retail)."),
 dict(cat="drone", n="AeroVironment", hq="Arlington, VA, USA", founded=1971, sort=700,
   rev="~$0.8B revenue (defense UAS)", basis="revenue", conf="med",
   prod="Switchblade loitering munitions, Puma/Raven UAS", share="US tactical-drone leader (Nasdaq: AVAV)",
   site="https://www.avinc.com/", demo="https://www.youtube.com/watch?v=Cet7ac79FVs", paper="https://www.avinc.com/wp/wp-content/uploads/2026/03/2025_Raven_Datasheet_251030_v02.pdf",
   note="Defense-focused unmanned systems; public company."),

 # ================= FIELD / AG =================
 dict(cat="field", n="John Deere", hq="Moline, IL, USA", founded=1837, sort=3000,
   rev="Autonomy within ~$50B co. revenue", basis="est", conf="med",
   prod="Autonomous 8R/9RX tractors, See & Spray", share="autonomous-ag leader",
   site="https://www.deere.com/en/autonomous/", demo="https://www.youtube.com/watch?v=GoKCeheT2F0", paper="https://www.deere.com/en/electronics/autonomy",
   note="Camera+AI autonomy at fleet scale; See & Spray targeted herbicide."),
 dict(cat="field", n="Monarch Tractor", hq="Livermore, CA, USA", founded=2018, sort=400,
   rev="Raised >$200M (before 2026 asset sale)", basis="funding", conf="med",
   prod="MK-V electric, driver-optional tractor (no longer manufactured)", share="ceased manufacturing",
   sitekind="news", site="https://techcrunch.com/2026/04/15/monarch-tractors-collapse-ends-in-with-an-acquisition-by-caterpillar/", demo="https://www.youtube.com/watch?v=mLfJVfnARoU", paper="https://techcrunch.com/2026/04/15/monarch-tractors-collapse-ends-in-with-an-acquisition-by-caterpillar/",
   note="Assets acquired by Caterpillar (reported Apr 2026) after a shift from manufacturing to technology licensing; no longer an independent tractor maker. Official site offline as of Dec 2026, so News and Docs link to news coverage."),
 dict(cat="field", n="Carbon Robotics", hq="Seattle, WA, USA", founded=2018, sort=300,
   rev="Raised ~$150M+", basis="funding", conf="med",
   prod="LaserWeeder (AI laser weeding)", share="laser weeding leader",
   site="https://carbonrobotics.com/", demo="https://carbonrobotics.com/laserweeding-technology", paper="https://carbonrobotics.com/laserweeder-g2-600",
   note="Computer-vision + laser arrays for chemical-free weeding."),
 dict(cat="field", n="Gecko Robotics", hq="Pittsburgh, PA, USA", founded=2013, sort=1250,
   rev="Valuation ~$1.25B \u00b7 raised ~$340M", basis="valuation", conf="med",
   prod="Wall-climbing inspection robots, Cantilever software", share="industrial infrastructure inspection",
   site="https://www.geckorobotics.com/", demo="https://www.geckorobotics.com/demo-ship-decks", paper="https://www.geckorobotics.com/blog/optimizing-maintenance-processes-in-a-pulp-and-paper-mill",
   note="Robots + AI for energy/defense asset integrity."),
]

def esc(s): return html.escape(str(s), quote=True)

# group + rank
bycat = {}
for c in C:
    bycat.setdefault(c["cat"], []).append(c)
for k in bycat:
    bycat[k].sort(key=lambda x: -x["sort"])

BADGE = {"revenue": ("#34d399", "revenue"), "valuation": ("#f5c451", "valuation"),
         "funding": ("#a78bfa", "funding raised"), "est": ("#8aa0b4", "estimate")}
CONF = {"hi": ("", ""), "med": ("~", "approx"), "est": ("~", "estimate")}

cards_html = []
for cat_key, cat_name, cat_desc in CATS:
    items = bycat.get(cat_key, [])
    if not items: continue
    rows = []
    for i, c in enumerate(items):
        bc, bl = BADGE.get(c["basis"], ("#8aa0b4", c["basis"]))
        share = f'<div class="share">{esc(c["share"])}</div>' if c.get("share") else ""
        is_news = c.get("sitekind") == "news"
        slot_label, site_label = ("news", "News") if is_news else ("official", "Site")
        links = []
        links.append(f'<a href="{esc(c["site"])}" target="_blank" rel="noopener">{site_label} \u2197</a>')
        if c.get("demo"): links.append(f'<a href="{esc(c["demo"])}" target="_blank" rel="noopener">Demo \u2197</a>')
        if c.get("paper"): links.append(f'<a href="{esc(c["paper"])}" target="_blank" rel="noopener">Docs / whitepaper \u2197</a>')
        rows.append(f'''<div class="card">
  <div class="imgslot"><span>image</span><a href="{esc(c["site"])}" target="_blank" rel="noopener">{slot_label} \u2197</a></div>
  <div class="body">
    <div class="chd"><span class="rank">{i+1}</span><b>{esc(c["n"])}</b></div>
    <div class="meta">{esc(c["hq"])} \u00b7 est. {esc(c["founded"])}</div>
    <div class="rev"><span class="bdot" style="background:{bc}"></span>{esc(c["rev"])} <span class="bl">({esc(bl)})</span></div>
    {share}
    <div class="prod"><span>Core products</span> {esc(c["prod"])}</div>
    <div class="note">{esc(c["note"])}</div>
    <div class="links">{" ".join(links)}</div>
  </div>
</div>''')
    cards_html.append(f'''<section class="cat"><h2>{esc(cat_name)} <span class="ct">\u00b7 {len(items)}</span></h2>
  <p class="cdesc">{esc(cat_desc)}</p>
  <div class="grid">{"".join(rows)}</div></section>''')

total = len(C)
HTML = f'''<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Robotics Companies Landscape \u2014 {ASOF}</title>
<style>
:root{{--bg:#0b0f14;--panel:#121923;--line:#1f2b38;--fg:#e6edf3;--mut:#8aa0b4;--acc:#5aa9ff}}
*{{box-sizing:border-box}}
body{{margin:0;background:var(--bg);color:var(--fg);font:15px/1.55 -apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,Helvetica,Arial,sans-serif}}
.wrap{{max-width:1240px;margin:0 auto;padding:30px 22px 70px}}
h1{{font-size:26px;margin:0 0 4px}}
.sub{{color:var(--mut);margin:0 0 6px}}
.meth{{color:var(--mut);font-size:12.5px;border:1px solid var(--line);background:var(--panel);border-radius:10px;padding:12px 14px;margin:16px 0 26px}}
.meth b{{color:#c4d2e0}}
.cat{{margin:30px 0}}
.cat h2{{font-size:18px;margin:0 0 2px;border-bottom:1px solid var(--line);padding-bottom:8px}}
.cat h2 .ct{{color:var(--mut);font-weight:400;font-size:13px}}
.cdesc{{color:var(--mut);font-size:12.5px;margin:6px 0 14px}}
.grid{{display:grid;grid-template-columns:repeat(auto-fill,minmax(360px,1fr));gap:14px}}
.card{{display:flex;border:1px solid var(--line);background:var(--panel);border-radius:12px;overflow:hidden}}
.imgslot{{flex:0 0 96px;background:repeating-linear-gradient(45deg,#101722,#101722 10px,#0e141d 10px,#0e141d 20px);display:flex;flex-direction:column;align-items:center;justify-content:center;gap:6px;border-right:1px solid var(--line)}}
.imgslot span{{color:#50606f;font-size:10px;text-transform:uppercase;letter-spacing:.08em}}
.imgslot a{{color:var(--acc);font-size:10.5px;text-decoration:none}}
.body{{padding:11px 13px;flex:1;min-width:0}}
.chd{{display:flex;align-items:center;gap:8px}}
.chd b{{font-size:15px}}
.rank{{font-size:10px;font-weight:700;color:#0b1016;background:#64748b;border-radius:5px;padding:1px 6px}}
.meta{{color:var(--mut);font-size:11px;margin:1px 0 7px}}
.rev{{font-size:13px;font-weight:600;color:#dbe6f0}}
.rev .bl{{color:var(--mut);font-weight:400;font-size:11px}}
.bdot{{display:inline-block;width:8px;height:8px;border-radius:999px;margin-right:5px;vertical-align:middle}}
.share{{color:#9fb0c0;font-size:11.5px;margin-top:3px}}
.prod{{font-size:12.5px;margin:8px 0 6px;color:#c6d3df}}
.prod span{{text-transform:uppercase;font-size:9px;letter-spacing:.07em;color:var(--mut);display:block}}
.note{{font-size:11.5px;color:#9fb0c0;line-height:1.5}}
.links{{margin-top:9px;display:flex;flex-wrap:wrap;gap:12px}}
.links a{{color:var(--acc);font-size:11.5px;text-decoration:none}}
.links a:hover{{text-decoration:underline}}
footer{{color:var(--mut);font-size:11.5px;margin-top:40px;border-top:1px solid var(--line);padding-top:16px}}
</style></head>
<body><div class="wrap">
<h1>Robotics Companies Landscape</h1>
<p class="sub">All-category survey \u00b7 grouped by segment, ranked within each by revenue (or valuation/funding where pre-revenue) \u00b7 {total} companies \u00b7 data as of {ASOF}</p>
<div class="meth"><b>How to read this.</b> Each segment is ranked by <b>robotics revenue</b> where companies report it; humanoid, robot-brain and most startups have little/no revenue, so they are ranked by <b>valuation</b> or <b>total funding</b> (shown by the colored dot: <span style="color:#34d399">\u25cf revenue</span> <span style="color:#f5c451">\u25cf valuation</span> <span style="color:#a78bfa">\u25cf funding</span> <span style="color:#8aa0b4">\u25cf estimate</span>). Figures are latest-available and <b>approximate</b>; cross-segment numbers are not directly comparable. <b>Images:</b> product photos are copyrighted, so none are embedded — each card links to the company's <b>official site</b> and leaves an image slot for your own licensed assets. <b>Demo</b> points to a flagship demonstration (official video or product page); <b>Docs / whitepaper</b> points to a published technical report or paper where one exists (e.g. arXiv for the AI foundation models) and otherwise to the company's resources or investor page. Market-share figures, where shown, are by value/units from public market trackers.</div>
{"".join(cards_html)}
<footer>Compiled {ASOF}. Figures from company filings/IR, IFR/IDC market trackers, and reputable press; startup valuations from disclosed rounds. Treat all numbers as approximate and verify against primary sources before external use. No company logos or product photos are bundled \u2014 links point to official sources.</footer>
</div></body></html>'''

import os
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "index.html")
open(OUT, "w", encoding="utf-8").write(HTML)
print("wrote %s \u00b7 %d companies across %d categories" % (OUT, total, len(bycat)))

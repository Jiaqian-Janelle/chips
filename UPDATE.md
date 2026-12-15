# Silicon Atlas: data update runbook

This branch (`weekly-data`) is the working copy that the weekly update task edits. The live site
publishes from `main`. Since 15 Dec 2026 the weekly task publishes itself: after all checks pass it copies
the four page files below to `main`. `deploy.sh` remains for manual publishing.

## Ownership

Since 15 Dec 2026 the owner has handed all chips work to Claude. The weekly task maintains all four pages
and publishes them without waiting for review. Any Claude session asked to work on chips follows this runbook.

- Allowed without asking: data, dates, labels, sources, copy fixes to the rules below, and new rows in
  existing lists, tables and layer maps (policy milestones, deals, partnerships, companies) when a dated source supports them.
- Resolve flagged items when the evidence is clear. Otherwise carry the flag forward in `CHANGES.md`.
- Ask the owner first: new sections, redesigns, removing content, or new pages.

- `index.html`: Silicon Atlas
- `economics/index.html`: Chip Economics
- `companies/index.html`: Chip Companies by Country (137 companies, revenue in US dollars)
- `tracker/index.html`: Supply-Chain Tracker (10 stages, 62 nodes, every figure sourced and dated)
- `tools/pack.sh`: builds the review zip in `/tmp/out`
- `tools/deploy.sh`, `tools/preview.sh`: go into the zip for the owner to run

## Cadence

| Tier | When it runs | What to check |
|---|---|---|
| Weekly | Every run | Every row marked **W** below |
| Monthly | First run of each month (run date is day 1–7) | **W** + **M** rows |
| Quarterly | First run of Jan, Apr, Jul, Oct, and any run in a week with a major earnings release (NVIDIA, TSMC, SK hynix, Samsung, Micron, ASML, AMD, Broadcom) | **W** + **M** + **Q** rows |
| Event | Any run | Export-control deadlines, price changes announced by a listed provider, IPOs, acquisitions over $1B, new flagship chips |

Known dates to watch: China's pause on gallium, germanium and antimony export bans to the US ends
**27 Jan 2027** unless extended. Wafer long-term agreements renegotiate for 2027 through Q4 2026 to Q1 2027.

## Rules for every change

1. Change a number only when a dated source from the last 90 days supports it. Prefer the company, SEMI,
   an exchange filing or an index provider. Keep "est." for research-firm estimates and "reported" for press reports.
2. Record every change in `CHANGES.md`: section, old value, new value, source URL, source date.
3. Copy rules: English, professional, plain. **No semicolons in visible text.** Keep sentences short.
4. Update the matching link in the page's Sources list, and the `Data as of` lines (`<p class="asof">`).
5. Do not restructure sections or styles. Data, dates, labels, sources and new rows in existing lists may change.
6. After editing, check: zero semicolons in visible text, no horizontal overflow at 390 px and 1360 px,
   no JavaScript errors, every layer map still opens.

## Data register

Find each value by searching the file for the quoted text.

### index.html · #paradigms (New compute) and its market data

| Tier | Item | Find text | Current value | Source |
|---|---|---|---|---|
| W | gpt-oss-120b token prices and speeds (7 providers) | `TOK` points in the scatter, `Cerebras $0.75` | Cerebras $0.35/$0.75, Groq $0.33/$0.71, SambaNova $0.59 out, Baseten $0.10/$0.50, Crusoe $0.05/$0.25, CoreWeave $0.03/$0.17, DeepInfra $0.037/$0.17 | Provider pricing pages, https://artificialanalysis.ai/models/gpt-oss-120b/providers, https://pricingsaas.com/companies/groq |
| W | Minutes per task and output speed | `Minutes per benchmark task` | Cerebras 0.8 min, 1,735 tok/s · Groq 3.2, 474 · SambaNova 4.2, 709 | Artificial Analysis |
| W | GPU rental per hour | `GPU rental, $ per GPU-hour` | A100 $1.01, H100 $2.98, H200 $6.69, B200 $8.92, B300 $10.76 (Ornn, 2 Dec 2026) | https://data.ornn.com/gpu-cloud-price-comparison |
| W | GPU rental trend | `GPU rental market` | H100 $3.18, +61% y/y · B200 $7.64 | https://www.silicondata.com/products/silicon-index |
| M | Cerebras, Groq, BrainChip, EnCharge, Mythic, Q.ANT, Lightmatter, Normal, Extropic status | `Eight paradigms against the GPU baseline` table and `nc:` layer map | See table | Company releases |
| M | Capital raised chart | `Capital raised or paid, latest disclosed` | Groq licence $20B, Cerebras IPO $5.55B, Lightmatter $0.85B, Mythic $0.297B, EnCharge $0.144B, Q.ANT $0.08B | Company and press |
| Q | BrainChip revenue | `$1.22M` | H1 2026 $1.22M, 2025 $1.89M | ASX filings |
| Q | Accelerator market estimates | `AI accelerator chips, 2025` | GMI $210B → $273B, Mordor $140.6B → $174.7B, TechInsights $58B in Q3 2025 | Research firms |
| Q | Neuromorphic estimates | `Neuromorphic market in 2025: six estimates` | $28.5M to $6.4B | Research firms |
| Q | Rubin and rack specs | `50 PF NVFP4` | 50 PF NVFP4, 288 GB HBM4, 22 TB/s | nvidia.com |

### index.html · #materials

| Tier | Item | Find text | Current value | Source |
|---|---|---|---|---|
| W | Gallium price outside vs inside China | `$2,100` | ~$2,100 vs ~$300 per kg | S&P Global, Fastmarkets, SMM |
| W | Germanium ingot | `27,250 yuan` | 27,250 yuan/kg on 13 Oct 2026, +102% YTD | SMM (news.metal.com) |
| W | Tungsten APT Rotterdam | `$2,900–3,250 per mtu` | $2,900–3,250/mtu | SMM |
| W | Helium spot vs contract | `Helium spot vs long-term contract` | $1,000–1,200 vs $500–550 per Mcf | Industry gas reports, Fitch, Barron's |
| W | China export-control pause | `Jan 27, 2027` | Pause to 27 Jan 2027 | MOFCOM, S&P Global, Reuters |
| M | Wafer contract prices | `300 mm wafer long-term agreements` | LTAs +15–40% for 2027, polished +40%, epi +15–25%, GlobalWafers ASP $92 → $122 | TrendForce, Commercial Times, company calls |
| M | Photoresist prices | `ArF photoresist, long-term contracts` | +15% new orders, ArF contracts +16–22% from 1 Oct 2026 | STAR Market Daily, TrendForce |
| M | Helium Japan | `Nippon Sanso` | >30% from July 2026 | DigiTimes |
| Q | Wafer shipments | `14,420 MSI` and `Q3 2026 shipments +13.4%` | 2026 forecast 14,420 MSI, Q3 +13.4% | SEMI SMG (quarterly) |
| Q | Materials market | `$73.2B` | $73.2B in 2025, fab $45.8B, packaging $27.4B, Taiwan $21.7B | SEMI MMDS (annual, May) |
| Q | Electronic gases | `$6.81B` | $6.81B in 2026 | TechInsights |
| Q | Supplier shares | `How concentrated each input is` | See chart | Research firms, USGS |

### index.html · other sections

| Tier | Section | What to check |
|---|---|---|
| M | #bottlenecks | HBM sold-out horizon, CoWoS capacity, EUV tool output, tester counts, T-glass, power |
| M | #capital | Capital flows and deals over the past twelve months, roll the window forward |
| M | #policy | Export controls, tariffs, subsidies, deadlines |
| M | #arch | Chip prices and shipping status |
| Q | #overview, #map | Market size and the 42-company heatmap (revenue and growth from the latest quarter) |
| Q | #layers | Market shares in each layer map (TrendForce, Counterpoint quarterly) |
| Q | #players | Revenue keys for the company directory |

### economics/index.html

| Tier | Section | What to check |
|---|---|---|
| M | #chain | Release cadence status, TSMC capacity, CoWoS, ASML systems, unit shipments, supplier shares, channel data |
| Q | #pools, #markets | Revenue and margins from the latest quarter |
| Q | #teardown, #entry | HBM price per GB, design and mask cost estimates |

### companies/index.html

| Tier | Section | What to check |
|---|---|---|
| M | Header and footer `data as of` lines | Move to the date of the latest revenue check |
| M | Method & exchange rates | Monthly average rates from Federal Reserve G.5 and G.5A (FRED) |
| Q | Directory | Revenue for each company after its quarterly or annual results, with fiscal period and basis |
| Q | Headline cards | Largest company, record results, country anchors |
| Event | Directory | Listings, acquisitions over $1B, closures. Add or update the company row |

### tracker/index.html

The data sits in one inline JSON object (`const D=` in the second script). Each node has `id`, `st` (stage), `sig` (signal word),
`head` (headline figure), `latest` (date of the newest dated source, `YYYY-MM-DD`, `YYYY-MM` or `YYYY`), `cad` (W, M, Q, A) and `m`,
a list of metrics with `k` (label), `v` (value), `src`, `url`, `d` (source date) and `est` (true for research-firm estimates).

How to update a node:

1. Find it by searching for `"id":"<id>"`.
2. Change `v`, `src`, `url` and `d` of the metric, and `head`, `sig` and `latest` of the node if they change.
3. Record the change in `CHANGES.md` like any other value.
4. Move the `data as of` line in the header pill and footer to the run date.
5. When a figure comes from Silicon Atlas, update it in the Atlas first, then copy it here with "via Silicon Atlas" in `src`.

Data age labels follow from `latest`: up to 45 days, 46 to 120 days, over 120 days. A month or year counts from its first day.
On 15 Dec 2026: 24 nodes up to 45 days, 11 nodes 46 to 120 days, 27 nodes older. Older nodes are search targets for the next
monthly run. Known gaps: 2025 OSAT ranking, 2025 SiC substrate ranking, germanium price after 13 Oct 2026, gallium and helium
prices with a date in the last 90 days, semiconductor-grade polysilicon price (contract-only).

| Tier | Node | Stage | Headline on 15 Dec 2026 | Newest source | Next release or watch item | Source |
|---|---|---|---|---|---|---|
| W | `ga` Gallium | Raw minerals & refining | ~$2,100/kg outside China vs ~$300 inside | 2026-11-24 | 27 Jan 2027 end of China's export-ban pause | Silicon Atlas sections |
| W | `ge` Germanium | Raw minerals & refining | 27,250 yuan/kg, +102% in 2026 | 2026-10-13 | A dated SMM quote after October | Silicon Atlas sections |
| W | `in` Indium | Raw minerals & refining | $895–930/kg Rotterdam, +134% in 2026 | 2026-10-23 | Optical-module demand from AI networking | https://pubs.usgs.gov/periodicals/mcs2026/mcs2026-indium.pdf https://www.fastmarkets.com/insights/rising-indium-prices-drive-shift-towards-separate-concentrate-payables-lme-week/ |
| W | `w` Tungsten | Raw minerals & refining | APT $2,600–2,930/mtu Rotterdam | 2026-12-04 | Chinese export licences | https://www.fastmarkets.com/insights/tungsten-markets-navigate-challenging-times-as-2026-ends-headwinds-tailwinds-on-the-horizon-2027-preview/ |
| W | `he` Helium | Raw minerals & refining | Spot $1,000–1,200 vs contract $500–550/Mcf | 2026-07 | Strait of Hormuz shipping | Silicon Atlas sections |
| W | `rent` GPU rental prices | Demand & leading indicators | H100 $2.98, B200 $8.92 per GPU-hour | 2026-12-02 | Weekly index | https://data.ornn.com/gpu-cloud-price-comparison |
| M | `ta` Tantalum and target metals | Raw minerals & refining | Ta ore $4.50–5.00/kg per degree | 2026-12-02 | DRC supply | https://news.metal.com/newscontent/104191901-indium-prices-rise-and-stabilize-after-weekend-rebound |
| M | `w300` 300 mm polished wafers | Wafers & substrates | LTAs +15–40% for 2027 | 2026-09-25 | 2027 contract renewals through Q1 2027 | Silicon Atlas sections |
| M | `epi` 300 mm epitaxial wafers | Wafers & substrates | Shin-Etsu and SUMCO over 75% | 2026-09-25 | Contract renewals | Silicon Atlas sections |
| M | `euvpr` EUV photoresist | Fab process materials | TOK, JSR, Shin-Etsu about 90% | 2026 | JSR lead times and Taiwan plant start | Silicon Atlas sections |
| M | `arfpr` ArF and KrF photoresist | Fab process materials | ArF contracts +16–22% from 1 Oct 2026 | 2026-10-01 | Q1 2027 contract prices | Silicon Atlas sections |
| M | `tglass` Low-expansion glass cloth | Packaging materials | Nittobo about 90% | 2026 | Second-source qualification | Silicon Atlas sections |
| M | `jpeq` Japan-made equipment billings | Fab equipment | ¥598.4B in Oct 2026, +44.6% | 2026-11 | SEAJ monthly release, usually around the 20th–25th | https://xenospectrum.com/en/chip-equipment-q3-2026-china-share/ |
| M | `tsmcm` TSMC monthly revenue | Foundry & memory | NT$561.9B in Nov 2026, +63.5% | 2026-12-10 | December revenue, usually around 10 January | https://www.sec.gov/Archives/edgar/data/0001046179/000104617926000870/tsm-revenue20261210.htm |
| M | `dram` DRAM (conventional) | Foundry & memory | Contract +10–15% in 4Q26, +3–8% in 1Q27 | 2026-12-09 | TrendForce monthly contract prices, end of month | https://www.counterpointresearch.com/en/insights/dram-super-cycle-nears-dollar-200b https://www.seungjun.co.kr/en/insights/market/2026-12/ |
| M | `nand` NAND flash | Foundry & memory | Contract +8–13% in 4Q26, −0–5% in 1Q27 | 2026-11-19 | Chinese CSP enterprise-SSD orders | https://www.eetasia.com/nand-flash-prices-expected-to-decline-in-2027-on-growing-oversupply-trendforce-says/ |
| M | `cowos` Advanced packaging (CoWoS, SoIC) | Packaging & test services | TSMC CoWoS ~130k wafers/month end-2026 | 2026-09-14 | Monthly capacity reports from Taiwanese press | https://www.trendforce.com/news/2026-09-14/news-tsmc-reportedly-targets-22-2nm-16-3nm-capacity-boost-by-mid-2027-cowos-to-double-by-2028/ |
| M | `sia` Global chip sales | Demand & leading indicators | $182.7B in Oct 2026, +149.9% | 2026-12-04 | November sales, usually early January | https://www.semiconductors.org/global-semiconductor-sales-increase-5-9-month-to-month-in-october/ |
| M | `kr` Korea chip exports | Demand & leading indicators | $62.98B in Nov 2026, +264.9% | 2026-12-01 | December data, 1 January | https://koreatimes.co.kr/economy/20261201/koreas-monthly-exports-hit-1216-bil-in-november-on-record-chip-sales |
| M | `tw` Taiwan exports and export orders | Demand & leading indicators | Exports $92.73B in Nov 2026, +44.8% | 2026-12-09 | November export orders, around 20 December | https://focustaiwan.tw/business/202611200021 https://focustaiwan.tw/business/202612090019 |
| Q | `quartz` High-purity quartz | Raw minerals & refining | Spruce Pine, NC supplies 70–90% of crucible quartz | 2026 | Any weather or permit disruption at Spruce Pine | Silicon Atlas sections |
| Q | `fluor` Fluorspar and fluorine | Raw minerals & refining | Acid-grade imports $470/t (US, 2025) | 2026-01 | China export licences and Mexican supply | https://pubs.usgs.gov/periodicals/mcs2026/mcs2026-fluorspar.pdf https://www.mordorintelligence.com/industry-reports/fluorspar-market |
| Q | `neon` Neon | Raw minerals & refining | Market about $347M (2025) | 2026-08 | Laser-gas recycling cuts virgin demand | https://www.grandviewresearch.com/industry-analysis/neon-gas-market-report https://www.mordorintelligence.com/industry-reports/neon-gas-market |
| Q | `soi` SOI wafers | Wafers & substrates | Soitec H1 FY27 €317M, +37% | 2026-11 | Photonics-SOI deposits and capacity | https://www.morningstar.com/news/globe-newswire/1001304326/soitec-reports-second-quarter-revenue-and-half-year-results-of-fiscal-year-2027 |
| Q | `gas` Electronic specialty gases | Fab process materials | $6.81B in 2026, +5.5% | 2026 | Fluorine feedstock and helium | Silicon Atlas sections |
| Q | `abff` ABF build-up film | Packaging materials | Ajinomoto about 95% | 2025 | Ajinomoto capacity adds | Silicon Atlas sections |
| Q | `wfe` Fab equipment, total | Fab equipment | $48.84B in Q3 2026, +45% | 2026-12-03 | SEMI Q4 2026 billings, usually early March | https://eetimes.itmedia.co.jp/ee/articles/2612/07/news040.html https://www.seaj.or.jp/english/statistics/47771129795425.pdf |
| Q | `euv` EUV lithography | Fab equipment | ASML Q3 2026 €11.66B, 113 new systems | 2026-10-14 | ASML Q4 results, January | https://cset.georgetown.edu/article/inside-beijings-chipmaking-offensive-one-year-on/ https://www.taiwannews.com.tw/news/6457753 |
| Q | `duv` DUV lithography | Fab equipment | Lithography about 25–28% of WFE (est.) | 2026-10-14 | China DUV import licences | https://www.ai-capex.com/technology/wafer-fabrication-equipment |
| Q | `etch` Etch | Fab equipment | About 20% of WFE, Lam and TEL lead | 2026-11-01 | GAA and 3D NAND layer counts | https://cset.georgetown.edu/article/inside-beijings-chipmaking-offensive-one-year-on/ https://www.ai-capex.com/technology/wafer-fabrication-equipment |
| Q | `dep` Deposition (CVD, ALD, PVD) | Fab equipment | About 22% of WFE, Applied leads | 2026-11-01 | ALD intensity at 2 nm | https://cset.georgetown.edu/article/inside-beijings-chipmaking-offensive-one-year-on/ https://www.ai-capex.com/technology/wafer-fabrication-equipment |
| Q | `pc` Process control | Fab equipment | About 12% of WFE, KLA about half | 2026-11-01 | KLA quarterly results | https://www.ai-capex.com/technology/wafer-fabrication-equipment |
| Q | `test` SoC and memory testers | Back-end equipment & test | Advantest about 66% of SoC testers | 2026 | Tester lead times | Silicon Atlas sections |
| Q | `bond` Bonding, dicing and grinding | Back-end equipment & test | Packaging-tool lead times 6–8 months | 2026 | HBM4 bonding tool orders | Silicon Atlas sections |
| Q | `eda` EDA tools | Design, EDA & chips | EDA+IP about $18B, big three over 85% | 2026-05-21 | ESD Alliance quarterly report | https://newsletter.semianalysis.com/p/eda-market-primer https://www.semi.org/en/semi-press-release/esd-alliance-reports-electronic-system-design-industry-posts-5.5-billion-dollars-in-revenue-in-q4-2025 |
| Q | `ip` Semiconductor IP | Design, EDA & chips | SIP $1,916M in Q3 2025, +13.6% | 2026-01 | Arm royalty growth | https://newsletter.semianalysis.com/p/eda-market-primer https://www.semi.org/en/semi-press-release/esd-alliance-reports-electronic-system-design-industry-posts-5.6-billion-dollars-in-revenue-in-q3-2025 |
| Q | `gpu` AI accelerators (GPU and ASIC) | Design, EDA & chips | NVIDIA data centre $107.6B a quarter | 2026-12-09 | NVIDIA results, late February | Silicon Atlas sections |
| Q | `cpu` x86 server and PC CPUs | Design, EDA & chips | AMD 35.5% of server x86 units | 2026-11-14 | Mercury Research Q4 data, February | https://hothardware.com/news/amd-snipes-more-server-cpu-share-intel-rallies-desktop-market |
| Q | `soc` Smartphone application processors | Design, EDA & chips | MediaTek 31%, Qualcomm 23% of units | 2026 | Smartphone unit decline | Silicon Atlas sections |
| Q | `fdry` Foundry, total | Foundry & memory | Top 10 $60.94B in Q3 2026, TSMC 74% | 2026-12-10 | TrendForce Q4 ranking, usually March | https://www.taipeitimes.com/News/biz/archives/2026/12/14/2003869401 https://www.trendforce.com/presscenter/news/20261210-13349.html |
| Q | `lead` Leading-edge logic (7 nm and below) | Foundry & memory | 79% of TSMC wafer revenue | 2026-10-15 | TSMC Q4 results, mid-January | https://www.sec.gov/Archives/edgar/data/0001046179/000104617926000726/a3q26e_withguidancexfinal.htm https://www.trendforce.com/news/2026-09-14/news-tsmc-reportedly-targets-22-2nm-16-3nm-capacity-boost-by-mid-2027-cowos-to-double-by-2028/ |
| Q | `mature` Mature-node foundry (28 nm and older) | Foundry & memory | Price hikes take effect in Q3 2026 | 2026-12-10 | Chinese capacity additions | https://www.taiwannews.com.tw/en/news/6487479 https://www.trendforce.com/presscenter/news/20261210-13349.html |
| Q | `hbm` HBM | Foundry & memory | SK hynix 44%, Samsung 35%, Micron 21% | 2026-12-13 | HBM4 qualification at NVIDIA and AMD | https://koreatimes.co.kr/business/tech-science/20261213/gap-between-sk-samsung-in-hbm-market-share-narrows-to-single-digits |
| Q | `capex` Hyperscaler capex | Demand & leading indicators | $201.9B in Q3 2026, +108% | 2026-11-08 | Q4 results, late January to early February | https://walnutinvest.com/stats/ai-capex-statistics |
| Q | `pcs` PC shipments | Demand & leading indicators | 62.7M in Q3 2026, −20.1% | 2026-10-08 | IDC Q4 data, mid-January | https://www.idc.com/?p=4607 https://www.neoteo.com/en/idc-estimates-global-pc-shipments-fell-201-in-q3-2026 |
| Q | `phones` Smartphone shipments | Demand & leading indicators | 258.1M in Q3 2026, −21.2% | 2026-11-26 | IDC Q4 data, mid-January | https://www.idc.com/promo/smartphone-market-share/?Tag=automation |
| A | `poly` Semiconductor-grade polysilicon | Raw minerals & refining | Wacker, Hemlock, Tokuyama about 65% (est.) | 2026-01 | Wacker polysilicon segment results each quarter | https://pdf.marketpublishers.com/globalinfo/global-polysilicon-4-electronics-gir.pdf |
| A | `sic` SiC substrates | Wafers & substrates | $1.04B in 2024, −9% | 2025-05-12 | 2025 ranking not yet found. Next TrendForce annual ranking | https://www.semiconductor-today.com/news_items/2025/may/trendforce-120525.shtml https://www.trendforce.com/news/?p=39747 |
| A | `mats` Materials market, total | Fab process materials | $73.2B in 2025, +6.8% | 2026-05 | SEMI MMDS annual release, usually May | Silicon Atlas sections |
| A | `mask` Photomasks | Fab process materials | About $5.3B in 2025 (est.) | 2025 | High-NA adoption at 14A and below | Silicon Atlas sections |
| A | `blank` EUV mask blanks | Fab process materials | AGC and Hoya about 94% | 2025 | High-NA blank qualification | https://www.marketresearch.com/QYResearch-Group-v3531/EUV-Mask-Blanks-Global-Share-39583522 |
| A | `wet` Wet chemicals and electronic HF | Fab process materials | Electronic HF about $1.4B (2025, est.) | 2026 | Fluorspar feedstock prices | https://www.marketsandmarkets.com/Market-Reports/geography/electronic-hydrofluoric-acid-market/China |
| A | `cmp` CMP slurries and pads | Fab process materials | Slurry $2.60B in 2025 | 2026-03-16 | Step count at 2 nm and HBM | https://www.fortunebusinessinsights.com/cmp-slurry-market-115384 |
| A | `tgt` Sputtering targets | Fab process materials | JX Advanced Metals about 64% | 2026-03 | AI server demand for advanced targets | https://semiconductorx.com/wafer-sputtering-targets.html |
| A | `prec` ALD and CVD precursors | Fab process materials | About $3.35B in 2025 (est.) | 2026 | GAA and HBM film counts | https://www.gminsights.com/industry-analysis/atomic-layer-deposition-precursors-market https://www.meticulousresearch.com/product/semiconductor-precursors-market-6927 |
| A | `icsub` IC substrates (ABF, BT) | Packaging materials | High-end IC substrates $19.51B in 2026 | 2026-10 | Ibiden and Unimicron AI substrate ramps | https://iconnect007.com/article/151541/ai-drives-highend-ic-substrate-growth-to-us1951b-in-2026/151538/smt https://www.marketresearch.com/GlobalInfoResearch-v4117/Global-ABF-Ajinomoto-Build-Film-42352000 |
| A | `cmpeq` CMP equipment | Fab equipment | Applied and Ebara lead | 2026-11-01 | Hua Hai Qingke gains | https://cset.georgetown.edu/article/inside-beijings-chipmaking-offensive-one-year-on/ https://www.marketresearch.com/APO-Research-Inc-v4273/Chemical-Mechanical-Planarization-Research-40183745 |
| A | `clean` Wafer cleaning | Fab equipment | About $6.42B in 2025 (est.) | 2025 | SCREEN quarterly results | https://www.giiresearch.com/report/moi1851710-wafer-cleaning-equipment-market-share-analysis.html |
| A | `imp` Ion implant | Fab equipment | Applied about 63% of units (2024) | 2025 | SiC implant demand | https://cset.georgetown.edu/article/inside-beijings-chipmaking-offensive-one-year-on/ https://www.marketresearch.com/GlobalInfoResearch-v4117/Global-Ion-Implantation-Equipment-Semiconductors-42352980 |
| A | `probe` Probe cards | Back-end equipment & test | $2.72B in 2025, top five about 73% | 2026-06 | AI GPU sort complexity | https://www.gii.tw/report/qyr1866705-semiconductor-probe-cards-global-market-share.html https://www.mordorintelligence.com/industry-reports/probe-card-market |
| A | `power` Power semiconductors | Design, EDA & chips | Auto power semis $13.2B in 2025 | 2026-04-16 | 800 V data-centre power | https://techinsights.com/ja/node/61404 |
| A | `osat` Outsourced assembly and test (OSAT) | Packaging & test services | Top 10 $41.56B (2024), ASE 44.6% | 2025-05-13 | TrendForce 2025 ranking not yet found | https://marklapedus.substack.com/p/ase-amkor-top-osat-rankings-but-china |

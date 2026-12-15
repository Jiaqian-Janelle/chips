# Silicon Atlas: data update runbook

This branch (`weekly-data`) is the working copy that the weekly update task edits. The live site
publishes from `main`. Since 15 Dec 2026 the weekly task publishes itself: after all checks pass it copies
the three page files below to `main`. `deploy.sh` remains for manual publishing.

## Ownership

Since 15 Dec 2026 the owner has handed all chips work to Claude. The weekly task maintains all three pages
and publishes them without waiting for review. Any Claude session asked to work on chips follows this runbook.

- Allowed without asking: data, dates, labels, sources, copy fixes to the rules below, and new rows in
  existing lists, tables and layer maps (policy milestones, deals, partnerships, companies) when a dated source supports them.
- Resolve flagged items when the evidence is clear. Otherwise carry the flag forward in `CHANGES.md`.
- Ask the owner first: new sections, redesigns, removing content, or new pages.

- `index.html`: Silicon Atlas
- `economics/index.html`: Chip Economics
- `companies/index.html`: Chip Companies by Country (137 companies, revenue in US dollars)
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

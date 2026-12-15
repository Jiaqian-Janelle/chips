# Silicon Atlas data update 2026-12-14

Tiers run: **W + M + Q**. Q was triggered by Broadcom's fiscal Q4 2026 release on 9 Dec 2026 (Synopsys also reported on 8 Dec). Event list checked.

Branch note: `main` had commit 4866302 (raw materials, new compute and market data sections) that was not in `weekly-data`'s history. The site files were already identical, so the merge (858c875) changed no content. It only links the histories.

## Changes

| Section | Item | Old value | New value | Source | Source date |
|---|---|---|---|---|---|
| index #paradigms market data | Minutes per task, SambaNova (scatter, tooltip, table) | 4.2 | 4.0 | https://artificialanalysis.ai/models/gpt-oss-120b/providers | Read 14 Dec 2026 (5-day rolling median) |
| index #paradigms market data | Minutes per task, Baseten | 4.7 | 4.3 | https://artificialanalysis.ai/models/gpt-oss-120b/providers | Read 14 Dec 2026 |
| index #paradigms market data | Minutes per task, Crusoe | 4.9 | 4.6 | https://artificialanalysis.ai/models/gpt-oss-120b/providers | Read 14 Dec 2026 |
| index #paradigms market data | Minutes per task, CoreWeave | 12.8 | 11.4 | https://artificialanalysis.ai/models/gpt-oss-120b/providers | Read 14 Dec 2026 |
| index #paradigms market data | Minutes per task, DeepInfra | 27.7 | 27.4 | https://artificialanalysis.ai/models/gpt-oss-120b/providers | Read 14 Dec 2026 |
| index #paradigms market data | Intro sentence, speed ratio (derived: Groq 3.2 vs CoreWeave 11.4, Cerebras 0.8 vs DeepInfra 27.4) | 4 to 35 times faster | 4 to 34 times faster | Same as above | 14 Dec 2026 |
| index #materials | Tungsten APT Rotterdam (table row, layer-map price row, source link) | $2,900–3,250 per mtu, mid-2026 (SMM) | $2,600–2,930 per mtu on 4 Dec 2026 (Fastmarkets) | https://www.fastmarkets.com/insights/tungsten-markets-navigate-challenging-times-as-2026-ends-headwinds-tailwinds-on-the-horizon-2027-preview/ | 11 Dec 2026 (price dated 4 Dec) |
| index #map heatmap | Broadcom latest-quarter revenue and growth | $29.6B, +86% (FQ3) | $35.4B, +97% (FQ4) | https://investors.broadcom.com/news-releases/news-release-details/broadcom-inc-announces-fourth-quarter-and-fiscal-year-2026 | 9 Dec 2026 |
| index #capital flow chart | Broadcom AI chips, quarterly revenue | $16.7B | $22.3B | Broadcom release, as above | 9 Dec 2026 |
| index layer map: AI accelerators | Data-centre chip revenue, Broadcom | 16.7 | 22.3 | Broadcom release | 9 Dec 2026 |
| index layer map: AI accelerators | Broadcom business note | AI semiconductors $16.7B, up 221%. Custom XPUs 73%… $115B FY2027 | Fiscal Q4 AI revenue $22.3B, up 245%. Q1 FY2027 AI guide $26.0B. XPU share and $115B kept, labelled as fiscal Q3 statements | Broadcom release | 9 Dec 2026 |
| index layer map: Interconnect | Broadcom semiconductor solutions revenue | 20.8 | 26.5 | Broadcom release | 9 Dec 2026 |
| index #map heatmap | Synopsys latest-quarter revenue and growth | $2.48B, +42% (FQ3) | $2.61B, +16% (FQ4, $2.612B vs $2.255B) | https://www.sec.gov/Archives/edgar/data/0000883241/000119312526491035/d165275dex991.htm | 8 Dec 2026 |
| index layer map: EDA & IP | Synopsys latest-quarter revenue | 2.48 | 2.61 | Synopsys release, as above | 8 Dec 2026 |
| index layer map: EDA & IP | Synopsys business note | FY2026 revenue guide $9.69–9.74B, about $2.98B from Ansys | FY2026 revenue $9.77B, up 39%, with $3.03B from Ansys. Backlog about $14B | Synopsys release | 8 Dec 2026 |
| index #capital | 2026 investment commitments: wafer fab equipment | ~mid-$150B (Lam Research estimate) | $156.7B, up 34% (SEMI December forecast) | https://www.semi.org/en/semi-press-release/global-semiconductor-equipment-sales-projected-to-reach-a-record-of-279-billion-dollars-in-2028-semi-reports | 9 Dec 2026 |
| index layer map: Equipment | Lead sentence and price row, WFE market | Mid-$150B in 2026, over $200B in 2027 (Lam Research) | $156.7B in 2026, +32% in 2027 (SEMI, Dec 2026) | SEMI release, as above | 9 Dec 2026 |
| index | `<p class="asof">` lines (2) | 13 Dec 2026 | 14 Dec 2026 | n/a | 14 Dec 2026 |
| index Sources | Company results list | n/a | Added Broadcom FQ4 2026, Synopsys FQ4 2026, SEMI equipment forecast. Fastmarkets link replaces the SMM tungsten link | As above | n/a |
| economics #markets | AI accelerator design panel, Broadcom AI chips | $16.7B | $22.3B | Broadcom release | 9 Dec 2026 |
| economics #markets | Broadcom gross margin in panel text | ~75% | ~73% | Broadcom release tables (non-GAAP gross profit $25,722M ÷ revenue $35,442M) | 9 Dec 2026 |
| economics #pools | Operating margin chart, Broadcom (non-GAAP, company-wide) | 67.9% | 66.4% | Broadcom release tables ($23,551M ÷ $35,442M). The Q3 tables give 67.9%, which confirms the same basis | 9 Dec 2026 |
| economics #pools | Revenue and gross margin table, Broadcom | $29.6B, 75% | $35.4B, 72.6% | Broadcom release tables | 9 Dec 2026 |
| economics Sources | Broadcom links | FQ3 2026 release, Zacks, INDmoney | FQ4 2026 release and SEC 8-K exhibit | https://www.sec.gov/Archives/edgar/data/0001730168/000173016826000089/avgo-11012026x8kxex99.htm | 9 Dec 2026 |

## Checked, no change

- gpt-oss-120b list prices: Cerebras $0.35/$0.75, Groq $0.33/$0.71, Baseten $0.10/$0.50, Crusoe $0.05/$0.25, CoreWeave $0.03/$0.17, DeepInfra $0.037/$0.17. These match OpenRouter and the Artificial Analysis FAQ (read 14 Dec 2026).
- Minutes per task, Cerebras 0.8 and Groq 3.2. These match Artificial Analysis.
- China's export-control pause to **27 Jan 2027**. Confirmed by the 24 Nov 2026 extension reports. No new extension or change found. Licences still required.
- Gallium ~$2,100 outside vs ~$300 inside China. No dated price from the last 90 days found. The SMM $2,350/kg Europe spot report is from 28 May 2026, too old to use.
- Helium spot vs contract. No new dated price found.
- Marvell fiscal Q3 2027 ($3.16B, +52%). Matches the 1–2 Dec 2026 results coverage.
- NVIDIA, AMD, TSMC, SK hynix, Samsung, Micron, ASML: no new quarterly results since the 7 Dec data date.
- Cerebras (listed since May 2026) and NVIDIA's Groq licence: statuses on the page still hold.
- Wafer LTA and photoresist rows: searched, no figure newer than the page found.
- Not re-sourced this run (baseline reviewed 13 Dec 2026, no new release found in this week's sweep): BrainChip revenue, accelerator and neuromorphic market estimates, Rubin specs, SEMI wafer shipments, SEMI materials market, electronic gases, supplier shares, #bottlenecks, #layers shares, economics #chain and #teardown.

## Flagged for the owner

1. **GPU rental prices not re-verified.** data.ornn.com and silicondata.com could not be read from this environment. Values kept: Ornn 2 Dec 2026 (A100 $1.01, H100 $2.98, H200 $6.69, B200 $8.92, B300 $10.76) and Silicon Data H100 $3.18 (5 Dec). Spheron's December index (11 Dec fixing, H100 on-demand $5.77, B200 $11.52) uses a different basis and is not comparable.
2. **SambaNova price conflict.** The page shows output $0.59 (Sep 2026, input n/a). OpenRouter lists SambaNova at $0.14 in, $0.95 out. Kept $0.59. Please check SambaNova's own rate card.
3. **Output speed (tok/s)** for Cerebras, Groq and SambaNova (1,735 / 474 / 709) could not be read from Artificial Analysis this week. Kept.
4. **Germanium is probably stale.** SMM said on 26 Oct 2026 that ingot prices hit new highs, but gave no figure. The page still shows 27,250 yuan/kg (13 Oct). Needs an SMM data quote.
5. **New BIS rule not on the policy timeline.** Interim final rule "Addressing Remote Access to Advanced Semiconductors", effective 19 Nov 2026. It rescinds the January 2025 AI Diffusion Rule, adds licence requirements for Brazil, Indonesia, Malaysia, Singapore and Thailand, and adds a data-centre end-use control. Comments are due 18 Jan 2027. Adding a milestone row is a structure change, so it was left for you. Source: https://www.cov.com/en/news-and-insights/insights/2026/12/us-department-of-commerce-publishes-interim-final-rule-addressing-remote-access-to-advanced-semiconductors-and-rescinding-the-ai-diffusion-rule
6. **Cerebras and NVIDIA collaboration (1 Dec 2026).** A multiyear deal: GB300 NVL72 handles prefill and Cerebras CS-3 handles decode via NVIDIA Dynamo, with CS-4 and CS-5 on the 2027 roadmap. It is not in the paradigms table or the new-compute layer map. Source: https://www.cerebras.ai/press-release/cerebras-and-nvidia-collaborate-to-accelerate-agentic-inference
7. **Broadcom details.** The FQ4 release gives no XPU share, no FY2027 AI figure and no AI networking growth. Those notes are kept and labelled as fiscal Q3 where edited. The Interconnect note "AI networking revenue up more than 2.5×" is still the Q3 statement. Margins of 72.6% (gross) and 66.4% (operating) are computed from the non-GAAP tables because the release states no percentages. The old 75% came from Zacks.
8. **More SEMI figures if wanted.** Total equipment $182B in 2026 (+35.1%), $240B in 2027, $279B in 2028.
9. **Footer dates** on both pages and in README still read "Data as of 7 December 2026". Left unchanged because only parts of the site were rechecked.
10. **Semicolon check.** 0 in prose, tooltips and layer-map strings. The script also finds 3 inside the SystemVerilog code illustration (canvas, unchanged from the live site). Those are code syntax.
11. **Next run.** Micron's fiscal Q1 2027 results are expected later in December. If they land within 7 days of a run, the Q tier will trigger again.

## Checks run

- Semicolons in visible text, tooltips and layer-map strings: 0 on both pages.
- Playwright at 1360×900 and 390×844, both pages: no horizontal overflow, no page errors. The materials and new-compute layer maps open. The accelerator, interconnect, EDA and equipment maps also open with the new figures. The page has no d3 dependency, so no CDN fallback was needed.

## Follow-up 2026-12-15 (published to main)

| Section | Item | Old value | New value | Source | Source date |
|---|---|---|---|---|---|
| index #policy | Policy milestones | Last entry Sep 2026 | Added Nov 2026: US remote-access rule replaces the AI Diffusion Rule | https://www.cov.com/en/news-and-insights/insights/2026/12/us-department-of-commerce-publishes-interim-final-rule-addressing-remote-access-to-advanced-semiconductors-and-rescinding-the-ai-diffusion-rule | 1 Dec 2026 (rule effective 19 Nov) |
| index layer map: New compute | Partnerships | No NVIDIA–Cerebras link | NVIDIA → Cerebras: GB300 prefill with CS-3 decode, multiyear deal | https://www.cerebras.ai/press-release/cerebras-and-nvidia-collaborate-to-accelerate-agentic-inference | 1 Dec 2026 |
| companies | Copy rule | 146 semicolons in visible text and data strings | 0. Inside brackets they became commas, elsewhere full stops | House rule | n/a |
| main | Merge | n/a | Chip Companies by Country page (9cdf84b) merged into weekly-data before publishing, so nothing on main was overwritten | n/a | n/a |

Resolved flags: 5 (BIS rule) and 6 (Cerebras and NVIDIA). Carried forward: 1–4 (GPU rental, SambaNova price, output speed, germanium). Flag 9 (footer dates) is closed: the footers stay at 7 December until a full-site check.

# Robotics Companies Landscape

A self-contained web page surveying robotics companies across all major segments, grouped
by category and ranked within each by revenue (or valuation / funding where the company is
pre-revenue). Data as of **December 2026**.

## How to open
No build step, no server, no internet needed to view.

- **Easiest:** double-click `index.html` — it opens in any browser.
- **From a Mac terminal:**
  ```bash
  unzip robotics_landscape.zip
  cd robotics_landscape
  open index.html
  ```
- **Optional local server** (if you prefer http://):
  ```bash
  python3 -m http.server 8000
  # then open http://localhost:8000
  ```

## What's inside
- `index.html` — the landscape page (single file, pure HTML/CSS, 52 companies / 8 categories).
- `build.py` — the generator + the underlying dataset (edit this to add/adjust companies, then `python3 build.py`).
- `README.md` — this file.

## Categories
Industrial robot arms · Humanoid robots · Robot AI / foundation models · Warehouse &
logistics (AMR) · Surgical & medical · Consumer & home · Drones & aerial · Agriculture & field.

## Methodology & caveats
- **Ranking basis differs by segment** and is shown by a colored dot on each card:
  🟢 revenue · 🟡 valuation · 🟣 funding raised · ⚪ estimate. Humanoid / robot-brain / most
  startups have little or no revenue, so they are ranked by valuation or total funding.
- **Numbers are latest-available and approximate.** Cross-segment figures are **not** directly
  comparable (a hardware-maker's revenue vs a startup's valuation). Verify against primary
  sources before any external use.
- **Market-share** figures (where shown) are by value or units from public trackers
  (IFR for industrial robots, IDC for cleaning robots, etc.).
- **Images & demos:** product photos and logos are copyrighted, so nothing is bundled — each
  card links to the company's **official site** for imagery, demos and documents, and leaves an
  image slot you can drop your own licensed assets into. The "Demo" and "Docs / whitepaper"
  links point to the best official destination; where a company has no dedicated public page,
  they default to the official site.

## Sources
Company filings / investor relations, IFR *World Robotics* and IDC market trackers, and
reputable press (TechCrunch, The Robot Report, Dealroom, Sacra, SCMP/kr-asia, etc.), plus
disclosed funding rounds for private valuations.

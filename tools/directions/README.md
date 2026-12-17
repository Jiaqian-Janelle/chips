# Directions tool

Builds https://jiaqian-janelle.github.io/chips/directions/ : what academia and industry are each trying to solve,
from papers (arXiv, OpenAlex), company engineering blogs and newsrooms, trade press and news.

Runs weekly in GitHub Actions (`.github/workflows/directions.yml`, Sundays 14:17 UTC, or "Run workflow" by hand).
The analysis needs the repository secret `ANTHROPIC_API_KEY`. Collected data is kept on the `directions-data` branch.

- `config/sources.json`: sources. `config/taxonomy.json`: the 12 layers. `config/settings.json`: window, limits, models.
- Steps: `python -m directions.collect`, `python -m directions.analyze --yes`, `python -m directions.build`, `python -m directions.check`.
- Offline test: `DIRECTIONS_FAKE_LLM=1 python3 tests/test_offline.py`.

The private opportunities report is not produced here. It is written by the weekly maintenance task and sent to the owner directly.

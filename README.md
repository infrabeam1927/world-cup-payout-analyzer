# World Cup Payout Analyzer

![Preview](assets/og-image.png)

A team-by-team breakdown of FIFA World Cup prize money, comparing Qatar 2022
(32 teams) to the 2026 USA/Canada/Mexico edition (48 teams). Every figure is
computed from actual match results and FIFA's official year-specific prize
structure, not FIFA's nominal bracket assumption.

**Live dashboard:** https://infrabeam1927.github.io/world-cup-payout-analyzer/
*(update this link if GitHub Pages ends up served from a different path or a custom domain)*

## What's here

| Path | What it is |
|---|---|
| `index.html`, `assets/` | The interactive GitHub Pages dashboard: growth case, team-impact analysis, a top-earners leaderboard, a team-by-team earnings explorer with flags, and the full 80-row dataset |
| `WorldCup2022_Results_32Teams.xlsx`, `WorldCup2026_Results_48Teams.xlsx` | Team-by-team, match-by-match results for both tournaments |
| `WCComparison.py` | Standalone script that loads both workbooks, scores every team's payout, and renders the comparison charts in `output/` |
| `WC_Prize_Money_2022_vs_2026.ipynb` | The original Jupyter notebook version of the same analysis |
| `scripts/generate_site_data.py` | Reads the two workbooks and emits `assets/data.js`, the dataset the dashboard runs on |
| `scripts/inject_code_block.py` | Escapes and syntax-highlights `WCComparison.py`, then injects it into `index.html`'s methodology section |
| `scripts/social_card.html` | Source for the Open Graph / Twitter Card preview image (`assets/og-image.png`), rendered at 1200x630 |

## Regenerating the dashboard after a data change

```bash
pip install pandas numpy matplotlib openpyxl

# 1. Recompute charts from the workbooks
python WCComparison.py

# 2. Regenerate assets/data.js from the same workbooks
python scripts/generate_site_data.py

# 3. Re-copy the two chart PNGs the page embeds
cp output/chart_payout_distribution.png output/chart_wins_vs_payout.png assets/charts/

# 4. If WCComparison.py itself changed, re-inject its source into index.html
python scripts/inject_code_block.py
```

Then open `index.html` directly, or serve the folder locally (`python -m http.server`)
to check it in a browser before pushing.

## Data sources

- **Match results:** compiled from FIFA, Yahoo Sports, and World Cup Watch Live,
  team-by-team, match-by-match.
- **Prize tiers:** FIFA Council announcements (April 2022 for Qatar; December
  2025 / April 2026 for the 2026 edition).
- **"Actual computed total"** on the dashboard is a real sum of every team's
  Base Guarantee + Performance Prize from the results data, not FIFA's
  theoretical even-bracket headline number, which assumes a fixed team count
  per tier that real brackets rarely produce exactly.

Not affiliated with or endorsed by FIFA.

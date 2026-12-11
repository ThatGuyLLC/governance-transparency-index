# Filecoin Governance Transparency Index

A monthly index of how openly Filecoin governance work is carried out and documented. Every point is a linked public item from `filecoin-project/FIPs`, `filecoin-project/core-devs` and the network upgrade thread, plus public blog posts and Slack FIP explainers.

**Live:** on the [FIPs dashboard](https://filecoinfoundationweb.github.io/fips-dashboard/gti.html) (unlisted: type `gti` in its search box). It reads `MONTHLY_SCORES` and `data/months.json` from this repo on every rebuild.

## What it measures

| Category | Weight | Max points | Sub-metrics (cap) |
|---|---|---|---|
| Published Governance Artifacts | 25% | 10 | Charter & governance doc updates (2), GitHub announcements (4), FIP status decisions (4) |
| Core Devs Transparency | 25% | 6 | Agenda published before the call (1), recording published (1), decisions & action items in the notes (4) |
| Governance Communications | 20% | 9 | Governance & upgrade updates on GitHub (6), blog posts, FIP explainers & Slack announcements (3) |
| GitHub Activity Index | 30% | 18 | Issues opened or closed (6), PR reviews & review comments (6), FIP lifecycle transitions (6) |

Each category is `min(items, cap) / max points`, and the index is the weighted sum. See `DATA-NOTES.md` for exactly what counts.

## Files

- `collect.py` — pulls the public items from GitHub into `data/items.json` and `data/meetings.json` (needs the GitHub CLI)
- `data/manual.json` — blog posts, public Slack governance posts, meeting-date fixes and months where a Core Devs call was cancelled
- `generate_governance_index.py` — scores each month from the items, writes `data/months.json` and `MONTHLY_SCORES` (read by the [FIPs dashboard](https://filecoinfoundationweb.github.io/fips-dashboard/gti.html)) and a standalone `index.html`
- `templates/` — the standalone page's head/CSS and chart script
- `DATA-NOTES.md` — what counts for each sub-metric

## Updating

1. Run `python3 collect.py`.
2. Add any new blog posts, #fil-gov / #fil-governance-wg posts or cancelled calls to `data/manual.json`.
3. Run `python3 generate_governance_index.py` and commit. The dashboard picks it up on its next rebuild (every 6 hours).

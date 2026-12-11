# Filecoin Governance Transparency Index

A monthly index of how transparently Filecoin governance is run, scored from public activity in `filecoin-project/FIPs` and `filecoin-project/core-devs`, plus public blog posts and Slack FIP explainers.

**Live site:** https://gov-transparency-index-filecoin.netlify.app/

## What it measures

| Category | Weight | Max points | Sub-metrics (cap) |
|---|---|---|---|
| Published Governance Artifacts | 25% | 10 | Charter & governance doc updates (2), GitHub announcement posts (4), FIP decision log / status updates (4) |
| Core Devs Transparency | 25% | 6 | Agenda published (1), meeting recording published (1), decisions & action items documented (4) |
| Governance Communications | 20% | 9 | Gov & network upgrade updates on GitHub (6), public blog posts / FIP explainers (3) |
| GitHub Activity Index | 30% | 18 | Issue updates (6), PR review comments (6), FIP lifecycle transitions (6) |

Each category is `min(actual, cap) / max points`, and the index is the weighted sum.

## Files

- `data/months.json` — the source of truth: points per category for each month, the Core Devs meeting line, and an evidence note per category
- `generate_governance_index.py` — builds `index.html` (and a copy at `governance-index.html`) from the data, and keeps `MONTHLY_SCORES` in sync for the [FIPs dashboard](https://filecoinfoundationweb.github.io/fips-dashboard/gti.html)
- `templates/` — the page's head/CSS and chart script
- `netlify.toml` — Netlify runs the generator and publishes the repo root
- `DATA-NOTES.md` — how the months since Jul 2026 were scored

## Adding a month

1. Add an entry to `data/months.json` (copy the previous month and update the points, meeting line and notes).
2. Run `python3 generate_governance_index.py` and check `index.html` in a browser.
3. Commit the changed files. Netlify rebuilds the site on every push to `master`.

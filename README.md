# Filecoin Governance Transparency Index

A monthly score of how effectively Filecoin governance is run and shown in public:

- whether decisions are recorded correctly and promptly
- whether Core Devs keeps its cadence and documents its calls
- whether the community hears about every decision regularly
- whether the FIP process answers people and keeps work moving

It's a fair grade of the governance team's performance, not a count of activity. Every point links to the public item behind it.

**Live:** on the [FIPs dashboard](https://filecoinfoundationweb.github.io/fips-dashboard/gti.html). The page is unlisted: type `gti` in the dashboard's search box to find it. The dashboard reads `MONTHLY_SCORES` and `data/months.json` from this repo on every rebuild.

## What it measures

| Category | Weight | Max points | Sub-metrics (points) |
|---|---|---|---|
| Published Governance Artifacts | 25% | 10 | Status changes recorded in FIP and README within 7 days (4), status PRs merged within 7 days (4), process and upgrade docs updated in the last 90 days (2) |
| Core Devs Transparency | 25% | 6 | Monthly call held (1), agenda out 5+ days ahead (2), notes and recording up within 7 days (2), decisions recorded (1) |
| Governance Communications | 20% | 9 | An update every week (4), Last Call and Accepted FIPs announced within 7 days (3), something explained to the wider community (2) |
| GitHub Activity Index | 30% | 18 | New FIP PRs answered within 7 days (6), new FIP Discussions answered within 7 days (6), open FIP PRs touched in the last 60 days (6) |

Most sub-metrics are the share of what was due that month. A month with nothing due earns full marks. See `DATA-NOTES.md` for exactly how each sub-metric is measured and what would raise it.

## Files

- `collect.py`: pulls the GitHub record into `data/items.json`, `data/records.json` (every FIP PR and Discussion with its response times) and `data/meetings.json`. Needs the GitHub CLI.
- `data/manual.json`: the team and their tenures, the team's Slack posts, blog posts, Implementers call records, meeting-date fixes and cancelled calls.
- `generate_governance_index.py`: scores each month and writes three outputs:
  - `data/months.json`
  - `MONTHLY_SCORES` (read by the FIPs dashboard)
  - a standalone `index.html`
- `templates/`: the standalone page's head/CSS and chart script.
- `DATA-NOTES.md`: what counts for each sub-metric.

## Updating

1. Run `python3 collect.py`.
2. Add the team's new Slack posts, blog posts, Implementers calls and any cancelled calls to `data/manual.json`. When someone joins or leaves, update `team`.
3. Run `python3 generate_governance_index.py` and commit.

The dashboard picks up the change on its next rebuild, which runs every 6 hours.

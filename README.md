# Filecoin Governance Team Performance Index

A monthly grade for the Filecoin Foundation governance team, based on its own duties:

- stewarding FIPs through Last Call and acceptance
- running the Core Devs cycle
- coordinating network upgrades
- keeping the community informed

Only work done by the team counts, and every point links to a public item in GitHub or the governance Slack channels.

The repository keeps its original name, governance-transparency-index.

**Live:** on the [FIPs dashboard](https://filecoinfoundationweb.github.io/fips-dashboard/gti.html). The page is unlisted: type `gti` in the dashboard's search box to find it. The dashboard reads `MONTHLY_SCORES` and `data/months.json` from this repo on every rebuild.

## What it measures

| Category | Weight | Max points | Sub-metrics |
|---|---|---|---|
| FIP Process Stewardship | 30% | 9 | Last Call & Accepted FIPs announced (3, duty), FIP status PRs the team opened, approved or merged (3, duty), FIP PRs & Discussions worked on (cap 3) |
| Core Devs Cycle | 30% | 5 | Agenda, announcement, recording, notes, recap or follow-up (1 each, duties) |
| Network Upgrade Coordination | 20% | 4 | Upgrade coordination posts, Implementers calls and upgrade announcements (cap 4) |
| Announcements and Repo Upkeep | 20% | 6 | Announcements, weekly updates & blog posts (cap 4), PRs, issues & commits in FIPs and core-devs (cap 2) |

Duties score the share of what was due, with full marks when nothing was due. Activity sub-metrics count items up to a cap. The index is the weighted sum of the four categories. See `DATA-NOTES.md` for exactly what counts and who is on the team.

## Files

- `collect.py`: pulls the GitHub record, with who did each thing, into `data/items.json` and `data/meetings.json`. Needs the GitHub CLI.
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

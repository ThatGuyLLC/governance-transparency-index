# Data notes: January 2025 to November 2026

`governance-data.csv` holds the monthly raw counts that the dashboard scores. July to December 2024 are the original sample rows. The rows from January 2025 on were counted from public sources in December 2026 and scored with the dashboard's existing caps and weights, which did not change.

Each category score is the sum of `min(count, cap)` across its metrics, divided by the sum of the caps. The index weights the categories as follows: Artifacts 30%, Core Devs 35%, Communications 25%, GitHub 10%.

## How each metric was counted

| Metric | Cap | Counted as |
|---|---|---|
| `charter_updates` | 2 | Merged changes to governance charters and process documents: FIP-0001, the FIP editor list and CODEOWNERS, the FIP template, `Governance/` charters (for example the FIP-100 committee charter), and Core Devs membership or cadence changes |
| `gh_announcements` | 4 | New Discussions opened in `filecoin-project/FIPs` |
| `fip_decisions` | 4 | FIP status decisions merged to master: Last Call, Accepted, Final, Withdrawn |
| `agendas` | 1 | Core Devs agenda issues opened in `filecoin-project/core-devs` |
| `summaries` | 1 | Core Devs meeting notes first published in the month, dated by commit (late notes count in the month they appeared) |
| `decisions_ais` | 4 | Decision and action-item lines in the notes published that month: bullets under headings such as Decisions, Next Steps, Action Items, Accepted or Key Dates. Notes #84–86 and #92 were read by hand |
| `network_updates` | 6 | Posts in the network upgrade thread (`filecoin-project/community` Discussion #74), plus non-merge commits to `core-devs` `Network Upgrades/` and `upgrades.json` |
| `public_blogs` | 3 | Public posts about upgrades, FIPs or governance on fil.org, filecoin.io or The Upload, including the governance sections of *Fresh From FF* and the Fil+ monthly updates (listed below) |
| `issue_updates` | 6 | Issues opened or closed in `FIPs` and `core-devs` |
| `review_comments` | 6 | Inline PR review comments in `FIPs` |
| `fip_transitions` | 6 | FIP status decisions plus new FIP or FRC drafts merged |

## Public posts counted (`public_blogs`)

| Month | Posts |
|---|---|
| Jan 2025 | FF 2024 Annual Report (governance section) |
| Feb 2025 | Fresh From FF: February 2025 |
| Mar 2025 | Fresh From FF: March 2025; The Upload: Your Sneak Peek into the NV25 Upgrade |
| Apr 2025 | Fresh From FF: April 2025; Filecoin's NV25 Teep Network Upgrade is Here; FF Quarterly Update: April 2025 |
| May 2025 | Fresh From FF: May 2025; FIL Dev Summit 6 Toronto: Takeaways and Next Steps |
| Jun 2025 | Fresh From FF: June 2025 |
| Jul 2025 | Fresh From FF: July 2025; Filecoin News 113 (NV26 live) |
| Sep 2025 | Fresh From FF: September 2025; Announcing the Filecoin Network v27 Golden Week Upgrade |
| Nov 2025 | Help Us Shape a New Era of Filecoin Governance; Fresh From FF: December 2025 |
| Dec 2025 | Navigating the Future of Filecoin Governance: the Constellation Program; Fil+ December 2025 Monthly Update |
| Jan 2026 | Filecoin in 2025: Year in Review; Filecoin News 120; FF 2025 Annual Report; Fil+ January 2026 Monthly Update |
| Feb 2026 | The 2026 Filecoin Network Strategy |
| May 2026 | Filecoin's NV28 Fire Horse Network Upgrade is Here |
| Jul 2026 | Solstice: Towards a Filecoin Service Economy |
| Oct 2026 | New Products and Reward Mechanics Optimize the Filecoin Network; Solstice: A New Reward Mechanism for the Filecoin Network |

## Caveats

- **2024 rows:** the 2024 rows are the original sample data. Their exact counting rules were not recorded, so the 2025–2026 counts follow the metric names and caps above and may not match the 2024 method exactly.
- **Public posts:** `public_blogs` covers only posts a web search found. Posts on Slack, X or other channels without a public archive are not counted, so months with none listed may be undercounted.
- **Months with no Core Devs call:** a month with no call and no notes published scores 0 for Core Devs. This applies to Apr–Jul 2025 and Jun 2026; the notes for call #92 (Jun 30) were published in July.
- **`generate_governance_index.py`:** this script keeps `MONTHLY_SCORES` in step with the CSV. The FIPs dashboard reads `MONTHLY_SCORES` from here.

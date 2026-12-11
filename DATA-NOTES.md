# Data notes

## What the index measures

How openly Filecoin governance work is carried out and documented: whether proposals, decisions, Core Devs calls and network upgrades leave a public record that people can follow. It measures process transparency. It does not judge whether individual decisions were right.

## How a month is scored

Every point is one public item, and each month's breakdown links to the items behind it. Each sub-metric is capped, so a burst of activity in one area can't inflate the score.

| Category (weight) | Sub-metric (cap) | Counted from |
|---|---|---|
| Artifacts (25%) | Charter & governance doc updates (2) | Merged FIPs PRs that change FIP-0001, `Governance/`, CODEOWNERS (the editor list), `templates/`, `proposing.md`, `mission.md` or the agent guide; core-devs commits that change the Core Devs list or meeting cadence |
| | GitHub announcements (4) | New FIPs Discussions; posts in the network upgrade thread (`filecoin-project/community` Discussion #74) |
| | FIP status decisions (4) | Each `status:` change in a FIP or FRC merged to FIPs `master` |
| Core Devs (25%) | Agenda published (1) | The call's agenda issue, posted before the call |
| | Recording published (1) | A public recording link in the core-devs README |
| | Decisions & action items (4) | Lines under decision, outcome, next-step or action-item headings in that call's notes |
| Communications (20%) | Governance & upgrade updates on GitHub (6) | Network upgrade thread posts; core-devs commits (notes, upgrade docs, README) |
| | Blog posts, FIP explainers & Slack announcements (3) | Posts on fil.org / filecoin.io / The Upload about governance, FIPs or upgrades (`public_blogs`), and governance-team posts in Slack: #fil-gov, #fil-fips, #fil-implementers, #fil-governance-wg and the members-only #fil-core-devs. Counted posts are FIP one-pagers, Last Call and Accepted notices, Core Devs agendas and recaps, upgrade timelines, weekly updates, and call and forum announcements (`slack_posts`, pulled read-only). Thread replies and side conversations aren't counted |
| GitHub (30%) | Issues opened or closed (6) | Issues in FIPs and core-devs |
| | PR reviews & review comments (6) | Reviews and inline comments on FIPs PRs by someone other than the author |
| | FIP lifecycle transitions (6) | Status changes plus new FIP and FRC drafts merged |

The index is the weighted sum of the four categories. The headline also shows a 3-month average, which evens out the quiet months between network upgrades.

## Core Devs months

- A month with a call earns the agenda, recording and decision points from that call.
- A month without a call earns the agenda point if the next call's agenda was posted that month.
- When a call is cancelled or not scheduled, Core Devs is left out of that month and the other weights are rescaled, so the month isn't marked down for it. The reason is recorded in `data/manual.json` (`excluded`). This currently covers April 2025 (slot cancelled during the governance handover), July 2025 (skipped for the US holiday with no agenda topics), September 2026 (cancelled) and December 2026 (holidays); each is recorded in #fil-core-devs.

## Files and refreshing

- `collect.py` pulls the GitHub items into `data/items.json` and the Core Devs calls into `data/meetings.json`. It needs the GitHub CLI.
- `data/manual.json` holds what GitHub can't show: blog posts and public Slack governance posts (with links), meeting-date corrections, exclusions, and decisions read by hand where notes don't use headings.
- `generate_governance_index.py` scores every month, writes `data/months.json` (points plus the linked items) and `MONTHLY_SCORES`, and builds a standalone `index.html`. The FIPs dashboard reads `MONTHLY_SCORES` and `data/months.json`.

To refresh: run `python3 collect.py`, add any new blog posts, Slack governance posts or exclusions to `data/manual.json`, then run `python3 generate_governance_index.py` and commit.

## Known gaps

- **Blog posts and Slack posts:** these are listed by hand, so a post that isn't added to `data/manual.json` doesn't count. A post shared to several channels counts once per channel, because each reaches a different audience. #fil-chinese translations aren't counted. #fil-core-devs is members-only, so its links open only for Core Devs. Slack message links open only for workspace members.
- **Core Devs #80 and #81 (May and June 2025):** these have agendas but no public notes or recording, so they score only the agenda point.
- **Earlier hand-scored version:** all months were rescored from linked items in December 2026, so they differ from the hand-scored version previously on the standalone site.

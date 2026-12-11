# Data notes

## What the index measures

How well the Filecoin Foundation governance team carries out its own duties each month: stewarding FIPs through Last Call and acceptance, running the Core Devs cycle, coordinating network upgrades, and keeping the community informed. It works like a performance review for the department.

- **Only the team's work counts.** Work by FIP authors, editors and implementers neither adds to the score nor takes away from it. For example, a FIP someone else writes doesn't count, and neither does a release someone else ships.
- **It doesn't judge outcomes.** It doesn't say whether individual decisions were right.

## Who counts as the team

`team` in `data/manual.json` lists each person, their GitHub login and Slack ID, and the months they held the role. A person's work counts only for those months.

| Person | Role | Months | GitHub |
|---|---|---|---|
| Kaitlin Beegle | Governance team | Jul 2024 – Dec 2024 | kaitlin-beegle |
| Kelechukwu (Lucky) Nwachukwu | Governance Program Manager | Jul 2024 – Mar 2025 | luckyparadise |
| Danny O'Brien | Acting head of governance | Dec 2024 – Aug 2025 | dannyob |
| Tanisha Katara | Governance team (ran Core Devs) | Apr 2025 – Feb 2026 | Tanisha-fil |
| Michael Madoff | Head of Governance | Aug 2025 – | none on file (Slack only) |
| Christian Taylor | Governance PM | Feb 2026 – | ThatGuyLLC |

Michael's work counts through his Slack posts. Add his GitHub login to `team` and his GitHub activity will count too.

## How a month is scored

There are two kinds of sub-metric:

- **Duties** score the share of what was due that month. A month with nothing due earns full marks, so a quiet month isn't marked down.
- **Activity** sub-metrics count linked items up to a cap, so a burst of posts can't inflate the score.

Each month's breakdown lists the items behind every sub-metric. Duties are marked ✓ (done) or ✗ (missed).

| Category (weight) | Sub-metric (points) | Kind | Counted from |
|---|---|---|---|
| FIP process (30%) | Last Call & Accepted FIPs announced (3) | Duty | Every FIP whose status changed to Last Call or Accepted that month should have a team announcement within 21 days either side of the merge. The announcement must name the FIP and match the step ("Last Call"/"enters" for Last Call; "Accepted"/"passed Last Call" for Accepted). Valid announcements are Slack notices, one-pagers and summaries, posts in the FIP's Discussion, and posts in the upgrade thread |
| | FIP status PRs the team opened, approved or merged (3) | Duty | Every merged PR that moves a FIP to Last Call, Accepted, Final, Rejected, Withdrawn, Deferred or Superseded. Merging a new draft is the author's step, so it doesn't count |
| | FIP PRs & Discussions the team worked on (cap 3) | Activity | Distinct FIPs PRs and Discussions where the team reviewed, commented, opened a PR or posted |
| Core Devs (30%) | Agenda published (1) | Duty | The call's agenda issue, opened by the team before the call |
| | Call announced (1) | Duty | A team Slack post about the call in the 21 days before it |
| | Recording published (1) | Duty | A public recording link in the core-devs README |
| | Notes published (1) | Duty | The call's notes file in core-devs |
| | Recap or follow-up (1) | Duty | Within 30 days after the call, either a team Slack post sharing the recap, recording or notes, or a team comment on the agenda issue |
| Upgrades (20%) | Upgrade coordination (cap 4) | Activity | Any of the following by the team: posts in the network upgrade thread (`filecoin-project/community` #74); upgrade planning Discussions and posts in core-devs; Slack posts on scope, timelines, code freeze, releases and naming; upgrade announcement blog posts; and Implementers call records (`implementers_calls`) |
| Announcements (20%) | Announcements, weekly updates & blog posts (cap 4) | Activity | Team Slack posts that aren't Last Call or Accepted notices (weekly updates, working-group agendas, forums, tooling, FIP one-pagers and summaries), plus governance blog posts the department published or coordinated |
| | PRs, issues & commits (cap 2) | Activity | PRs and issues the team opened, and commits the team made, in FIPs and core-devs |

A category's score is its points ÷ its maximum points. The index is the weighted sum of the four categories. The headline also shows a 3-month average.

## Core Devs months

- **A month with a call** is scored on that call's five duties.
- **A month whose call moved into the next month** is scored only on preparing that call: the agenda is ready and the call is announced. Recording, notes and follow-up aren't due that month. This applies to Jul 2024, Oct 2024 and Jul 2026.
- **A month whose call was cancelled** leaves Core Devs out, and the other weights are rescaled. Each cancellation is recorded in #fil-core-devs and listed in `data/manual.json` under `excluded`:
  - Jan 2025 (holidays)
  - Apr 2025 (during the governance handover)
  - Jul 2025 (US holiday, no agenda topics)
  - Sep 2026
  - Dec 2026 (holidays)

## Files and refreshing

- **`collect.py`** pulls the GitHub record into `data/items.json` and the calls into `data/meetings.json`. It keeps who did each thing, so changing `team` needs no new collection. It needs the GitHub CLI.
- **`data/manual.json`** holds everything else:
  - `team`
  - the team's Slack posts, pulled read-only from Slack
  - blog posts. Posts marked `not_counted` stay on record but don't score; examples are Fil+ updates, Filecoin News, annual reports and posts by FIP authors.
  - Implementers call records
  - meeting-date fixes
  - exclusions
- **`generate_governance_index.py`** does the rest:
  - scores every month
  - writes `data/months.json`, which holds the points, each sub-metric's points and the linked items
  - writes `MONTHLY_SCORES`
  - builds a standalone `index.html`

  The FIPs dashboard reads `MONTHLY_SCORES` and `data/months.json`.

## Known gaps

- **Work without a public link can't be scored.** This includes Implementers calls, which have no public record yet, DMs, and meetings with no notes. If you add Implementers calls to `implementers_calls` with a link, they count under Upgrades.
- **Slack posts are listed by hand.** A post that isn't in `data/manual.json` doesn't count. Thread replies aren't counted, and neither are #fil-chinese translations.
  - A post shared to several channels counts once per channel.
  - Slack links open only for workspace members; #fil-core-devs links open only for Core Devs.
- **Post types are sorted by title.** Notices, Core Devs posts, upgrade posts and announcements are told apart by the title each post is listed under. If a post lands in the wrong bucket, rename it in `data/manual.json`.
- **Core Devs #80 and #81 (May and June 2025)** have agendas but no public notes or recording, so those duties score as missed.

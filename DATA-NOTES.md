# Data notes

## What the index measures

How effectively Filecoin governance is run and shown in public, month by month:

- whether decisions are recorded correctly and promptly
- whether Core Devs keeps its cadence and documents its calls
- whether the community hears about every decision on a regular rhythm
- whether the FIP process answers people and keeps work moving

Running that process is the governance team's job, so this is a fair grade of the team's performance. A perfect score isn't the goal.

No sub-metric counts volume. More posts or PRs don't raise a score on their own: ten posts in one week earn the same as one. Each sub-metric measures one of these:

- timeliness (within 7 days)
- cadence (every week, every month)
- coverage (every decision)
- responsiveness (every new PR or Discussion)

Most sub-metrics are the share of what was due that month. A month with nothing due earns full marks.

## How a month is scored

Each month's breakdown lists what was checked, with a link for each item:

- ✓ means met
- ~ means partly met
- ✗ means missed

| Category (weight) | Sub-metric (points) | How it's measured | To raise it |
|---|---|---|---|
| Artifacts (25%) | Status changes recorded in FIP and README (4) | Share of FIP status changes merged this month whose README row was updated within 7 days | Update the README table in the same PR as the status line |
| | Status PRs merged within 7 days (4) | Share of status-change PRs merged this month within 7 days of opening | Chase editor approvals so status PRs merge within a week |
| | Process and upgrade docs current (2) | The team last updated FIP-0001, templates, CODEOWNERS or the editor list, the agent guide, the core-devs README or Core Devs list, or an upgrade doc ≤90 days before month end. 1 point if ≤180 days | Refresh one of these at least once a quarter |
| Core Devs (25%) | Monthly call held (1) | A call took place this month | Hold it, or cancel it with a notice (the month is then excluded) |
| | Agenda lead time (2) | Days between the first agenda (issue or Slack post) and the call. 5 or more days scores 2 points; 1–4 days scores 1 | Open the agenda issue at least 5 days ahead |
| | Notes and recording up promptly (2) | Days from the call to the first commit or recap that publishes them. Within 7 days scores 2 points; within 21 scores 1. Missing notes or recording scores 0 | Commit notes and the recording link within a week |
| | Decisions recorded (1) | The notes have a decisions, outcomes or action-items section | End the notes with one |
| Communications (20%) | Weekly cadence (4) | Share of weeks (days 1–7, 8–14, 15–21, 22–end) with at least one team update. Updates include Slack posts, posts in the upgrade thread or FIPs/core-devs Discussions, and blog posts | Post something every week |
| | FIP decisions announced (3) | Share of Last Call and Accepted changes with a team announcement within 7 days | Post the notice within a week of the status change |
| | Explained to the wider community (2) | At least one one-pager, summary, forum, recording or blog post this month | Publish one explainer a month |
| GitHub (30%) | New FIP PRs answered (6) | Share of FIP PRs opened this month that got a review or comment from someone other than the author within 7 days. A merge within 7 days also counts. Bots don't count | Make sure each new PR gets a first response within a week |
| | New FIP Discussions answered (6) | Share of FIP Discussions opened this month with a reply from someone other than the author within 7 days | Reply, or route the Discussion to someone who can |
| | Backlog kept moving (6) | Share of open FIP PRs at month end with a review or comment in the last 60 days | Ping, review or close PRs before they go 60 days idle |

A category scores its points ÷ its maximum, and the index is the weighted sum. The headline also shows a 3-month average.

## Whose work counts

Some things count only when the governance team did them:

- announcements
- weekly updates
- explainers
- process-doc updates

The team and each person's months are listed in `team` in `data/manual.json`:

| Person | Months |
|---|---|
| Kaitlin Beegle | Jul 2024 – Dec 2024 |
| Lucky Nwachukwu | Jul 2024 – Mar 2025 |
| Danny O'Brien | Dec 2024 – Aug 2025 |
| Tanisha Katara | Apr 2025 – Feb 2026 |
| Michael Madoff | Aug 2025 – now (Slack only; GitHub login not on file) |
| Christian Taylor | Feb 2026 – now |

GitHub responsiveness and status PRs count whoever acts: an editor, a reviewer or the team. The team's job is to make sure someone does.

## Core Devs months

- **A month with a call** is scored on that call.
- **A month whose call slipped into the next month** loses only the "call held" point. This applies to Jul 2024, Oct 2024 and Jul 2026.
- **A month whose call was cancelled** with a notice in #fil-core-devs leaves Core Devs out, and the other weights are rescaled. These months are listed under `excluded` in `data/manual.json`:
  - Jan 2025 (holidays)
  - Apr 2025 (governance handover)
  - Jul 2025 (US holiday)
  - Sep 2026
  - Dec 2026 (holidays)

## Files and refreshing

- **`collect.py`** pulls the GitHub record into three files. It needs the GitHub CLI.
  - `data/items.json`: who did what, by month.
  - `data/records.json`: every FIP PR and Discussion, with when it was opened, closed and merged, every non-author response and README updates.
  - `data/meetings.json`: Core Devs calls, agendas and decisions in the notes.
- **`data/manual.json`** holds:
  - `team`
  - the team's Slack posts, pulled read-only
  - blog posts (posts marked `not_counted` don't score)
  - Implementers call records
  - meeting-date fixes
  - exclusions
- **`generate_governance_index.py`** scores every month and writes `data/months.json` (points, each sub-metric's points and the items checked) and `MONTHLY_SCORES`. It also builds `index.html`. The FIPs dashboard reads `MONTHLY_SCORES` and `data/months.json`.

To refresh:

1. Run `python3 collect.py`.
2. Add the team's new Slack posts, blog posts and any cancelled calls to `data/manual.json`.
3. Run `python3 generate_governance_index.py`.
4. Commit.

## Known gaps

- **Some work has no public link.** DMs and Implementers calls with no record can't be scored.
- **Slack posts are listed by hand.** A post that isn't in `data/manual.json` doesn't count toward weekly cadence or announcements.
- **Slack links are members-only.** They open only for workspace members, and #fil-core-devs links open only for Core Devs.
- **Some responses aren't seen.** Replies nested under a Discussion comment and authors' own commits to a PR aren't counted, so a PR where only the author pushed changes can look idle.
- **Publish dates are estimated.** Notes and recordings are dated by the first core-devs commit or Slack recap that mentions the call number.

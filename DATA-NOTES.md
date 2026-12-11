# Data notes

## Where the months come from

- **Jul 2024 – Jun 2026** are the scores and evidence notes published on the live site (last generated 2026-07-13), copied into `data/months.json` unchanged. Rebuilding from this repo reproduces that page.
- **Jul 2026 – Dec 2026** (December through Dec 11) were scored in December 2026 with the same caps and weights, from the sources below.

## How Jul – Dec 2026 were counted

| Sub-metric | Counted from |
|---|---|
| Charter & governance doc updates | Merged changes to FIP-0001, the FIP editor list / CODEOWNERS, Governance charters, and Core Devs membership or cadence |
| GitHub announcement posts | New Discussions in `filecoin-project/FIPs` and posts in the network upgrade thread (`filecoin-project/community` Discussion #74) |
| FIP decision log / status updates | FIP status changes merged to FIPs `master` (Last Call, Accepted, Final) and new FIPs/FRCs logged |
| Agenda / recording | The Core Devs agenda issue and the recording link in the core-devs README |
| Decisions & action items | The Decision sections in that month's Core Devs notes |
| Gov & network upgrade updates on GitHub | Discussion #74 posts, core-devs `Network Upgrades/` and `upgrades.json` commits, new governance Discussions |
| Public blogs / FIP explainers | Posts on filecoin.io / fil.org about upgrades and FIPs, and FIP one-pagers shared on Slack |
| Issue updates | Issues opened or closed in FIPs and core-devs |
| PR review comments | Inline review comments on FIPs PRs |
| FIP lifecycle transitions | FIP status changes plus new FIP/FRC drafts merged |

| Month | Artifacts | Core Devs | Comms | GitHub | Index |
|---|---|---|---|---|---|
| Jul 2026 | 0/10 | 1/6 | 1/9 | 7/18 | 18.1% |
| Aug 2026 | 5/10 | 6/6 | 0/9 | 11/18 | 55.8% |
| Sep 2026 | 7/10 | excluded | 3/9 | 8/18 | 50.0% |
| Oct 2026 | 9/10 | 6/6 | 8/9 | 10/18 | 82.0% |
| Nov 2026 | 6/10 | 6/6 | 3/9 | 16/18 | 73.3% |
| Dec 2026 (to Dec 11) | 6/10 | excluded | 7/9 | 5/18 | 51.9% |

## Excluded categories

The September 2026 Core Devs call was cancelled, and no call is scheduled in December 2026 because of the holidays, so Core Devs is excluded for those months (`"excluded"` in `data/months.json`) rather than scored 0. The index for those months is the weighted sum of the other three categories divided by their weights (0.75).

## Caveats

- **Slack and social posts:** these have no public archive, so Communications may be undercounted. Aug and Sep 2026 found no blog post or Slack explainer.
- **Nov 2026 explainer:** the one explainer counted for Nov 2026 is the FIP-0119 one-pager. Edit `data/months.json` if more explainers went out.
- **Months with no Core Devs call:** Jul 2026 had no call and scores 0 on Core Devs apart from the agenda posted for the Aug 5 call. Sep and Dec 2026 are excluded instead (see above).

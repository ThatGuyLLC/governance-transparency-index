#!/usr/bin/env python3
"""
Builds the Filecoin Governance Transparency Index site (index.html).

HOW TO ADD A MONTH
    1. Add the month to data/months.json: points per category, the meeting line,
       and a short evidence note per category (see the existing months).
    2. Run: python3 generate_governance_index.py
       This rewrites index.html (served by Netlify) and governance-index.html,
       and refreshes MONTHLY_SCORES below, which the FIPs dashboard reads.
    3. Commit all changed files.

Scoring: each category is min(actual, cap) / max points, and the index is the
weighted sum of the four categories (weights below).
"""

import datetime
import json
import math
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent

# =============================================================================
# CATEGORIES (weights must sum to 1.0)
# =============================================================================
CATEGORIES = [
    {
        "id": "artifacts",
        "name": "Published Governance Artifacts",
        "short": "Artifacts",
        "label": "Artifacts",
        "weight": 0.25,
        "max": 10,
        "color": "#0891b2",
        "description": "Charter/governance doc updates, GH announcements, FIP decision log updates.",
        "denominator": "10 points (2 + 4 + 4)",
        "metrics": [
            "Charter & governance doc updates (cap 2)",
            "GitHub announcement posts (cap 4)",
            "FIP decision log / status updates (cap 4)",
        ],
    },
    {
        "id": "core_devs",
        "name": "Core Devs Transparency",
        "short": "Core Devs",
        "label": "Core Devs",
        "weight": 0.25,
        "max": 6,
        "color": "#7c3aed",
        "description": "Agenda published, meeting recording published (YouTube or danny.spesh.com), decisions documented.",
        "denominator": "6 points (1 + 1 + 4)",
        "metrics": [
            "Agenda published (cap 1)",
            "Meeting recording published publicly (cap 1)",
            "Decisions & action items documented (cap 4)",
        ],
    },
    {
        "id": "comms",
        "name": "Governance Communications",
        "short": "Communications",
        "label": "Comms",
        "weight": 0.20,
        "max": 9,
        "color": "#ea580c",
        "description": "Gov & network upgrade updates on GitHub, public blog posts and FIP explainers.",
        "denominator": "9 points (6 + 3)",
        "metrics": [
            "Gov & network upgrade updates on GitHub (cap 6)",
            "Public blog posts / FIP explainers on Slack (cap 3)",
        ],
    },
    {
        "id": "github",
        "name": "GitHub Activity Index",
        "short": "GitHub",
        "label": "GitHub",
        "weight": 0.30,
        "max": 18,
        "color": "#059669",
        "description": "Issue updates, PR review comments, FIP lifecycle transitions.",
        "denominator": "18 points (6 + 6 + 6)",
        "metrics": [
            "Issue updates — both repos (cap 6)",
            "PR review comments (cap 6)",
            "FIP lifecycle transitions (cap 6)",
        ],
    },
]

# =============================================================================
# MONTHLY_SCORES — generated from data/months.json by this script; do not edit
# by hand. Ratios between 0 and 1; None means the category was excluded that
# month and the other weights are rescaled. The FIPs dashboard reads this block.
# =============================================================================
MONTHLY_SCORES = {
    # BEGIN GENERATED
    "2024-07": {"artifacts": 0.400, "core_devs": 0.167, "comms": 0.333, "github": 0.444},
    "2024-08": {"artifacts": 0.500, "core_devs": 0.833, "comms": 0.556, "github": 0.556},
    "2024-09": {"artifacts": 0.400, "core_devs": 0.833, "comms": 0.444, "github": 0.667},
    "2024-10": {"artifacts": 0.600, "core_devs": 0.000, "comms": 0.556, "github": 0.778},
    "2024-11": {"artifacts": 0.600, "core_devs": 0.833, "comms": 0.556, "github": 0.611},
    "2024-12": {"artifacts": 0.400, "core_devs": 0.833, "comms": 0.444, "github": 0.444},
    "2025-01": {"artifacts": 0.300, "core_devs": 0.167, "comms": 0.222, "github": 0.389},
    "2025-02": {"artifacts": 0.400, "core_devs": 0.833, "comms": 0.444, "github": 0.611},
    "2025-03": {"artifacts": 0.500, "core_devs": 0.667, "comms": 0.444, "github": 0.611},
    "2025-04": {"artifacts": 0.200, "core_devs": 0.000, "comms": 0.111, "github": 0.389},
    "2025-05": {"artifacts": 0.500, "core_devs": 1.000, "comms": 0.444, "github": 0.778},
    "2025-06": {"artifacts": 0.500, "core_devs": 1.000, "comms": 0.556, "github": 0.833},
    "2025-07": {"artifacts": 0.100, "core_devs": 0.000, "comms": 0.222, "github": 0.389},
    "2025-08": {"artifacts": 0.400, "core_devs": 0.833, "comms": 0.667, "github": 0.722},
    "2025-09": {"artifacts": 0.700, "core_devs": 0.833, "comms": 0.778, "github": 0.722},
    "2025-10": {"artifacts": 0.600, "core_devs": 0.833, "comms": 0.667, "github": 0.667},
    "2025-11": {"artifacts": 0.300, "core_devs": 0.667, "comms": 0.444, "github": 0.444},
    "2025-12": {"artifacts": 0.500, "core_devs": 0.833, "comms": 0.556, "github": 0.611},
    "2026-01": {"artifacts": 0.300, "core_devs": 0.667, "comms": 0.444, "github": 0.444},
    "2026-02": {"artifacts": 0.400, "core_devs": 0.833, "comms": 0.444, "github": 0.444},
    "2026-03": {"artifacts": 0.600, "core_devs": 1.000, "comms": 0.556, "github": 0.944},
    "2026-04": {"artifacts": 0.700, "core_devs": 1.000, "comms": 0.778, "github": 1.000},
    "2026-05": {"artifacts": 0.700, "core_devs": 1.000, "comms": 1.000, "github": 0.778},
    "2026-06": {"artifacts": 0.600, "core_devs": 0.833, "comms": 0.889, "github": 0.667},
    "2026-07": {"artifacts": 0.000, "core_devs": 0.167, "comms": 0.111, "github": 0.389},
    "2026-08": {"artifacts": 0.500, "core_devs": 1.000, "comms": 0.000, "github": 0.611},
    "2026-09": {"artifacts": 0.700, "core_devs": None, "comms": 0.333, "github": 0.444},
    "2026-10": {"artifacts": 0.900, "core_devs": 1.000, "comms": 0.889, "github": 0.556},
    "2026-11": {"artifacts": 0.600, "core_devs": 1.000, "comms": 0.333, "github": 0.889},
    "2026-12": {"artifacts": 0.600, "core_devs": None, "comms": 0.778, "github": 0.278},
    # END GENERATED
}

# Core Devs meetings listed in the methodology (meeting, month, agenda issue).
MEETING_CALENDAR = [
    ("#73", "Aug 2024", "#178"), ("#74", "Sep 2024", "#181"), ("#75", "Nov 2024", "#186"),
    ("#76", "Dec 2024", "#188"), ("#77", "Feb 2025", "#190"), ("#78", "Mar 2025", "#192"),
    ("#80", "May 2025", "#195"), ("#81", "Jun 2025", "#197"), ("#82", "Aug 2025", "#199"),
    ("#83", "Sep 2025", "#202"), ("#84", "Oct 2025", "#204"), ("#85", "Nov 2025", "#208"),
    ("#86", "Dec 2025", "#211"), ("#87", "Jan 2026", "#212"), ("#88", "Feb 2026", "#213"),
    ("#89", "Mar 2026", "#214"), ("#90", "Apr 2026", "#215"), ("#91", "May 2026", "#220"),
    ("#92", "Jun 2026", "#222"), ("#93", "Aug 2026", "#223"), ("#94", "Aug 2026", "#225"),
    ("#95", "Oct 2026", "#229"), ("#96", "Nov 2026", "#230"),
]
NO_MEETING_MONTHS = ["Jul 2024", "Oct 2024", "Jan 2025", "Apr 2025", "Jul 2025", "Jul 2026", "Sep 2026 (cancelled; excluded)", "Dec 2026 (holidays; excluded)"]
NOTABLE_EVENTS = [
    ("NV27 mainnet Sep 24, 2025", "2025-09"),
    ("NV28 Fire Horse FIPs accepted", "2026-04"),
    ("NV28 mainnet May 27 2026", "2026-05"),
    ("NV29 Solstice (FIP-0118) mainnet Oct 19, 2026", "2026-10"),
]

FIPS_URL = "https://github.com/filecoin-project/FIPs"
CORE_DEVS_URL = "https://github.com/filecoin-project/core-devs"


# =============================================================================
# COMPUTATION
# =============================================================================
def load_months():
    data = json.loads((ROOT / "data" / "months.json").read_text(encoding="utf-8"))
    months = []
    for key in sorted(data):
        d = data[key]
        pts = d["points"]
        excluded = d.get("excluded", {})
        ratios = {}
        for c in CATEGORIES:
            p = pts[c["id"]]
            if not 0 <= p <= c["max"]:
                raise ValueError(f"{key}: {c['id']} points {p} outside 0..{c['max']}")
            ratios[c["id"]] = None if c["id"] in excluded else p / c["max"]
        # A category excluded for the month (e.g. no Core Devs call scheduled over the
        # holidays) drops out, and the remaining weights are rescaled to sum to 1.
        inc = [c for c in CATEGORIES if ratios[c["id"]] is not None]
        wsum = sum(c["weight"] for c in inc)
        index = sum(c["weight"] * round(ratios[c["id"]], 3) for c in inc) / wsum * 100
        raw_index = sum(c["weight"] * ratios[c["id"]] for c in inc) / wsum * 100
        dt = datetime.date(int(key[:4]), int(key[5:]), 1)
        months.append({"key": key, "date": dt, "points": pts, "ratios": ratios,
                       "partial": d.get("partial"),
                       "excluded": excluded, "index": round(index, 1), "raw_index": raw_index, "meeting": d["meeting"], "notes": d["notes"]})
    return months


def quarters(months):
    out = {}
    for m in months:
        q = f"Q{(m['date'].month - 1) // 3 + 1} {m['date'].year}"
        out.setdefault(q, []).append(m)
    return [(q, ms, round(sum(m["raw_index"] for m in ms) / len(ms), 1)) for q, ms in out.items()]


def pct(v):
    return "—" if v is None else f"{v * 100:.1f}%"


def full(d):
    return d.strftime("%b %Y")


def label(m):
    """Month label, marked when the month is still in progress."""
    return full(m["date"]) + (" (to date)" if m.get("partial") else "")


# =============================================================================
# RENDERING
# =============================================================================
def ring(c, ratio):
    circ = 2 * math.pi * 34
    r = round(ratio or 0, 3)
    on, off = circ * r, circ * (1 - r)
    return (f'<svg width="80" height="80" viewBox="0 0 80 80"><circle cx="40" cy="40" r="34" fill="none" '
            f'stroke="rgba(148,163,184,0.2)" stroke-width="6"/><circle cx="40" cy="40" r="34" fill="none" '
            f'stroke="{c["color"]}" stroke-width="6" stroke-dasharray="{on:.1f} {off:.1f}" '
            f'stroke-dashoffset="{circ / 4:.1f}" stroke-linecap="round"/><text x="40" y="44" text-anchor="middle" '
            f'fill="#e2e8f0" font-size="16" font-weight="700">{"—" if ratio is None else f"{ratio * 100:.1f}"}</text></svg>')


def cat_card(c, ratio):
    metrics = "".join(f"<li>{x}</li>" for x in c["metrics"])
    return (f'<div class="cat-card"><div class="cat-card-header"><div class="cat-dot" style="background:{c["color"]};"></div>'
            f'<div><h3>{c["name"]}</h3><span class="cat-weight" style="color:{c["color"]};">{round(c["weight"] * 100)}% weight</span>'
            f'</div></div><div class="cat-score-ring">{ring(c, ratio)}<span class="cat-max">/ 100</span></div>'
            f'<p class="cat-desc">{c["description"]}</p><details class="cat-metrics"><summary>View metrics</summary>'
            f'<ul>{metrics}</ul><p class="cat-denom">Denominator: {c["denominator"]}</p></details></div>')


def q_cards(qs):
    cards = []
    shown = qs[-4:]
    start = len(qs) - len(shown)
    for i, (q, ms, avg) in enumerate(shown):
        label = q if len(ms) == 3 else f"{q} (to date)"
        delta = ""
        prev = qs[start + i - 1][2] if start + i > 0 else None
        if i > 0 and prev:
            ch = (avg - prev) / prev * 100
            color, arrow = ("#059669", "&#9650;") if ch >= 0 else ("#dc2626", "&#9660;")
            delta = f'<span class="q-delta" style="color:{color};">{arrow} {ch:+.1f}%</span>'
        cards.append(f'<div class="q-card"><div class="q-label">{label}</div><div class="q-score">{avg:.1f}</div>{delta}</div>')
    return "".join(cards)


def checkmath(m):
    ex = m["excluded"]
    inc = [c for c in CATEGORIES if c["id"] not in ex]
    tags = "".join(
        f'<span class="cm-tag" style="background:{c["color"]}22;color:{c["color"]};">{c["label"]}: '
        + ("excluded" if c["id"] in ex else f'{m["points"][c["id"]]}/{c["max"]}') + '</span>'
        for c in CATEGORIES)
    a = " + ".join(f'{c["weight"]:.2f}×({m["points"][c["id"]]}/{c["max"]})' for c in inc)
    b = " + ".join(f'{c["weight"]:.2f}×{m["ratios"][c["id"]]:.3f}' for c in inc)
    if ex:
        wsum = sum(c["weight"] for c in inc)
        a, b = f"({a}) ÷ {wsum:.2f}", f"({b}) ÷ {wsum:.2f}"
    style = ' style="color:rgb(100,116,139);"' if m["meeting"].get("muted") else ""

    def cell(c):
        if c["id"] in ex:
            pts, note = "Excluded", f'{ex[c["id"]]} — left out of this month\'s index'
        else:
            pts = f'{m["points"][c["id"]]}/{c["max"]} pts → {pct(m["ratios"][c["id"]])}'
            note = m["notes"][c["id"]]
        return (f'<div class="cm-cell"><div class="cm-cell-label" style="color:{c["color"]};">{c["label"]} ({round(c["weight"] * 100)}%)</div>'
                f'<div class="cm-cell-pts">{pts}</div><div class="cm-cell-note">{note}</div></div>\n')
    cells = "".join(cell(c) for c in CATEGORIES)
    return (f'<details class="cm-month"><summary><span>{label(m)} &mdash; <strong>{m["index"]:.1f}%</strong></span>'
            f'<span class="cm-tags">{tags}</span></summary>\n'
            f'<div class="cm-formula">Index = {a} = {b} = {m["index"]:.1f}%</div>\n<div class="cm-body">\n'
            f'<div class="cm-meeting"{style}>{m["meeting"]["html"]}</div>\n<div class="cm-grid">\n{cells}</div>\n'
            f'<p style="font-size:11px;color:rgb(71,85,105);margin-top:6px;">Sources: <a class="cm-link" href="{FIPS_URL}" '
            f'target="_blank">filecoin-project/FIPs ↗</a> &nbsp;·&nbsp; <a class="cm-link" href="{CORE_DEVS_URL}" '
            f'target="_blank">filecoin-project/core-devs ↗</a></p>\n</div></details>\n')


def methodology(months):
    first, last = full(months[0]["date"]), full(months[-1]["date"])
    by_key = {m["key"]: m for m in months}
    w = {c["id"]: c["weight"] for c in CATEGORIES}
    cal = ", ".join(f"{n} {mo} ({iss})" for n, mo, iss in MEETING_CALENDAR)
    events = ", ".join(f'{t} ({full(by_key[k]["date"])} score: {by_key[k]["index"]:.1f}%)' for t, k in NOTABLE_EVENTS if k in by_key)
    issues = sorted(int(i[1:]) for _, _, i in MEETING_CALENDAR)
    return f"""<details class="methodology">
    <summary>Methodology &amp; Data Sources</summary>
    <div class="method-body">
      <h4>Scoring Formula</h4>
      <p><code>Index = {w['artifacts']:.2f} &times; Artifacts + {w['core_devs']:.2f} &times; CoreDevs + {w['comms']:.2f} &times; Comms + {w['github']:.2f} &times; GitHub</code></p>
      <p>Each category = <code>min(actual, cap) &divide; denominator</code>. Anti-spam caps prevent gaming.</p>
      <h4>Categories</h4>
      <p><strong>Artifacts ({w['artifacts']:.0%}, max 10 pts):</strong> Charter/governance doc updates (cap 2) + GH announcements (cap 4) + FIP decision log updates (cap 4).</p>
      <p><strong>Core Devs ({w['core_devs']:.0%}, max 6 pts):</strong> Agenda published (cap 1) + Meeting recording published (cap 1) + Decisions &amp; Action Items (cap 4). Months with no meeting score 0 on all three sub-metrics unless an agenda was published for a future meeting. When no call is scheduled for a known reason (for example the December holidays), Core Devs is excluded for that month instead and the other weights are rescaled. Recordings were on YouTube for meetings #73&ndash;#81; from #82 (Aug 2025) onward they are hosted on danny.spesh.com, and from #92 also on Filecoin (IPFS links in the core-devs README).</p>
      <p><strong>Communications ({w['comms']:.0%}, max 9 pts):</strong> Gov &amp; network upgrade updates on GitHub (cap 6) + Public blogs / FIP explainers (cap 3). Includes FIP one-pager explainers published on Slack.</p>
      <p><strong>GitHub Activity ({w['github']:.0%}, max 18 pts):</strong> Issue updates (cap 6) + PR review comments (cap 6) + FIP lifecycle transitions (cap 6).</p>
      <h4>Data Source: Live GitHub</h4>
      <p>All months scored from <code>filecoin-project/FIPs</code> and <code>filecoin-project/core-devs</code> GitHub activity: merged PRs, agenda issues (#{issues[0]}&ndash;#{issues[-1]} verified), public recordings, FIP status transitions, and governance documentation, plus public blog posts and Slack FIP explainers for Communications. Month data lives in <code>data/months.json</code> in the GitHub repo.</p>
      <h4>Meeting Calendar ({first} &ndash; {last})</h4>
      <p>Core Devs meetings confirmed from GitHub issue numbers: {cal}. No meetings: {", ".join(NO_MEETING_MONTHS)}.</p>
      <h4>Notable Events</h4>
      <p>{events}. No-meeting months score lower on Core Devs ({w['core_devs']:.0%} weight).</p>
    </div>
  </details>
"""


def render(months):
    latest = months[-1]
    lf = label(latest)
    qs = quarters(months)
    head = (ROOT / "templates" / "head.html").read_text(encoding="utf-8")
    charts = (ROOT / "templates" / "charts.js").read_text(encoding="utf-8")
    cats = "".join(cat_card(c, latest["ratios"][c["id"]]) for c in CATEGORIES)
    rows = "".join(
        f'<tr><td>{label(m)}</td>' + "".join(f'<td>{pct(m["ratios"][c["id"]])}</td>' for c in CATEGORIES)
        + f'<td><strong>{m["index"]:.1f}%</strong></td></tr>' for m in reversed(months))
    data = {
        "months": [m["date"].strftime("%b '%y") for m in months],
        "monthsFull": [full(m["date"]) for m in months],
        "indexScores": [m["index"] for m in months],
        "categories": [{"id": c["id"], "name": c["name"], "short": c["short"], "weight": c["weight"], "color": c["color"],
                        "scores": [None if m["ratios"][c["id"]] is None else round(m["ratios"][c["id"]] * 100, 1) for m in months]} for c in CATEGORIES],
    }
    today = datetime.date.today().isoformat()
    return f"""{head}<body>
<div class="page">
  <div class="header">
    <h1>Governance Transparency Index</h1>
    <div class="subtitle">Filecoin Protocol &middot; Live GitHub Data</div>
  </div>
  <div class="hero">
    <div class="hero-label">Overall Index Score &mdash; {"Current Month (in progress)" if latest.get("partial") else "Latest Complete Month"}</div>
    <div class="hero-score">{latest["index"]:.1f}</div>
    <div class="hero-max">OUT OF 100</div>
    <div class="hero-month">{lf}</div>
  </div>
  <div class="q-row">{q_cards(qs)}</div>
  <div class="section">
    <div class="section-title">Score Trend</div>
    <div class="chart-row">
      <div class="chart-box"><h3>Category Breakdown &mdash; {lf}</h3><canvas id="radarChart"></canvas></div>
      <div class="chart-box"><h3>Overall Index Trend &mdash; {full(months[0]["date"])} to {lf}</h3><canvas id="trendChart"></canvas></div>
    </div>
  </div>
  <div class="section">
    <div class="section-title">Score Components &mdash; {lf}</div>
    <div class="cat-grid">{cats}</div>
  </div>
  <div class="simulator">
    <div class="sim-header"><div><h3>Weight Simulator</h3><p>Adjust category weights to explore how different priorities affect the score</p></div></div>
    <div class="sim-result"><div class="sim-result-score" id="sim-score">{latest["index"]:.1f}</div><div class="sim-result-label">Custom Score for {lf}</div></div>
    <div class="sim-sliders" id="sim-sliders"></div>
  </div>
  <div class="section">
    <div class="section-title">Category Performance Over Time</div>
    <div class="chart-box"><canvas id="areaChart"></canvas></div>
  </div>
  <div class="section">
    <div class="section-title">Full Data &mdash; {lf} to {full(months[0]["date"])} (all from GitHub)</div>
    <div style="overflow-x:auto;"><table class="data-table"><tr><th>Month</th><th>Artifacts</th><th>Core Devs</th><th>Communications</th><th>GitHub</th><th>Index</th></tr>{rows}</table></div>
  </div>
  <details class="checkmath">
    <summary>🔢 Check My Math &mdash; Monthly Calculation Breakdown</summary>
    <div class="cm-months">

{chr(10).join(checkmath(m) for m in reversed(months))}
    </div>
  </details>
  {methodology(months)}  <div class="footer">
    <p>Governance Transparency Index &middot; Live GitHub Data</p>
    <p class="update-note">Last generated: {today} &middot; Source: filecoin-project/FIPs + core-devs &middot; Latest month: {lf}</p>
  </div>
</div>
<script>
const DATA = {json.dumps(data)};
{charts}</script>
</body></html>
"""


def write_scores(months):
    """Refresh the MONTHLY_SCORES block in this file so it matches data/months.json."""
    path = Path(__file__)
    src = path.read_text(encoding="utf-8")
    body = "".join(
        f'    "{m["key"]}": {{' + ", ".join(f'"{c["id"]}": ' + ("None" if m["ratios"][c["id"]] is None else f'{m["ratios"][c["id"]]:.3f}') for c in CATEGORIES) + "},\n"
        for m in months)
    new = re.sub(r"(    # BEGIN GENERATED\n).*?(    # END GENERATED\n)", lambda mo: mo.group(1) + body + mo.group(2), src, flags=re.S)
    if new != src:
        path.write_text(new, encoding="utf-8")
        print("Updated MONTHLY_SCORES in generate_governance_index.py")


def main():
    assert abs(sum(c["weight"] for c in CATEGORIES) - 1) < 1e-9, "weights must sum to 1"
    months = load_months()
    page = render(months)
    for name in ("index.html", "governance-index.html"):
        (ROOT / name).write_text(page, encoding="utf-8")
    write_scores(months)
    print(f"Generated index.html: {len(months)} months, latest {full(months[-1]['date'])} = {months[-1]['index']:.1f}%")


if __name__ == "__main__":
    main()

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
import html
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
    "2024-07": {"artifacts": 0.500, "core_devs": 0.167, "comms": 0.556, "github": 0.444},
    "2024-08": {"artifacts": 0.900, "core_devs": 1.000, "comms": 0.667, "github": 0.889},
    "2024-09": {"artifacts": 0.900, "core_devs": 1.000, "comms": 0.778, "github": 0.889},
    "2024-10": {"artifacts": 0.400, "core_devs": 0.000, "comms": 1.000, "github": 0.444},
    "2024-11": {"artifacts": 0.700, "core_devs": 1.000, "comms": 1.000, "github": 0.611},
    "2024-12": {"artifacts": 1.000, "core_devs": 1.000, "comms": 0.667, "github": 0.778},
    "2025-01": {"artifacts": 0.800, "core_devs": 0.167, "comms": 0.556, "github": 0.833},
    "2025-02": {"artifacts": 0.800, "core_devs": 1.000, "comms": 1.000, "github": 0.778},
    "2025-03": {"artifacts": 0.600, "core_devs": 1.000, "comms": 1.000, "github": 0.556},
    "2025-04": {"artifacts": 0.700, "core_devs": None, "comms": 1.000, "github": 0.611},
    "2025-05": {"artifacts": 0.700, "core_devs": 0.167, "comms": 0.333, "github": 0.722},
    "2025-06": {"artifacts": 0.400, "core_devs": 0.167, "comms": 0.333, "github": 0.722},
    "2025-07": {"artifacts": 0.600, "core_devs": None, "comms": 0.333, "github": 0.667},
    "2025-08": {"artifacts": 0.600, "core_devs": 1.000, "comms": 1.000, "github": 0.722},
    "2025-09": {"artifacts": 0.900, "core_devs": 1.000, "comms": 1.000, "github": 0.722},
    "2025-10": {"artifacts": 0.900, "core_devs": 0.667, "comms": 0.444, "github": 0.778},
    "2025-11": {"artifacts": 0.400, "core_devs": 0.833, "comms": 0.444, "github": 0.667},
    "2025-12": {"artifacts": 0.300, "core_devs": 1.000, "comms": 0.444, "github": 0.556},
    "2026-01": {"artifacts": 0.400, "core_devs": 1.000, "comms": 0.444, "github": 0.500},
    "2026-02": {"artifacts": 0.400, "core_devs": 1.000, "comms": 0.889, "github": 0.500},
    "2026-03": {"artifacts": 0.700, "core_devs": 1.000, "comms": 0.333, "github": 0.778},
    "2026-04": {"artifacts": 0.700, "core_devs": 1.000, "comms": 1.000, "github": 0.778},
    "2026-05": {"artifacts": 0.400, "core_devs": 1.000, "comms": 1.000, "github": 0.500},
    "2026-06": {"artifacts": 0.500, "core_devs": 1.000, "comms": 0.333, "github": 0.722},
    "2026-07": {"artifacts": 0.000, "core_devs": 0.167, "comms": 0.667, "github": 0.389},
    "2026-08": {"artifacts": 0.400, "core_devs": 1.000, "comms": 1.000, "github": 0.778},
    "2026-09": {"artifacts": 0.900, "core_devs": None, "comms": 0.778, "github": 0.556},
    "2026-10": {"artifacts": 0.900, "core_devs": 1.000, "comms": 1.000, "github": 0.667},
    "2026-11": {"artifacts": 0.600, "core_devs": 1.000, "comms": 0.556, "github": 0.889},
    "2026-12": {"artifacts": 0.600, "core_devs": None, "comms": 0.778, "github": 0.500},
    # END GENERATED
}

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
# Sub-metrics: (key, category, cap, label). Every point is one linked public item.
SUBMETRICS = [
    ("charter_updates", "artifacts", 2, "Charter & governance doc updates"),
    ("gh_announcements", "artifacts", 4, "GitHub announcements"),
    ("fip_decisions", "artifacts", 4, "FIP status decisions"),
    ("agendas", "core_devs", 1, "Agenda published before the call"),
    ("recordings", "core_devs", 1, "Recording published"),
    ("decisions_ais", "core_devs", 4, "Decisions & action items in the notes"),
    ("network_updates", "comms", 6, "Governance & upgrade updates on GitHub"),
    ("public_blogs", "comms", 3, "Blog posts, FIP explainers & Slack announcements"),
    ("issue_updates", "github", 6, "Issues opened or closed"),
    ("review_comments", "github", 6, "PR reviews & review comments"),
    ("fip_transitions", "github", 6, "FIP lifecycle transitions"),
]


def _month_range(first, last):
    y, m = map(int, first.split("-"))
    out = []
    while f"{y}-{m:02d}" <= last:
        out.append(f"{y}-{m:02d}")
        y, m = (y + 1, 1) if m == 12 else (y, m + 1)
    return out


def build_months():
    """Score each month from the linked items in data/items.json, data/meetings.json and data/manual.json."""
    items = json.loads((ROOT / "data" / "items.json").read_text(encoding="utf-8"))
    meetings = json.loads((ROOT / "data" / "meetings.json").read_text(encoding="utf-8"))
    manual = json.loads((ROOT / "data" / "manual.json").read_text(encoding="utf-8"))
    keys = _month_range(min(items), max(items))
    blogs = {}
    for b in manual.get("public_blogs", []) + manual.get("slack_posts", []):
        blogs.setdefault(b["date"][:7], []).append(b)
    out = {}
    for key in keys:
        got = {k: list(items.get(key, {}).get(k, [])) for k, *_ in SUBMETRICS}
        got["public_blogs"] = blogs.get(key, [])
        # Core Devs: the calls held this month; with none, an agenda posted this month for a later call.
        held = [m for m in meetings if m["date"][:7] == key]
        core = {"agendas": [], "recordings": [], "decisions_ais": []}
        for m in held:
            if m.get("agenda_url") and m.get("agenda_created"):
                core["agendas"].append({"title": f"Core Devs #{m['n']} agenda", "url": m["agenda_url"], "date": m["agenda_created"][:10]})
            if m.get("recording_url"):
                core["recordings"].append({"title": f"Core Devs #{m['n']} recording", "url": m["recording_url"], "date": m["date"]})
            src = m.get("notes_url") or m.get("agenda_url") or CORE_DEVS_URL
            core["decisions_ais"] += [{"title": f"#{m['n']}: {d}", "url": src, "date": m["date"]} for d in m.get("decisions", [])]
        if not held:
            core["agendas"] = [{"title": f"Core Devs #{m['n']} agenda (for the {m['date']} call)", "url": m["agenda_url"], "date": m["agenda_created"][:10]}
                               for m in meetings if m.get("agenda_created", "")[:7] == key and m["date"][:7] > key]
        got.update(core)
        excluded = manual.get("excluded", {}).get(key, {})
        points = {c["id"]: 0 for c in CATEGORIES}
        for k, cat, cap, _ in SUBMETRICS:
            points[cat] += min(len(got[k]), cap)
        names = ", ".join(f"#{m['n']} ({m['date']})" for m in held)
        if key in excluded.get("core_devs", "") or "core_devs" in excluded:
            meeting = {"html": f"📅 {excluded['core_devs']} — Core Devs excluded from this month", "muted": True}
        elif held:
            meeting = {"html": "📅 Core Devs " + names}
        else:
            meeting = {"html": "📅 No Core Devs call this month", "muted": True}
        out[key] = {"points": points, "meeting": meeting, "items": got,
                    "participants": len(items.get(key, {}).get("participants", []))}
        if excluded:
            out[key]["excluded"] = excluded
        if key in manual.get("partial", {}):
            out[key]["partial"] = manual["partial"][key]
    meta = {"_submetrics": [list(x) for x in SUBMETRICS]}
    (ROOT / "data" / "months.json").write_text(json.dumps({**meta, **out}, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    return out


def load_months():
    data = build_months()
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
        # A category excluded for the month (a cancelled or unscheduled Core Devs call)
        # drops out, and the remaining weights are rescaled to sum to 1.
        inc = [c for c in CATEGORIES if ratios[c["id"]] is not None]
        wsum = sum(c["weight"] for c in inc)
        index = sum(c["weight"] * round(ratios[c["id"]], 3) for c in inc) / wsum * 100
        raw_index = sum(c["weight"] * ratios[c["id"]] for c in inc) / wsum * 100
        dt = datetime.date(int(key[:4]), int(key[5:]), 1)
        months.append({"key": key, "date": dt, "points": pts, "ratios": ratios, "items": d["items"],
                       "participants": d.get("participants", 0), "partial": d.get("partial"),
                       "excluded": excluded, "index": round(index, 1), "raw_index": raw_index, "meeting": d["meeting"]})
    for i, m in enumerate(months):
        window = months[max(0, i - 2): i + 1]
        m["rolling"] = round(sum(x["raw_index"] for x in window) / len(window), 1)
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
            pts, note = "Excluded", f'{html.escape(ex[c["id"]])} — left out of this month\'s index'
        else:
            pts = f'{m["points"][c["id"]]}/{c["max"]} pts → {pct(m["ratios"][c["id"]])}'
            rows = []
            for k, cat, cap, name in SUBMETRICS:
                if cat != c["id"]:
                    continue
                its = m["items"].get(k, [])
                links = "".join(
                    f'<li><a class="cm-link" href="{html.escape(i["url"])}" target="_blank" rel="noopener">{html.escape(i["title"])}</a> '
                    f'<span class="cm-date">{i["date"]}</span></li>' for i in its[:15])
                more = f'<li class="cm-date">… and {len(its) - 15} more</li>' if len(its) > 15 else ""
                head = f'{name}: <strong>{min(len(its), cap)}/{cap}</strong>' + (f' ({len(its)} found)' if len(its) > cap else "")
                rows.append(f'<details class="cm-items"><summary>{head}</summary><ul>{links}{more}</ul></details>' if its
                            else f'<div class="cm-items-empty">{head}</div>')
            note = "".join(rows)
        return (f'<div class="cm-cell"><div class="cm-cell-label" style="color:{c["color"]};">{c["label"]} ({round(c["weight"] * 100)}%)</div>'
                f'<div class="cm-cell-pts">{pts}</div><div class="cm-cell-note">{note}</div></div>\n')
    cells = "".join(cell(c) for c in CATEGORIES)
    return (f'<details class="cm-month"><summary><span>{label(m)} &mdash; <strong>{m["index"]:.1f}%</strong></span>'
            f'<span class="cm-tags">{tags}</span></summary>\n'
            f'<div class="cm-formula">Index = {a} = {b} = {m["index"]:.1f}%</div>\n<div class="cm-body">\n'
            f'<div class="cm-meeting"{style}>{m["meeting"]["html"]}</div>\n'
            f'<div class="cm-context">{m["participants"]} people active in FIPs PRs, reviews and Discussions · 3-month average {m["rolling"]:.1f}%</div>\n'
            f'<div class="cm-grid">\n{cells}</div>\n'
            f'<p style="font-size:11px;color:rgb(71,85,105);margin-top:6px;">Sources: <a class="cm-link" href="{FIPS_URL}" '
            f'target="_blank">filecoin-project/FIPs ↗</a> &nbsp;·&nbsp; <a class="cm-link" href="{CORE_DEVS_URL}" '
            f'target="_blank">filecoin-project/core-devs ↗</a></p>\n</div></details>\n')


def methodology(months):
    first, last = full(months[0]["date"]), full(months[-1]["date"])
    by_key = {m["key"]: m for m in months}
    w = {c["id"]: c["weight"] for c in CATEGORIES}
    meetings = json.loads((ROOT / "data" / "meetings.json").read_text(encoding="utf-8"))
    cal = ", ".join(f'#{m["n"]} {datetime.date.fromisoformat(m["date"]).strftime("%b %-d, %Y")}' for m in meetings)
    held = {m["date"][:7] for m in meetings}
    no_call = [label(m) + (" (excluded)" if m["excluded"] else "") for m in months if m["key"] not in held]
    events = ", ".join(f'{t} ({full(by_key[k]["date"])}: {by_key[k]["index"]:.1f}%)' for t, k in NOTABLE_EVENTS if k in by_key)
    subs = "".join(f"<li>{name} (cap {cap})</li>" for _, _, cap, name in SUBMETRICS)
    return f"""<details class="methodology">
    <summary>Methodology &amp; Data Sources</summary>
    <div class="method-body">
      <h4>What this measures</h4>
      <p>How openly Filecoin governance work is carried out and documented: whether proposals, decisions, calls and upgrades leave a public record people can follow. It is a measure of process transparency. It does not judge whether individual decisions were right.</p>
      <h4>Scoring</h4>
      <p><code>Index = {w['artifacts']:.2f} &times; Artifacts + {w['core_devs']:.2f} &times; CoreDevs + {w['comms']:.2f} &times; Comms + {w['github']:.2f} &times; GitHub</code></p>
      <p>Every point is one public item &mdash; a merged PR, a Discussion, an issue, an agenda, a recording, a decision in the notes, a blog post &mdash; and each month&rsquo;s breakdown links to them. Each sub-metric is capped so a burst of activity can&rsquo;t inflate the score: a category scores <code>min(items, cap) &divide; max points</code>.</p>
      <ul>{subs}</ul>
      <h4>Core Devs months</h4>
      <p>A month with a call earns the agenda, recording and decision points from that call. A month without a call earns the agenda point if the next call&rsquo;s agenda was posted that month. When a call is cancelled or not scheduled (for example over the December holidays), Core Devs is left out of that month and the other three weights are rescaled, so the month isn&rsquo;t marked down for it.</p>
      <h4>Sources</h4>
      <p>Collected by <code>collect.py</code> from <code>filecoin-project/FIPs</code> (PRs, status changes, reviews, Discussions, issues), <code>filecoin-project/core-devs</code> (agendas, notes, recordings, upgrade docs, commits) and the network upgrade thread in <code>filecoin-project/community</code>. Blog posts are listed by hand, and governance-team posts in Slack (#fil-gov, #fil-fips, #fil-implementers, #fil-governance-wg and the members-only #fil-core-devs: FIP one-pagers, Last Call and Accepted notices, Core Devs agendas and recaps, upgrade timelines, weekly updates, call and forum announcements) are pulled read-only from Slack; both live in <code>data/manual.json</code> with links. The headline also shows a 3-month average, which smooths out quiet months between network upgrades.</p>
      <h4>Core Devs calls ({first} &ndash; {last})</h4>
      <p>{cal}. Months without a call: {", ".join(no_call)}.</p>
      <h4>Notable Events</h4>
      <p>{events}.</p>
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
    <div class="subtitle">Filecoin Protocol &middot; How openly governance work is carried out and documented &middot; every point links to a public record</div>
  </div>
  <div class="hero">
    <div class="hero-label">Overall Index Score &mdash; {"Current Month (in progress)" if latest.get("partial") else "Latest Complete Month"}</div>
    <div class="hero-score">{latest["index"]:.1f}</div>
    <div class="hero-max">OUT OF 100</div>
    <div class="hero-month">{lf}</div>
    <div class="hero-rolling">3-month average: <strong>{latest["rolling"]:.1f}</strong></div>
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

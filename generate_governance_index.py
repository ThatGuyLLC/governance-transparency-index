#!/usr/bin/env python3
"""
Builds the Filecoin Governance Transparency Index site (index.html).

Grades the Filecoin Foundation governance team on its own duties: FIP process
stewardship, the Core Devs cycle, network upgrade coordination, and
announcements and repo upkeep. Only work by people on the team that month
(`team` in data/manual.json) counts.

HOW TO UPDATE
    1. python3 collect.py            (GitHub record -> data/items.json, data/meetings.json)
    2. Add the team's new Slack posts, blog posts, Implementers call records and
       any cancelled calls to data/manual.json.
    3. python3 generate_governance_index.py
       Rewrites data/months.json, index.html and governance-index.html, and
       refreshes MONTHLY_SCORES below, which the FIPs dashboard reads.
    4. Commit all changed files.

Scoring: duties score the share of what was due (full marks when nothing was
due); activity sub-metrics count linked items up to a cap. A category is its
points / max points, and the index is the weighted sum (weights below).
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
        "id": "fip_process",
        "name": "FIP Process Stewardship",
        "short": "FIP process",
        "label": "FIPs",
        "weight": 0.30,
        "max": 9,
        "color": "#0891b2",
        "description": "Announcing FIPs that enter Last Call or are accepted, processing status changes on GitHub, and working FIP PRs and Discussions.",
        "denominator": "9 points (3 + 3 + 3)",
        "metrics": [
            "Last Call and Accepted FIPs announced by the team (3, share of those due)",
            "FIP status PRs the team opened, approved or merged (3, share of those due)",
            "FIP PRs and Discussions the team worked on (cap 3)",
        ],
    },
    {
        "id": "core_devs",
        "name": "Core Devs Cycle",
        "short": "Core Devs",
        "label": "Core Devs",
        "weight": 0.30,
        "max": 5,
        "color": "#7c3aed",
        "description": "Running the monthly Core Devs call end to end: agenda, announcement, recording, notes and follow-up.",
        "denominator": "5 points (1 each)",
        "metrics": [
            "Agenda published on GitHub before the call (1)",
            "Call announced in Slack before the call (1)",
            "Recording published (1)",
            "Notes published in core-devs (1)",
            "Recap or follow-up posted after the call (1)",
        ],
    },
    {
        "id": "upgrades",
        "name": "Network Upgrade Coordination",
        "short": "Upgrades",
        "label": "Upgrades",
        "weight": 0.20,
        "max": 4,
        "color": "#ea580c",
        "description": "Upgrade planning threads, scope and timeline posts, naming votes, release coordination with implementers and upgrade announcements.",
        "denominator": "4 points (cap 4)",
        "metrics": [
            "Upgrade coordination posts on GitHub and Slack, Implementers calls and upgrade announcements (cap 4)",
        ],
    },
    {
        "id": "announcements",
        "name": "Announcements and Repo Upkeep",
        "short": "Announcements",
        "label": "Announcements",
        "weight": 0.20,
        "max": 6,
        "color": "#059669",
        "description": "Governance announcements, weekly updates, working-group posts and blog posts, plus PRs, issues and commits that keep the FIPs and core-devs repos current.",
        "denominator": "6 points (4 + 2)",
        "metrics": [
            "Governance announcements, weekly updates and blog posts (cap 4)",
            "PRs, issues and commits in FIPs and core-devs (cap 2)",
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
    "2024-07": {"fip_process": 1.000, "core_devs": 0.800, "upgrades": 0.250, "announcements": 0.500},
    "2024-08": {"fip_process": 1.000, "core_devs": 1.000, "upgrades": 1.000, "announcements": 1.000},
    "2024-09": {"fip_process": 0.667, "core_devs": 1.000, "upgrades": 0.500, "announcements": 0.667},
    "2024-10": {"fip_process": 0.778, "core_devs": 1.000, "upgrades": 1.000, "announcements": 0.167},
    "2024-11": {"fip_process": 0.889, "core_devs": 1.000, "upgrades": 0.500, "announcements": 0.833},
    "2024-12": {"fip_process": 0.667, "core_devs": 0.800, "upgrades": 0.750, "announcements": 0.500},
    "2025-01": {"fip_process": 0.778, "core_devs": None, "upgrades": 0.500, "announcements": 0.500},
    "2025-02": {"fip_process": 0.889, "core_devs": 1.000, "upgrades": 0.250, "announcements": 0.667},
    "2025-03": {"fip_process": 1.000, "core_devs": 1.000, "upgrades": 0.250, "announcements": 1.000},
    "2025-04": {"fip_process": 1.000, "core_devs": None, "upgrades": 0.250, "announcements": 0.500},
    "2025-05": {"fip_process": 0.889, "core_devs": 0.400, "upgrades": 0.000, "announcements": 0.667},
    "2025-06": {"fip_process": 0.667, "core_devs": 0.400, "upgrades": 0.250, "announcements": 0.833},
    "2025-07": {"fip_process": 1.000, "core_devs": None, "upgrades": 0.250, "announcements": 0.500},
    "2025-08": {"fip_process": 0.778, "core_devs": 1.000, "upgrades": 1.000, "announcements": 0.333},
    "2025-09": {"fip_process": 0.889, "core_devs": 1.000, "upgrades": 1.000, "announcements": 0.333},
    "2025-10": {"fip_process": 0.778, "core_devs": 0.800, "upgrades": 1.000, "announcements": 1.000},
    "2025-11": {"fip_process": 0.889, "core_devs": 1.000, "upgrades": 0.000, "announcements": 1.000},
    "2025-12": {"fip_process": 0.667, "core_devs": 0.800, "upgrades": 0.000, "announcements": 0.667},
    "2026-01": {"fip_process": 0.778, "core_devs": 0.800, "upgrades": 0.000, "announcements": 0.667},
    "2026-02": {"fip_process": 1.000, "core_devs": 1.000, "upgrades": 0.250, "announcements": 0.667},
    "2026-03": {"fip_process": 1.000, "core_devs": 0.800, "upgrades": 0.500, "announcements": 0.333},
    "2026-04": {"fip_process": 0.889, "core_devs": 1.000, "upgrades": 1.000, "announcements": 0.333},
    "2026-05": {"fip_process": 0.889, "core_devs": 1.000, "upgrades": 1.000, "announcements": 1.000},
    "2026-06": {"fip_process": 0.778, "core_devs": 1.000, "upgrades": 1.000, "announcements": 0.833},
    "2026-07": {"fip_process": 0.889, "core_devs": 1.000, "upgrades": 0.000, "announcements": 0.333},
    "2026-08": {"fip_process": 0.889, "core_devs": 1.000, "upgrades": 0.500, "announcements": 0.333},
    "2026-09": {"fip_process": 0.889, "core_devs": None, "upgrades": 0.750, "announcements": 0.500},
    "2026-10": {"fip_process": 0.889, "core_devs": 1.000, "upgrades": 1.000, "announcements": 0.333},
    "2026-11": {"fip_process": 1.000, "core_devs": 1.000, "upgrades": 1.000, "announcements": 1.000},
    "2026-12": {"fip_process": 0.889, "core_devs": None, "upgrades": 1.000, "announcements": 1.000},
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
# Sub-metrics: (key, category, cap, label). Points come from linked public items,
# and only work by the governance team that month counts (`team` in data/manual.json).
SUBMETRICS = [
    ("fip_notices", "fip_process", 3, "Last Call & Accepted FIPs announced"),
    ("fip_status_prs", "fip_process", 3, "FIP status PRs the team opened, approved or merged"),
    ("fip_work", "fip_process", 3, "FIP PRs & Discussions the team worked on"),
    ("agendas", "core_devs", 1, "Agenda published before the call"),
    ("call_announced", "core_devs", 1, "Call announced in Slack"),
    ("recordings", "core_devs", 1, "Recording published"),
    ("notes", "core_devs", 1, "Notes published"),
    ("follow_ups", "core_devs", 1, "Recap or follow-up posted"),
    ("upgrade_work", "upgrades", 4, "Upgrade coordination"),
    ("announcements", "announcements", 4, "Announcements, weekly updates & blog posts"),
    ("repo_upkeep", "announcements", 2, "PRs, issues & commits in FIPs and core-devs"),
]
# Ratio duties score the share of what was due; a month with nothing due earns full marks.
RATIO_DUTIES = {"fip_notices", "fip_status_prs"}
ANNOUNCED_STATUSES = {"Last Call", "Accepted"}
DECIDED_STATUSES = {"Last Call", "Accepted", "Final", "Rejected", "Withdrawn", "Deferred", "Superseded"}
NOTICE_WINDOW = 21  # days either side of the merge

FIP_REF = re.compile(r"\b(?:FIP|FRC)[-\s]?0*(\d{2,4})\b|(?<=[,&] )0(\d{3})\b|(?<=and FIP-)0*(\d{2,4})\b", re.I)
KIND_FIP = re.compile(r"Last Call|Accepted|Final Call|one-pager|summar|enters|pass(es)? Last Call|draft for review|Last Call extended", re.I)
KIND_CORE = re.compile(r"Core Devs?\b|Implementers sync|Governance <> Implementers", re.I)
KIND_UPGRADE = re.compile(r"\bnv ?\d+|\bupgrade|code freeze|Calib|release|naming|Solstice|Fire Horse|Tuk Tuk|Teep|Golden Week|scope", re.I)
EXPLAINER = re.compile(r"one-pager|summar", re.I)
STATUS_WORDS = {"Last Call": re.compile(r"Last Call|enters|Final Call", re.I),
                "Accepted": re.compile(r"Accepted|pass(es|ed)? (out of )?Last Call", re.I)}
RECAP = re.compile(r"recap|summary|recording|notes|minutes|follow-up|published", re.I)


def _month_range(first, last):
    y, m = map(int, first.split("-"))
    out = []
    while f"{y}-{m:02d}" <= last:
        out.append(f"{y}-{m:02d}")
        y, m = (y + 1, 1) if m == 12 else (y, m + 1)
    return out


def _fips(title):
    return {int(n) for g in FIP_REF.findall(title) for n in g if n}


def _kind(title):
    """Which duty a Slack post or blog post belongs to, from its title."""
    body = title.split(": ", 1)[-1]
    if _fips(body) and KIND_FIP.search(body) and not KIND_CORE.search(body):
        return "fip"
    if KIND_CORE.search(body):
        return "core"
    if KIND_UPGRADE.search(body):
        return "upgrade"
    return "announce"


def _days(a, b):
    return (datetime.date.fromisoformat(a[:10]) - datetime.date.fromisoformat(b[:10])).days


def build_months():
    """Score each month from the team's linked items in data/items.json, data/meetings.json and data/manual.json."""
    items = json.loads((ROOT / "data" / "items.json").read_text(encoding="utf-8"))
    meetings = json.loads((ROOT / "data" / "meetings.json").read_text(encoding="utf-8"))
    manual = json.loads((ROOT / "data" / "manual.json").read_text(encoding="utf-8"))
    team = manual["team"]

    def on(login, month):
        return bool(login) and any(t["github"] == login and t["from"] <= month <= (t["to"] or "9999") for t in team)

    posts = [dict(p, kind=_kind(p["title"])) for p in manual.get("slack_posts", [])]
    posts += [dict(b, kind="upgrade" if KIND_UPGRADE.search(b["title"]) else "announce")
              for b in manual.get("public_blogs", []) if not b.get("not_counted")]
    team_comments = [c for mo, v in items.items() for c in v.get("discussion_comments", []) + v.get("discussions", []) + v.get("upgrade_thread", [])
                     if c.get("repo") in ("FIPs", None) and on(c["by"], mo)]
    keys = _month_range(min(items), max(items))
    out = {}
    for key in keys:
        src = items.get(key, {})
        mine = lambda k: [i for i in src.get(k, []) if on(i.get("by"), key)]
        month_posts = [p for p in posts if p["date"][:7] == key]
        got, sub = {k: [] for k, *_ in SUBMETRICS}, {}

        # --- FIP process ---
        changes = src.get("status_changes", [])
        due = {}
        for c in changes:
            if c["status"] in ANNOUNCED_STATUSES:
                due.setdefault((c["fip"], c["status"]), c)
        notices = [(p["title"], p["url"], p["date"], _fips(p["title"])) for p in posts if p["kind"] == "fip"]
        notices += [(c["title"], c["url"], c["date"], set(c.get("fips", []))) for c in team_comments]

        def announces(title, status):
            if EXPLAINER.search(title) or not title.startswith("#"):
                return True  # one-pagers, summaries and GitHub posts naming the FIP count for either step
            return bool((STATUS_WORDS[status]).search(title))
        done = 0
        for (fip, status), c in sorted(due.items()):
            hit = next((n for n in notices if fip in n[3] and abs(_days(n[2], c["date"])) <= NOTICE_WINDOW and announces(n[0], status)), None)
            done += bool(hit)
            label = f"FIP-{fip:04d} → {status}"
            got["fip_notices"].append({"title": f"✓ {label}: {hit[0]}" if hit else f"✗ {label}: no team announcement found",
                                       "url": hit[1] if hit else c["url"], "date": hit[2] if hit else c["date"]})
        sub["fip_notices"] = round(3 * done / len(due)) if due else 3
        if not due:
            got["fip_notices"] = [{"title": "No FIP entered Last Call or was accepted this month: nothing to announce", "url": "", "date": key}]
        prs = {}
        for c in changes:
            if c["status"] in DECIDED_STATUSES:
                prs.setdefault(c["pr"], []).append(c)
        done = 0
        for n, cs in sorted(prs.items()):
            c = cs[0]
            who = [x for x in [c["by"], c.get("merged_by")] + c.get("approvers", []) if on(x, key)]
            done += bool(who)
            what = ", ".join(f"FIP-{x['fip']:04d} → {x['status']}" for x in cs)
            got["fip_status_prs"].append({"title": (f"✓ #{n} {what} (@{who[0]})" if who else f"✗ #{n} {what}: handled outside the team"),
                                          "url": c["url"], "date": c["date"]})
        sub["fip_status_prs"] = round(3 * done / len(prs)) if prs else 3
        if not prs:
            got["fip_status_prs"] = [{"title": "No FIP status decision merged this month", "url": "", "date": key}]
        seen = {}
        for i in mine("reviews") + [x for x in mine("prs_opened") if x.get("repo") == "FIPs"] + \
                [x for x in mine("discussions") + mine("discussion_comments") if x.get("repo") == "FIPs"]:
            ref = i["url"].split("#")[0].rsplit("/files", 1)[0]
            ref = re.sub(r"/(pull|discussions)/(\d+).*", r"/\1/\2", ref)
            seen.setdefault(ref, i)
        got["fip_work"] = sorted(seen.values(), key=lambda x: x["date"])

        # --- Core Devs cycle ---
        excluded = manual.get("excluded", {}).get(key, {})
        held = [m for m in meetings if m["date"][:7] == key]
        core_posts = sorted((p for p in posts if p["kind"] == "core"), key=lambda p: p["date"])
        for m in held:
            if m.get("agenda_created") and on(m.get("agenda_by"), m["agenda_created"][:7]):
                got["agendas"].append({"title": f"Core Devs #{m['n']} agenda (posted {m['agenda_created'][:10]})", "url": m["agenda_url"], "date": m["agenda_created"][:10]})
            pre = [p for p in core_posts if 0 <= _days(m["date"], p["date"]) <= 21 and not RECAP.search(p["title"])]
            got["call_announced"] += pre[:1]
            if m.get("recording_url"):
                got["recordings"].append({"title": f"Core Devs #{m['n']} recording", "url": m["recording_url"], "date": m["date"]})
            if m.get("notes_url"):
                got["notes"].append({"title": f"Core Devs #{m['n']} notes", "url": m["notes_url"], "date": m["date"]})
            post = [p for p in core_posts if 0 <= _days(p["date"], m["date"]) <= 30 and RECAP.search(p["title"])]
            post += [{"title": f"Core Devs #{m['n']} follow-up on the agenda issue", "url": c["url"], "date": c["date"]}
                     for c in m.get("agenda_comments", []) if on(c["by"], c["date"][:7]) and 0 <= _days(c["date"], m["date"]) <= 30]
            got["follow_ups"] += post[:1]
        if held:
            for k in ("agendas", "call_announced", "recordings", "notes", "follow_ups"):
                sub[k] = min(len(got[k]), 1)
        else:
            # No call this month: the duties are getting the next call on track. Post-call duties aren't due.
            nxt = next((m for m in meetings if m["date"][:7] > key), None)
            if nxt and nxt.get("agenda_created") and nxt["agenda_created"][:7] <= key:
                got["agendas"].append({"title": f"Core Devs #{nxt['n']} agenda ready for the {nxt['date']} call", "url": nxt["agenda_url"], "date": nxt["agenda_created"][:10]})
            got["call_announced"] = [p for p in core_posts if p["date"][:7] == key and not RECAP.search(p["title"])][:1]
            for k in ("recordings", "notes", "follow_ups"):
                got[k] = [{"title": "No call this month: not due", "url": "", "date": key}]
            sub.update(agendas=min(len(got["agendas"]), 1), call_announced=min(len(got["call_announced"]), 1),
                       recordings=1, notes=1, follow_ups=1)

        # --- Upgrades ---
        got["upgrade_work"] = (mine("upgrade_thread") + [x for x in mine("discussions") + mine("discussion_comments") if x.get("repo") == "core-devs"]
                               + [p for p in month_posts if p["kind"] == "upgrade"]
                               + [c for c in manual.get("implementers_calls", []) if c["date"][:7] == key])
        got["upgrade_work"].sort(key=lambda x: x["date"])

        # --- Announcements & upkeep ---
        got["announcements"] = sorted([p for p in month_posts if p["kind"] == "announce" or (p["kind"] == "fip" and EXPLAINER.search(p["title"]))],
                                      key=lambda x: x["date"])
        upkeep = {i["url"]: i for i in mine("prs_opened") + mine("issues_opened") + mine("core_commits")}
        got["repo_upkeep"] = sorted(upkeep.values(), key=lambda x: x["date"])

        for k, _, cap, _ in SUBMETRICS:
            sub.setdefault(k, min(len(got[k]), cap))
        points = {c["id"]: 0 for c in CATEGORIES}
        for k, cat, cap, _ in SUBMETRICS:
            points[cat] += sub[k]
        names = ", ".join(f"#{m['n']} ({m['date']})" for m in held)
        if "core_devs" in excluded:
            meeting = {"html": f"📅 {excluded['core_devs']} — Core Devs excluded from this month", "muted": True}
        elif held:
            meeting = {"html": "📅 Core Devs " + names}
        else:
            meeting = {"html": "📅 No Core Devs call this month (rescheduled); only next-call preparation is scored", "muted": True}
        clean = {k: [{f: i.get(f, "") for f in ("title", "url", "date")} for i in v] for k, v in got.items()}
        out[key] = {"points": points, "sub": sub, "meeting": meeting, "items": clean,
                    "participants": len(src.get("participants", []))}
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
        months.append({"key": key, "date": dt, "points": pts, "ratios": ratios, "items": d["items"], "sub": d["sub"],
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
                    (f'<li><a class="cm-link" href="{html.escape(i["url"])}" target="_blank" rel="noopener">{html.escape(i["title"])}</a> '
                     if i.get("url") else f'<li>{html.escape(i["title"])} ')
                    + f'<span class="cm-date">{i["date"]}</span></li>' for i in its[:15])
                more = f'<li class="cm-date">… and {len(its) - 15} more</li>' if len(its) > 15 else ""
                found = k not in RATIO_DUTIES and len(its) > cap
                head = f'{name}: <strong>{m["sub"][k]}/{cap}</strong>' + (f' ({len(its)} found)' if found else "")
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
            f'<div class="cm-context">{m["participants"]} people active in FIPs PRs, reviews and Discussions (context, not scored) · 3-month average {m["rolling"]:.1f}%</div>\n'
            f'<div class="cm-grid">\n{cells}</div>\n'
            f'<p style="font-size:11px;color:rgb(71,85,105);margin-top:6px;">Sources: <a class="cm-link" href="{FIPS_URL}" '
            f'target="_blank">filecoin-project/FIPs ↗</a> &nbsp;·&nbsp; <a class="cm-link" href="{CORE_DEVS_URL}" '
            f'target="_blank">filecoin-project/core-devs ↗</a></p>\n</div></details>\n')


def methodology(months):
    first, last = full(months[0]["date"]), full(months[-1]["date"])
    by_key = {m["key"]: m for m in months}
    meetings = json.loads((ROOT / "data" / "meetings.json").read_text(encoding="utf-8"))
    cal = ", ".join(f'#{m["n"]} {datetime.date.fromisoformat(m["date"]).strftime("%b %-d, %Y")}' for m in meetings)
    held = {m["date"][:7] for m in meetings}
    no_call = [label(m) + (" (excluded)" if m["excluded"] else "") for m in months if m["key"] not in held]
    events = ", ".join(f'{t} ({full(by_key[k]["date"])}: {by_key[k]["index"]:.1f}%)' for t, k in NOTABLE_EVENTS if k in by_key)
    subs = "".join(f"<li>{name}: " + (f"{cap} points, share of those due" if k in RATIO_DUTIES else f"cap {cap}") + "</li>" for k, _, cap, name in SUBMETRICS)
    team = json.loads((ROOT / "data" / "manual.json").read_text(encoding="utf-8"))["team"]
    roster = "; ".join(f'{html.escape(t["name"])} ({t["from"]} to {t["to"] or "now"}'
                       + (f', GitHub @{t["github"]}' if t["github"] else ", Slack only") + ")" for t in team)
    formula = " + ".join(f'{c["weight"]:.2f} &times; {c["short"]}' for c in CATEGORIES)
    return f"""<details class="methodology">
    <summary>Methodology &amp; Data Sources</summary>
    <div class="method-body">
      <h4>What this measures</h4>
      <p>How well the Filecoin Foundation governance team carries out its own duties: stewarding FIPs through Last Call and acceptance, running the Core Devs cycle, coordinating network upgrades, and keeping the community informed. Only work done by the team counts, and work the team doesn&rsquo;t own (writing FIPs, reviewing code, shipping releases) neither adds nor subtracts. It does not judge whether individual decisions were right.</p>
      <h4>Scoring</h4>
      <p><code>Index = {formula}</code></p>
      <p>Two kinds of sub-metric. <strong>Duties</strong> score the share of what was due that month: every FIP that entered Last Call or was accepted should be announced, and every FIP status PR should go through the team. A month with nothing due earns full marks, so a quiet month isn&rsquo;t marked down. <strong>Activity</strong> sub-metrics count linked items up to a cap, so a burst of posts can&rsquo;t inflate the score. Each month&rsquo;s breakdown lists the items, with &check; and &cross; against each duty.</p>
      <ul>{subs}</ul>
      <h4>Who counts as the team</h4>
      <p>{roster}. A person&rsquo;s work counts only for the months they held the role. Work without a public link (DMs, calls with no record) can&rsquo;t be scored.</p>
      <h4>Core Devs months</h4>
      <p>A month with a call is scored on that call&rsquo;s agenda, announcement, recording, notes and follow-up. A month whose call moved to the next month is scored only on preparing the next call. When a call is cancelled (for example over the holidays), Core Devs is left out of that month and the other weights are rescaled.</p>
      <h4>Sources</h4>
      <p>Collected by <code>collect.py</code> from <code>filecoin-project/FIPs</code> (PRs, status changes, reviews, Discussions), <code>filecoin-project/core-devs</code> (agendas, notes, recordings, upgrade planning Discussions, commits) and the network upgrade thread in <code>filecoin-project/community</code>. The team&rsquo;s Slack posts in #fil-gov, #fil-fips, #fil-implementers, #fil-governance-wg and the members-only #fil-core-devs are pulled read-only and listed in <code>data/manual.json</code>, with blog posts the department published or coordinated. The headline also shows a 3-month average.</p>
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
    heads = "".join(f"<th>{c['short']}</th>" for c in CATEGORIES)
    return f"""{head}<body>
<div class="page">
  <div class="header">
    <h1>Governance Team Performance Index</h1>
    <div class="subtitle">Filecoin Foundation governance team &middot; How well the team carries out its own duties &middot; every point links to a public record</div>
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
    <div class="section-title">Full Data &mdash; {lf} to {full(months[0]["date"])} (GitHub and Slack)</div>
    <div style="overflow-x:auto;"><table class="data-table"><tr><th>Month</th>{heads}<th>Index</th></tr>{rows}</table></div>
  </div>
  <details class="checkmath">
    <summary>🔢 Check My Math &mdash; Monthly Calculation Breakdown</summary>
    <div class="cm-months">

{chr(10).join(checkmath(m) for m in reversed(months))}
    </div>
  </details>
  {methodology(months)}  <div class="footer">
    <p>Governance Team Performance Index &middot; GitHub and Slack data</p>
    <p class="update-note">Last generated: {today} &middot; Source: filecoin-project/FIPs + core-devs + governance Slack channels &middot; Latest month: {lf}</p>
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

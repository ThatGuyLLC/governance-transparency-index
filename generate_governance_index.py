#!/usr/bin/env python3
"""
Builds the Filecoin Governance Transparency Index site (index.html).

Scores how effectively Filecoin governance is run and shown in public, in the
four original categories (artifacts, Core Devs, communications, GitHub). Each
sub-metric measures timeliness, cadence, coverage or responsiveness, not volume.

HOW TO UPDATE
    1. python3 collect.py            (GitHub record -> data/items.json, records.json, meetings.json)
    2. Add the team's new Slack posts, blog posts, Implementers call records and
       any cancelled calls to data/manual.json.
    3. python3 generate_governance_index.py
       Rewrites data/months.json, index.html and governance-index.html, and
       refreshes MONTHLY_SCORES below, which the FIPs dashboard reads.
    4. Commit all changed files.

Scoring: most sub-metrics are the share of what was due that month (full marks
when nothing was due). A category is its points / max points, and the index is
the weighted sum (weights below).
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
        "description": "Is the public record of decisions correct, prompt and current? FIP status matches in the FIP and the README, status PRs merge quickly, and process and upgrade docs are kept up to date.",
        "denominator": "10 points (4 + 4 + 2)",
        "metrics": [
            "Status changes recorded in both the FIP and the README within 7 days (4, share of changes)",
            "Status PRs merged within 7 days of opening (4, share of PRs)",
            "Process and upgrade docs updated in the last 90 days (2; 1 if within 180)",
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
        "description": "Is the Core Devs call held on its monthly cadence, prepared in advance and documented promptly?",
        "denominator": "6 points (1 + 2 + 2 + 1)",
        "metrics": [
            "Monthly call held (1)",
            "Agenda out 5+ days before the call (2; 1 if 1–4 days)",
            "Notes and recording up within 7 days (2; 1 if within 21)",
            "Decisions and action items recorded in the notes (1)",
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
        "description": "Does the community hear from governance regularly, about every decision, in a form non-specialists can follow?",
        "denominator": "9 points (4 + 3 + 2)",
        "metrics": [
            "An update in every week of the month (4, share of weeks)",
            "Last Call and Accepted FIPs announced within 7 days (3, share of decisions)",
            "At least one one-pager, summary, forum, recording or blog post (2)",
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
        "description": "Is the FIP process responsive? New PRs and Discussions get an answer within a week, and open PRs don't sit idle.",
        "denominator": "18 points (6 + 6 + 6)",
        "metrics": [
            "New FIP PRs answered within 7 days (6, share of PRs)",
            "New FIP Discussions answered within 7 days (6, share of Discussions)",
            "Open FIP PRs touched in the last 60 days (6, share of open PRs)",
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
    "2024-07": {"artifacts": 1.000, "core_devs": 0.833, "comms": 0.556, "github": 0.778},
    "2024-08": {"artifacts": 1.000, "core_devs": 0.833, "comms": 1.000, "github": 0.778},
    "2024-09": {"artifacts": 0.800, "core_devs": 1.000, "comms": 0.889, "github": 0.778},
    "2024-10": {"artifacts": 1.000, "core_devs": 0.833, "comms": 1.000, "github": 0.778},
    "2024-11": {"artifacts": 1.000, "core_devs": 0.833, "comms": 1.000, "github": 0.722},
    "2024-12": {"artifacts": 1.000, "core_devs": 0.667, "comms": 0.667, "github": 0.833},
    "2025-01": {"artifacts": 1.000, "core_devs": None, "comms": 1.000, "github": 0.833},
    "2025-02": {"artifacts": 1.000, "core_devs": 0.833, "comms": 1.000, "github": 0.889},
    "2025-03": {"artifacts": 1.000, "core_devs": 1.000, "comms": 1.000, "github": 0.556},
    "2025-04": {"artifacts": 1.000, "core_devs": None, "comms": 0.778, "github": 0.778},
    "2025-05": {"artifacts": 0.700, "core_devs": 0.333, "comms": 0.778, "github": 0.667},
    "2025-06": {"artifacts": 0.500, "core_devs": 0.167, "comms": 0.556, "github": 0.944},
    "2025-07": {"artifacts": 0.500, "core_devs": None, "comms": 1.000, "github": 0.833},
    "2025-08": {"artifacts": 0.600, "core_devs": 1.000, "comms": 1.000, "github": 0.889},
    "2025-09": {"artifacts": 0.900, "core_devs": 0.833, "comms": 0.667, "github": 0.889},
    "2025-10": {"artifacts": 1.000, "core_devs": 0.500, "comms": 0.778, "github": 0.667},
    "2025-11": {"artifacts": 1.000, "core_devs": 0.667, "comms": 0.667, "github": 0.722},
    "2025-12": {"artifacts": 1.000, "core_devs": 0.500, "comms": 0.889, "github": 0.833},
    "2026-01": {"artifacts": 0.600, "core_devs": 0.667, "comms": 0.667, "github": 0.556},
    "2026-02": {"artifacts": 1.000, "core_devs": 0.667, "comms": 0.778, "github": 0.778},
    "2026-03": {"artifacts": 0.800, "core_devs": 0.667, "comms": 0.778, "github": 0.833},
    "2026-04": {"artifacts": 0.700, "core_devs": 1.000, "comms": 0.444, "github": 0.611},
    "2026-05": {"artifacts": 1.000, "core_devs": 0.833, "comms": 1.000, "github": 0.833},
    "2026-06": {"artifacts": 1.000, "core_devs": 1.000, "comms": 1.000, "github": 0.611},
    "2026-07": {"artifacts": 1.000, "core_devs": 0.833, "comms": 0.889, "github": 0.778},
    "2026-08": {"artifacts": 0.600, "core_devs": 0.833, "comms": 0.889, "github": 0.778},
    "2026-09": {"artifacts": 0.800, "core_devs": None, "comms": 0.889, "github": 0.722},
    "2026-10": {"artifacts": 1.000, "core_devs": 0.833, "comms": 1.000, "github": 0.389},
    "2026-11": {"artifacts": 1.000, "core_devs": 0.833, "comms": 0.889, "github": 0.444},
    "2026-12": {"artifacts": 1.000, "core_devs": None, "comms": 1.000, "github": 0.778},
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
# Sub-metrics: (key, category, points, label). Each one measures timeliness, cadence,
# coverage or responsiveness, so it can't be raised by volume alone. Most are the share
# of what was due that month; a month with nothing due earns full marks.
SUBMETRICS = [
    ("records_complete", "artifacts", 4, "Status changes recorded in both the FIP and the README"),
    ("status_prompt", "artifacts", 4, "Status PRs merged within 7 days of opening"),
    ("docs_current", "artifacts", 2, "Process and upgrade docs updated in the last 90 days"),
    ("call_held", "core_devs", 1, "Monthly call held"),
    ("agenda_lead", "core_devs", 2, "Agenda out 5+ days before the call"),
    ("notes_prompt", "core_devs", 2, "Notes and recording up within 7 days"),
    ("decisions_logged", "core_devs", 1, "Decisions and action items in the notes"),
    ("weekly_cadence", "comms", 4, "An update every week of the month"),
    ("fip_announced", "comms", 3, "Last Call and Accepted FIPs announced within 7 days"),
    ("explainer", "comms", 2, "Something explained to the wider community"),
    ("pr_response", "github", 6, "New FIP PRs answered within 7 days"),
    ("discussion_response", "github", 6, "New FIP Discussions answered within 7 days"),
    ("backlog_active", "github", 6, "Open FIP PRs touched in the last 60 days"),
]
HOW_TO_RAISE = {
    "records_complete": "Update the README table in the same PR as the FIP's status line.",
    "status_prompt": "Chase editor approvals so status PRs merge within a week.",
    "docs_current": "Refresh FIP-0001, templates, the editor or Core Devs list, or the upgrade doc at least once a quarter.",
    "call_held": "Hold the call every month, or cancel it with a notice in #fil-core-devs.",
    "agenda_lead": "Open the agenda issue at least 5 days before the call.",
    "notes_prompt": "Commit the notes and recording link within a week of the call.",
    "decisions_logged": "End the notes with a Decisions / Action items section.",
    "weekly_cadence": "Post at least one governance update in each week (days 1–7, 8–14, 15–21, 22–end).",
    "fip_announced": "Post a Last Call or Accepted notice within a week of the status change.",
    "explainer": "Publish a one-pager, summary, forum, recording or blog post for non-specialists.",
    "pr_response": "Make sure every new FIP PR gets a review or comment within a week, from an editor or the team.",
    "discussion_response": "Reply to every new FIP Discussion within a week, or route it to someone who can.",
    "backlog_active": "Ping, review or close open FIP PRs before they go 60 days without a response.",
}
PROMPT_DAYS, BACKLOG_DAYS, DOC_DAYS, NOTICE_DAYS = 7, 60, 90, 7
ANNOUNCED_STATUSES = {"Last Call", "Accepted"}
BOTS = re.compile(r"\[bot\]$|^copilot|^Copilot$|codex|^github-actions", re.I)
DOC_FILES = re.compile(r"^(FIPS/fip-0001\.md|Governance/|CODEOWNERS$|templates/|proposing\.md$|mission\.md$|AGENTS\.md$|CLAUDE\.md$|\.github/)")
DOC_COMMIT = re.compile(r"README|Core Devs? list|v\d+\.md|upgrade|schedule|cadence", re.I)

FIP_REF = re.compile(r"\b(?:FIP|FRC)[-\s]?0*(\d{2,4})\b|(?<=[,&] )0(\d{3})\b|(?<=and FIP-)0*(\d{2,4})\b", re.I)
KIND_FIP = re.compile(r"Last Call|Accepted|Final Call|one-pager|summar|enters|pass(es)? Last Call|draft for review|Last Call extended", re.I)
KIND_CORE = re.compile(r"Core Devs?\b|Implementers sync|Governance <> Implementers", re.I)
KIND_UPGRADE = re.compile(r"\bnv ?\d+|\bupgrade|code freeze|Calib|release|naming|Solstice|Fire Horse|Tuk Tuk|Teep|Golden Week|scope", re.I)
EXPLAINER = re.compile(r"one-pager|summar|forum|explainer|office hours|AMA|recording|infographic|demo", re.I)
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
    """Which duty a Slack post belongs to, from its title."""
    body = title.split(": ", 1)[-1]
    if _fips(body) and KIND_FIP.search(body) and not KIND_CORE.search(body):
        return "fip"
    if KIND_CORE.search(body):
        return "core"
    if KIND_UPGRADE.search(body):
        return "upgrade"
    return "announce"


def _d(s):
    return datetime.date.fromisoformat(s[:10])


def _days(a, b):
    return (_d(a) - _d(b)).days


def _ratio(cap, done, due):
    return cap if due == 0 else round(cap * done / due)


def _na(text, key):
    return [{"title": text, "url": "", "date": key}]


def build_months():
    """Score each month from data/items.json, records.json, meetings.json and manual.json."""
    items = json.loads((ROOT / "data" / "items.json").read_text(encoding="utf-8"))
    records = json.loads((ROOT / "data" / "records.json").read_text(encoding="utf-8"))
    meetings = json.loads((ROOT / "data" / "meetings.json").read_text(encoding="utf-8"))
    manual = json.loads((ROOT / "data" / "manual.json").read_text(encoding="utf-8"))
    team = manual["team"]
    today = datetime.date.today()

    def on(login, month):
        return bool(login) and any(t["github"] == login and t["from"] <= month <= (t["to"] or "9999") for t in team)

    prs = {int(n): p for n, p in records["prs"].items()}
    discussions = {int(n): d for n, d in records["discussions"].items()}
    for x in list(prs.values()) + list(discussions.values()):
        x["activity"] = [a for a in x["activity"] if not BOTS.search(a[1])]
    posts = [dict(p, kind=_kind(p["title"])) for p in manual.get("slack_posts", [])]
    blogs = [dict(b, kind="blog") for b in manual.get("public_blogs", []) if not b.get("not_counted")]
    gh_posts = [dict(c, kind="github") for mo, v in items.items()
                 for c in v.get("upgrade_thread", []) + v.get("discussions", []) + v.get("discussion_comments", []) if on(c["by"], mo)]
    notices = [(p["title"], p["url"], p["date"], _fips(p["title"]), True) for p in posts if p["kind"] == "fip"]
    notices += [(c["title"], c["url"], c["date"], set(c.get("fips", [])), False) for c in gh_posts]
    status_changes = sorted(({"pr": n, "date": p["merged"], **s} for n, p in prs.items() if p["merged"] for s in p["status"]),
                            key=lambda x: x["date"])
    readme = [(p["merged"], set(p["readme_fips"])) for p in prs.values() if p["merged"] and p["readme_fips"]]
    doc_updates = sorted([{"title": f"FIPs#{n}: {p['title']}", "url": p["url"], "date": p["merged"]}
                          for n, p in prs.items() if p["merged"] and on(p["author"], p["merged"][:7])
                          and any(DOC_FILES.match(f) for f in p.get("files", []))]
                         + [c for mo, v in items.items() for c in v.get("core_commits", [])
                            if on(c["by"], mo) and DOC_COMMIT.search(c["title"])], key=lambda x: x["date"])
    core_commits = [c for v in items.values() for c in v.get("core_commits", [])]

    out = {}
    for key in _month_range(min(items), max(items)):
        y, mo = map(int, key.split("-"))
        first = datetime.date(y, mo, 1)
        last = (datetime.date(y + mo // 12, mo % 12 + 1, 1) - datetime.timedelta(days=1))
        end = min(last, today)
        got, sub = {k: [] for k, *_ in SUBMETRICS}, {}

        # ---------------- Artifacts: is the record correct, prompt and current? ----------------
        changes = [c for c in status_changes if c["date"][:7] == key]
        done = 0
        for c in changes:
            hit = any(c["fip"] in fs and abs(_days(d, c["date"])) <= PROMPT_DAYS for d, fs in readme)
            done += hit
            got["records_complete"].append({"title": f"{'✓' if hit else '✗'} FIP-{c['fip']:04d} → {c['status']} (#{c['pr']})"
                                            + ("" if hit else ": README not updated within 7 days"), "url": prs[c["pr"]]["url"], "date": c["date"]})
        sub["records_complete"] = _ratio(4, done, len(changes))
        if not changes:
            got["records_complete"] = _na("No FIP status change merged this month", key)
        status_prs = sorted({c["pr"] for c in changes})
        done = 0
        for n in status_prs:
            p = prs[n]
            days = _days(p["merged"], p["created"])
            done += days <= PROMPT_DAYS
            got["status_prompt"].append({"title": f"{'✓' if days <= PROMPT_DAYS else '✗'} #{n} merged in {days} day{'s' * (days != 1)}: {p['title']}",
                                         "url": p["url"], "date": p["merged"]})
        sub["status_prompt"] = _ratio(4, done, len(status_prs))
        if not status_prs:
            got["status_prompt"] = _na("No status PR merged this month", key)
        recent = [u for u in doc_updates if 0 <= (end - _d(u["date"])).days <= DOC_DAYS * 2]
        latest = recent[-1] if recent else None
        age = (end - _d(latest["date"])).days if latest else None
        sub["docs_current"] = 2 if age is not None and age <= DOC_DAYS else 1 if latest else 0
        got["docs_current"] = ([dict(latest, title=f"{'✓' if sub['docs_current'] == 2 else '~'} Last update {age} days before month end: {latest['title']}")]
                               if latest else _na(f"✗ No process or upgrade doc update in the last {DOC_DAYS * 2} days", key))

        # ---------------- Core Devs: on cadence, prepared, documented promptly ----------------
        excluded = manual.get("excluded", {}).get(key, {})
        held = [m for m in meetings if m["date"][:7] == key]
        core_posts = sorted((p for p in posts if p["kind"] == "core"), key=lambda p: p["date"])
        if held:
            m = held[-1]
            got["call_held"] = [{"title": "✓ " + ", ".join(f"Core Devs #{x['n']} on {x['date']}" for x in held),
                                 "url": m.get("notes_url") or m.get("agenda_url") or CORE_DEVS_URL, "date": m["date"]}]
            sub["call_held"] = 1
            pre = [(m["agenda_created"][:10], f"agenda issue", m.get("agenda_url"))] if m.get("agenda_created") else []
            pre += [(p["date"], p["title"], p["url"]) for p in core_posts if 0 <= _days(m["date"], p["date"]) <= 21 and not RECAP.search(p["title"])]
            if pre:
                d, t, u = min(pre)
                lead = _days(m["date"], d)
                sub["agenda_lead"] = 2 if lead >= 5 else 1 if lead >= 1 else 0
                got["agenda_lead"] = [{"title": f"{'✓' if lead >= 5 else '~' if lead >= 1 else '✗'} Agenda out {lead} day{'s' * (lead != 1)} before #{m['n']} ({t})", "url": u, "date": d}]
            else:
                sub["agenda_lead"] = 0
                got["agenda_lead"] = _na(f"✗ No agenda found before #{m['n']}", key)
            ref = re.compile(rf"(meeting|core ?devs?|cd)\D{{0,12}}0*{m['n']}\b", re.I)
            after = [(c["date"], c["title"], c["url"]) for c in core_commits if ref.search(c["title"]) and 0 <= _days(c["date"], m["date"]) <= 60]
            after += [(p["date"], p["title"], p["url"]) for p in core_posts if RECAP.search(p["title"]) and f"#{m['n']}" in p["title"] and 0 <= _days(p["date"], m["date"]) <= 60]
            if m.get("notes_url") and m.get("recording_url") and after:
                d, t, u = min(after)
                lag = _days(d, m["date"])
                sub["notes_prompt"] = 2 if lag <= PROMPT_DAYS else 1 if lag <= 21 else 0
                got["notes_prompt"] = [{"title": f"{'✓' if lag <= PROMPT_DAYS else '~' if lag <= 21 else '✗'} Up {lag} day{'s' * (lag != 1)} after the call: {t}", "url": u, "date": d}]
            elif m.get("notes_url") and m.get("recording_url"):
                sub["notes_prompt"] = 1
                got["notes_prompt"] = [{"title": f"~ #{m['n']} notes and recording are up; publish date not found", "url": m["notes_url"], "date": m["date"]}]
            else:
                sub["notes_prompt"] = 0
                missing = " and ".join(x for x, k in (("notes", "notes_url"), ("recording", "recording_url")) if not m.get(k))
                got["notes_prompt"] = _na(f"✗ #{m['n']}: no public {missing}", key)
            dec = m.get("decisions") or []
            sub["decisions_logged"] = 1 if dec else 0
            got["decisions_logged"] = ([{"title": f"✓ #{m['n']}: {x}", "url": m.get("notes_url") or CORE_DEVS_URL, "date": m["date"]} for x in dec]
                                       or _na(f"✗ #{m['n']}: no decisions or action items section in the notes", key))
        else:
            sub.update(call_held=0, agenda_lead=2, notes_prompt=2, decisions_logged=1)
            got["call_held"] = _na("✗ No Core Devs call this month (moved to the next month)", key)
            for k in ("agenda_lead", "notes_prompt", "decisions_logged"):
                got[k] = _na("No call this month: not due", key)

        # ---------------- Communications: regular, complete, accessible ----------------
        stream = sorted([p for p in posts + blogs if p["date"][:7] == key] + [c for c in gh_posts if c["date"][:7] == key], key=lambda x: x["date"])
        weeks = [(1, 7), (8, 14), (15, 21), (22, last.day)]
        due = done = 0
        for a, b in weeks:
            start, stop = datetime.date(y, mo, a), datetime.date(y, mo, b)
            if start > end:
                continue
            hits = [p for p in stream if a <= _d(p["date"]).day <= b]
            if stop > end and not hits:
                continue  # current week, nothing yet: not due
            due += 1
            done += bool(hits)
            got["weekly_cadence"].append({"title": f"{'✓' if hits else '✗'} {first.strftime('%b')} {a}–{b}: " + (f"{len(hits)} update{'s' * (len(hits) != 1)}, e.g. {hits[0]['title']}" if hits else "no update"),
                                          "url": hits[0]["url"] if hits else "", "date": f"{key}-{a:02d}"})
        sub["weekly_cadence"] = _ratio(4, done, due)
        dues = {}
        for c in changes:
            if c["status"] in ANNOUNCED_STATUSES:
                dues.setdefault((c["fip"], c["status"]), c)
        done = 0
        for (fip, status), c in sorted(dues.items()):
            hit = next((n for n in notices if fip in n[3] and abs(_days(n[2], c["date"])) <= NOTICE_DAYS
                        and (not n[4] or EXPLAINER.search(n[0]) or STATUS_WORDS[status].search(n[0]))), None)
            done += bool(hit)
            got["fip_announced"].append({"title": f"✓ FIP-{fip:04d} → {status}: {hit[0]}" if hit else f"✗ FIP-{fip:04d} → {status}: no announcement within {NOTICE_DAYS} days",
                                         "url": hit[1] if hit else prs[c["pr"]]["url"], "date": hit[2] if hit else c["date"]})
        sub["fip_announced"] = _ratio(3, done, len(dues))
        if not dues:
            got["fip_announced"] = _na("No FIP entered Last Call or was accepted this month", key)
        ex = [p for p in posts + blogs if p["date"][:7] == key and (p["kind"] == "blog" or EXPLAINER.search(p["title"].split(": ", 1)[-1]))]
        sub["explainer"] = 2 if ex else 0
        got["explainer"] = ex or _na("✗ No one-pager, summary, forum, recording or blog post this month", key)

        # ---------------- GitHub: responsive and moving ----------------
        for kind, pool, label in (("pr_response", prs, "FIPs#"), ("discussion_response", discussions, "Discussion #")):
            due = done = 0
            for n, x in sorted(pool.items()):
                if x["created"][:7] != key:
                    continue
                first_resp = next((a for a in x["activity"] if a[1] != x["author"]), None)
                waited = _days(first_resp[0], x["created"]) if first_resp else None
                closed = x.get("closed") or ""
                if kind == "pr_response" and closed and _days(closed, x["created"]) <= PROMPT_DAYS and not first_resp:
                    if x.get("merged"):
                        first_resp, waited = (closed, "merged"), _days(closed, x["created"])
                    else:
                        continue  # withdrawn by the author before anyone needed to answer
                age = (end - _d(x["created"])).days
                if (waited is None or waited > PROMPT_DAYS) and age < PROMPT_DAYS:
                    continue  # still inside its first week
                ok = waited is not None and waited <= PROMPT_DAYS
                due += 1
                done += ok
                got[kind].append({"title": (f"✓ {label}{n} answered in {waited} day{'s' * (waited != 1)} (@{first_resp[1]})" if ok
                                            else f"✗ {label}{n} " + (f"waited {waited} days" if waited is not None else "no response yet")) + f": {x['title']}",
                                  "url": x["url"], "date": x["created"]})
            sub[kind] = _ratio(6, done, due)
            if not due:
                got[kind] = _na("Nothing new to answer this month", key)
        open_prs = [(n, p) for n, p in prs.items() if _d(p["created"]) <= end and (not p["closed"] or _d(p["closed"]) > end)]
        done = 0
        for n, p in sorted(open_prs):
            touches = [a[0] for a in p["activity"] if _d(a[0]) <= end] + [p["created"]]
            idle = (end - _d(max(touches))).days
            ok = idle <= BACKLOG_DAYS
            done += ok
            got["backlog_active"].append({"title": f"{'✓' if ok else '✗'} #{n} last touched {idle} days before month end: {p['title']}", "url": p["url"], "date": max(touches)})
        got["backlog_active"].sort(key=lambda x: x["title"][0] != "✗")
        sub["backlog_active"] = _ratio(6, done, len(open_prs))
        if not open_prs:
            got["backlog_active"] = _na("No open FIP PRs", key)

        points = {c["id"]: 0 for c in CATEGORIES}
        for k, cat, cap, _ in SUBMETRICS:
            points[cat] += sub[k]
        names = ", ".join(f"#{m['n']} ({m['date']})" for m in held)
        if "core_devs" in excluded:
            meeting = {"html": f"📅 {excluded['core_devs']} — Core Devs excluded from this month", "muted": True}
        elif held:
            meeting = {"html": "📅 Core Devs " + names}
        else:
            meeting = {"html": "📅 No Core Devs call this month", "muted": True}
        clean = {k: [{f: i.get(f, "") for f in ("title", "url", "date")} for i in v] for k, v in got.items()}
        out[key] = {"points": points, "sub": sub, "meeting": meeting, "items": clean,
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
                found = False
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
    subs = "".join(f"<li><strong>{name}</strong> ({cap} pts). To raise it: {HOW_TO_RAISE[k]}</li>" for k, _, cap, name in SUBMETRICS)
    team = json.loads((ROOT / "data" / "manual.json").read_text(encoding="utf-8"))["team"]
    roster = "; ".join(f'{html.escape(t["name"])} ({t["from"]} to {t["to"] or "now"}'
                       + (f', GitHub @{t["github"]}' if t["github"] else ", Slack only") + ")" for t in team)
    formula = " + ".join(f'{c["weight"]:.2f} &times; {c["short"]}' for c in CATEGORIES)
    return f"""<details class="methodology">
    <summary>Methodology &amp; Data Sources</summary>
    <div class="method-body">
      <h4>What this measures</h4>
      <p>How effectively Filecoin governance is run and shown in public, month by month: whether decisions are recorded correctly and promptly, whether Core Devs keeps its cadence and documents its calls, whether the community hears about every decision on a regular rhythm, and whether the FIP process answers people and keeps work moving. It grades how the process is run, which is the governance team&rsquo;s job. It is not a count of activity and does not judge whether individual decisions were right. A fair score, not a perfect one, is the goal.</p>
      <h4>Scoring</h4>
      <p><code>Index = {formula}</code></p>
      <p>Every sub-metric measures timeliness, cadence, coverage or responsiveness, so more posts or PRs don&rsquo;t raise it on their own. Ten posts in one week earn the same as one. Most sub-metrics are the share of what was due that month (every status change, every new PR); a month with nothing due earns full marks. Each month&rsquo;s breakdown lists what was checked, marked &check; (met), ~ (partly) or &cross; (missed), with links. Each sub-metric below says what would raise it.</p>
      <ul>{subs}</ul>
      <h4>Whose work counts</h4>
      <p>Announcements, updates, explainers and process-doc updates count when the governance team made them: {roster}, each for the months they held the role. GitHub responsiveness and status PRs count whoever acts (an editor, an author&rsquo;s reviewer or the team), because the team&rsquo;s job is to make sure someone does. Work without a public link (DMs, Implementers calls with no record) can&rsquo;t be scored.</p>
      <h4>Core Devs months</h4>
      <p>A month with a call is scored on that call. A month whose call slipped into the next month loses the &ldquo;call held&rdquo; point only. When a call is cancelled with a notice (for example over the holidays), Core Devs is left out of that month and the other weights are rescaled.</p>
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
    <h1>Governance Transparency Index</h1>
    <div class="subtitle">Filecoin Protocol &middot; How effectively governance is run and shown in public &middot; every point links to a public record</div>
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
    <p>Governance Transparency Index &middot; GitHub and Slack data</p>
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

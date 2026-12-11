#!/usr/bin/env python3
"""
Collects the public items behind each GTI sub-metric from GitHub and writes
data/items.json: for every month, a list of linked items per sub-metric.

Needs the GitHub CLI (`gh`), signed in, because it makes a few hundred API calls.
Run:  python3 collect.py [--since 2024-07]

Items that GitHub can't see (blog posts, Slack FIP explainers, call recordings
hosted elsewhere, months excluded because a call was cancelled) live in
data/manual.json and are merged in by generate_governance_index.py.
"""

import argparse
import json
import re
import subprocess
import urllib.parse
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parent
FIPS = "filecoin-project/FIPs"
CORE = "filecoin-project/core-devs"
COMMUNITY = "filecoin-project/community"
UPGRADE_THREAD = 74  # filecoin-project/community Discussion: network upgrade announcements

# Files whose change counts as a charter / governance process update.
CHARTER_FILES = re.compile(r"^(FIPS/fip-0001\.md|Governance/|CODEOWNERS$|templates/|proposing\.md$|mission\.md$|AGENTS\.md$|CLAUDE\.md$)")
CORE_CHARTER_FILES = re.compile(r"^Core Devs List")
STATUS_LINE = re.compile(r"^\+\s*status:\s*\"?([A-Za-z ]+?)\"?\s*$", re.I | re.M)
NEW_PROPOSAL = re.compile(r"^(FIPS/fip-[^/]+\.md|FRCs/frc-[^/]+\.md)$")
DECISION_HEADING = re.compile(r"decision|action item|next step|outcome|resolution|takeaway|agreed|accepted|confirmed|key dates|final(ized)? scope", re.I)


def gh(path, paginate=True):
    cmd = ["gh", "api"] + (["--paginate"] if paginate else []) + [path]
    out = subprocess.run(cmd, capture_output=True, text=True)
    if out.returncode != 0:
        raise RuntimeError(f"gh api {path}: {out.stderr.strip()[:200]}")
    text = out.stdout.strip()
    if paginate and text.startswith("[") and "][" in text:
        text = text.replace("][", ",")
    return json.loads(text) if text else []


def month(ts):
    return ts[:7]


def item(title, url, date):
    return {"title": title, "url": url, "date": date[:10]}


def collect(since):
    items = defaultdict(lambda: defaultdict(list))
    participants = defaultdict(set)
    add = lambda ts, key, it: items[month(ts)][key].append(it) if month(ts) >= since else None

    # --- FIPs pull requests: status decisions, new proposals, charter updates, reviews ---
    prs = [p for p in gh(f"repos/{FIPS}/pulls?state=all&per_page=100") if (p["merged_at"] or p["created_at"])[:7] >= since or p["created_at"][:7] >= since]

    def pr_detail(p):
        n = p["number"]
        files = gh(f"repos/{FIPS}/pulls/{n}/files?per_page=100") if p["merged_at"] else []
        reviews = gh(f"repos/{FIPS}/pulls/{n}/reviews?per_page=100")
        comments = gh(f"repos/{FIPS}/pulls/{n}/comments?per_page=100")
        return p, files, reviews, comments

    with ThreadPoolExecutor(6) as ex:
        details = list(ex.map(pr_detail, prs))

    for p, files, reviews, comments in details:
        n, title, url, author = p["number"], p["title"], p["html_url"], p["user"]["login"]
        if p["created_at"][:7] >= since:
            participants[month(p["created_at"])].add(author)
        if p["merged_at"]:
            ts = p["merged_at"]
            for f in files:
                name = f["filename"]
                for status in STATUS_LINE.findall(f.get("patch") or ""):
                    label = f"{Path(name).stem.upper().replace('FIP-', 'FIP-').replace('FRC-', 'FRC-')} → {status.strip().title()}"
                    it = item(f"{label} (#{n})", url, ts)
                    add(ts, "fip_decisions", it)
                    add(ts, "fip_transitions", it)
                if f["status"] == "added" and NEW_PROPOSAL.match(name):
                    add(ts, "fip_transitions", item(f"New proposal {name.split('/')[-1]} (#{n})", url, ts))
            if any(CHARTER_FILES.match(f["filename"]) for f in files):
                add(ts, "charter_updates", item(f"{title} (#{n})", url, ts))
        for r in reviews:
            who = (r.get("user") or {}).get("login")
            if who and who != author and r.get("submitted_at") and (r.get("body") or r["state"] in ("APPROVED", "CHANGES_REQUESTED")):
                add(r["submitted_at"], "review_comments", item(f"Review by @{who} on #{n} {title}", r["html_url"], r["submitted_at"]))
                participants[month(r["submitted_at"])].add(who)
        for c in comments:
            who = (c.get("user") or {}).get("login")
            if who and who != author:
                add(c["created_at"], "review_comments", item(f"Review comment by @{who} on #{n} {title}", c["html_url"], c["created_at"]))
                participants[month(c["created_at"])].add(who)

    # --- FIPs Discussions: new governance discussions ---
    for d in gh(f"repos/{FIPS}/discussions?per_page=100"):
        if d["created_at"][:7] >= since:
            it = item(f"Discussion #{d['number']}: {d['title']}", d["html_url"], d["created_at"])
            add(d["created_at"], "gh_announcements", it)
            participants[month(d["created_at"])].add(d["user"]["login"])

    # --- Network upgrade thread posts ---
    for c in gh(f"repos/{COMMUNITY}/discussions/{UPGRADE_THREAD}/comments?per_page=100"):
        if c["created_at"][:7] >= since:
            it = item(f"Network upgrade thread post by @{c['user']['login']}", c["html_url"], c["created_at"])
            add(c["created_at"], "gh_announcements", it)
            add(c["created_at"], "network_updates", it)

    # --- Issues opened / closed in FIPs and core-devs ---
    for repo in (FIPS, CORE):
        for i in gh(f"repos/{repo}/issues?state=all&per_page=100&since={since}-01T00:00:00Z"):
            if "pull_request" in i:
                continue
            short = repo.split("/")[1]
            add(i["created_at"], "issue_updates", item(f"{short}#{i['number']} opened: {i['title']}", i["html_url"], i["created_at"]))
            if i.get("closed_at"):
                add(i["closed_at"], "issue_updates", item(f"{short}#{i['number']} closed: {i['title']}", i["html_url"], i["closed_at"]))

    # --- core-devs commits: notes, upgrade docs, README updates, Core Devs list ---
    for c in gh(f"repos/{CORE}/commits?since={since}-01T00:00:00Z&per_page=100"):
        if len(c.get("parents", [])) != 1:
            continue  # skip merge commits
        ts, msg = c["commit"]["committer"]["date"], c["commit"]["message"].split("\n")[0]
        it = item(f"core-devs: {msg}", c["html_url"], ts)
        add(ts, "network_updates", it)
        if re.search(r"core devs list|remove .* from core devs|add .* to core devs|meeting cadence", msg, re.I):
            add(ts, "charter_updates", it)

    # --- Core Devs meetings: agenda, recording, decisions ---
    meetings = core_devs_meetings(since)
    for m in meetings:
        mo = m["date"][:7]
        if m.get("agenda_url") and m.get("agenda_created") and m["agenda_created"] <= m["date"]:
            add(m["agenda_created"], "agendas", item(f"Core Devs #{m['n']} agenda (for {m['date']})", m["agenda_url"], m["agenda_created"]))
        if m.get("recording_url"):
            items[mo]["recordings"].append(item(f"Core Devs #{m['n']} recording ({m['date']})", m["recording_url"], m["date"]))
        if m.get("notes_url"):
            for d in m.get("decisions", []):
                items[mo]["decisions_ais"].append(item(f"#{m['n']}: {d}", m["notes_url"], m["date"]))

    out = {}
    for mo in sorted(items):
        out[mo] = {k: sorted(v, key=lambda x: x["date"]) for k, v in items[mo].items()}
        out[mo]["participants"] = sorted(participants.get(mo, []))
    return out, meetings


def core_devs_meetings(since):
    """Meetings from the core-devs README table, with agenda issue dates and decision lines from the notes."""
    readme = subprocess.run(["gh", "api", f"repos/{CORE}/contents/README.md", "--jq", ".content"],
                            capture_output=True, text=True).stdout
    import base64
    text = base64.b64decode(readme).decode("utf-8")
    issues = {i["number"]: i for i in gh(f"repos/{CORE}/issues?state=all&per_page=100&since=2024-01-01T00:00:00Z") if "pull_request" not in i}
    agenda_by_meeting = {}
    for i in issues.values():
        mt = re.search(r"Core Devs\s*#?(\d+)", i["title"], re.I)
        if mt and re.search(r"agenda|^core devs \d+$", i["title"], re.I):
            agenda_by_meeting[int(mt.group(1))] = i
    overrides = json.loads((ROOT / "data" / "manual.json").read_text(encoding="utf-8")).get("meetings", {})
    rows = {}
    for line in text.splitlines():
        mt = re.match(r"\s*(\d+)\s*\|\s*([^|]+?)\s*\|(.*)", line)
        if not mt:
            continue
        n, when, rest = int(mt.group(1)), mt.group(2), mt.group(3)
        try:
            date = datetime.strptime(re.sub(r"^\w+,\s*", "", when), "%B %d, %Y").date().isoformat()
        except ValueError:
            continue
        links = dict((k.lower(), u) for k, u in re.findall(r"\[(agenda|notes|meeting|video)[^\]]*\]\((https?://[^)\s]+)\)", rest, re.I))
        rows[n] = {"n": n, "date": date, "notes_url": links.get("notes"),
                   "recording_url": links.get("video") or links.get("meeting")}
    for n, i in agenda_by_meeting.items():
        rows.setdefault(n, {"n": n})
        rows[n]["agenda_url"] = i["html_url"]
        rows[n]["agenda_created"] = i["created_at"]
    for n, o in overrides.items():
        rows.setdefault(int(n), {"n": int(n)}).update(o)
    meetings = []
    for n, m in sorted(rows.items()):
        if not m.get("date"):
            continue
        if m["date"][:7] < since:
            continue
        m["agenda_created"] = m.get("agenda_created") or ""
        if m.get("agenda_created") and m["agenda_created"][:10] > m["date"]:
            m["agenda_created"] = ""
        m["decisions"] = m.get("decisions") or notes_decisions(n)
        meetings.append(m)
    return meetings


def notes_decisions(n):
    """Bullet or paragraph lines under decision-type headings in Meeting 00NN.md."""
    path = f"Core Dev Meetings/Meeting {n:04d}.md"
    out = subprocess.run(["gh", "api", f"repos/{CORE}/contents/{urllib.parse.quote(path)}", "--jq", ".content"],
                         capture_output=True, text=True)
    if out.returncode != 0 or not out.stdout.strip():
        return []
    import base64
    text = base64.b64decode(out.stdout).decode("utf-8", "replace")
    stack, found = [], []
    for line in text.splitlines():
        h = re.match(r"\s*(#+)\s*(.*)", line)
        if h:
            lvl = len(h.group(1))
            stack = [s for s in stack if s[0] < lvl] + [(lvl, bool(DECISION_HEADING.search(h.group(2))))]
            continue
        body = re.sub(r"^\s*([-*•]|\d+\.)\s+", "", line).strip()
        if any(s[1] for s in stack) and body and not body.startswith(("---", "|")):
            found.append(re.sub(r"[*_`]", "", body)[:160])
    return found


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--since", default="2024-07")
    args = ap.parse_args()
    data, meetings = collect(args.since)
    (ROOT / "data" / "items.json").write_text(json.dumps(data, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    (ROOT / "data" / "meetings.json").write_text(json.dumps(meetings, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"Wrote data/items.json ({len(data)} months) and data/meetings.json ({len(meetings)} meetings)")


if __name__ == "__main__":
    main()

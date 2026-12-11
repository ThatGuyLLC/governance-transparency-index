#!/usr/bin/env python3
"""
Collects the public GitHub record behind the GTI and writes data/items.json and
data/meetings.json.

The GTI grades the Filecoin Foundation governance team's own work, so this keeps
who did each thing (`by`). generate_governance_index.py then keeps only the work
of the people on the team that month (the `team` list in data/manual.json), so
changing the team or a tenure needs no new collection.

Needs the GitHub CLI (`gh`), signed in; it makes a few hundred API calls.
Run:  python3 collect.py [--since 2024-07]

Slack posts, blog posts and cancelled calls aren't on GitHub: they live in
data/manual.json and are merged in by generate_governance_index.py.
"""

import argparse
import base64
import json
import re
import subprocess
import urllib.parse
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent
FIPS = "filecoin-project/FIPs"
CORE = "filecoin-project/core-devs"
COMMUNITY = "filecoin-project/community"
UPGRADE_THREAD = 74  # filecoin-project/community Discussion: network upgrade announcements

STATUS_LINE = re.compile(r"^\+\s*status:\s*\"?([A-Za-z ]+?)\"?\s*$", re.I | re.M)
FIP_NUM = re.compile(r"\b(?:FIP|FRC)[-\s]?0*(\d{2,4})\b", re.I)


def gh(path, paginate=True):
    cmd = ["gh", "api"] + (["--paginate"] if paginate else []) + [path]
    out = subprocess.run(cmd, capture_output=True, text=True)
    if out.returncode != 0:
        raise RuntimeError(f"gh api {path}: {out.stderr.strip()[:200]}")
    text = out.stdout.strip()
    if paginate and text.startswith("[") and "][" in text:
        text = text.replace("][", ",")
    return json.loads(text) if text else []


def login(x):
    return ((x or {}).get("user") or {}).get("login") or ""


def fips_in(*texts):
    return sorted({int(n) for t in texts for n in FIP_NUM.findall(t or "")})


def item(title, url, date, by="", **extra):
    return {"title": title, "url": url, "date": date[:10], "by": by, **extra}


def collect(since):
    items = defaultdict(lambda: defaultdict(list))
    participants = defaultdict(set)
    records = {"prs": {}, "discussions": {}}

    def add(ts, key, it):
        if ts[:7] >= since:
            items[ts[:7]][key].append(it)

    # --- FIPs pull requests: status changes, reviews, PRs opened by each person ---
    # Every PR still open at the start of the window, or opened since, so stale ones count against the backlog.
    prs = [p for p in gh(f"repos/{FIPS}/pulls?state=all&per_page=100") if not p["closed_at"] or p["closed_at"][:7] >= since]

    def pr_detail(p):
        n = p["number"]
        files = gh(f"repos/{FIPS}/pulls/{n}/files?per_page=100") if p["merged_at"] else []
        reviews = gh(f"repos/{FIPS}/pulls/{n}/reviews?per_page=100")
        comments = gh(f"repos/{FIPS}/pulls/{n}/comments?per_page=100")
        convo = gh(f"repos/{FIPS}/issues/{n}/comments?per_page=100")
        merged_by = ""
        if p["merged_at"] and any(STATUS_LINE.search(f.get("patch") or "") for f in files):
            merged_by = login({"user": gh(f"repos/{FIPS}/pulls/{n}", paginate=False).get("merged_by")})
        return p, files, reviews, comments, convo, merged_by

    with ThreadPoolExecutor(6) as ex:
        details = list(ex.map(pr_detail, prs))

    for p, files, reviews, comments, convo, merged_by in details:
        n, title, url, author = p["number"], p["title"], p["html_url"], login(p)
        acts = sorted([(r.get("submitted_at") or "", login(r)) for r in reviews] + [(c["created_at"], login(c)) for c in comments + convo])
        acts = [(t[:10], who) for t, who in acts if t and who and who != author and not who.endswith("[bot]")]
        readme_fips = sorted({int(x) for f in files if f["filename"] == "README.md"
                              for line in (f.get("patch") or "").splitlines() if line.startswith("+")
                              for x in re.findall(r"fip-0*(\d+)\.md", line, re.I)})
        records["prs"][n] = {"title": title, "url": url, "author": author, "created": p["created_at"][:10],
                             "closed": (p["closed_at"] or "")[:10], "merged": (p["merged_at"] or "")[:10],
                             "draft": bool(p.get("draft")), "activity": acts, "readme_fips": readme_fips,
                             "status": [{"fip": int(m.group(2)), "status": st.strip().title()}
                                        for f in files for m in [re.search(r"(fip|frc)-0*(\d+)\.md$", f["filename"], re.I)]
                                        if m and f["status"] != "added" for st in STATUS_LINE.findall(f.get("patch") or "")],
                             "files": [f["filename"] for f in files]}
        if p["created_at"][:7] >= since:
            participants[p["created_at"][:7]].add(author)
            add(p["created_at"], "prs_opened", item(f"FIPs#{n} opened: {title}", url, p["created_at"], author, repo="FIPs"))
        approvers = sorted({login(r) for r in reviews if r["state"] == "APPROVED" and login(r) != author})
        if p["merged_at"]:
            ts = p["merged_at"]
            for f in files:
                name = f["filename"]
                m = re.search(r"(fip|frc)-0*(\d+)\.md$", name, re.I)
                for status in STATUS_LINE.findall(f.get("patch") or ""):
                    if not m or f["status"] == "added":
                        continue  # a new draft is the author's step, not a status decision
                    kind, num = m.group(1).upper(), int(m.group(2))
                    add(ts, "status_changes", item(f"{kind}-{num:04d} → {status.strip().title()} (#{n})", url, ts, author,
                                                   fip=num, status=status.strip().title(), pr=n,
                                                   approvers=approvers, merged_by=merged_by))
        for r in reviews:
            who = login(r)
            if who and who != author and r.get("submitted_at") and (r.get("body") or r["state"] in ("APPROVED", "CHANGES_REQUESTED")):
                add(r["submitted_at"], "reviews", item(f"Review on FIPs#{n} {title}", r["html_url"], r["submitted_at"], who, pr=n))
                participants[r["submitted_at"][:7]].add(who)
        for c in comments:
            who = login(c)
            if who and who != author:
                add(c["created_at"], "reviews", item(f"Review comment on FIPs#{n} {title}", c["html_url"], c["created_at"], who, pr=n))
                participants[c["created_at"][:7]].add(who)

    # --- core-devs pull requests opened ---
    for p in gh(f"repos/{CORE}/pulls?state=all&per_page=100"):
        if p["created_at"][:7] >= since:
            add(p["created_at"], "prs_opened", item(f"core-devs#{p['number']} opened: {p['title']}", p["html_url"], p["created_at"], login(p), repo="core-devs"))

    # --- Discussions and their comments: FIPs (FIP notices), core-devs (upgrade planning) ---
    def discussion_comments(repo, d):
        return d, gh(f"repos/{repo}/discussions/{d['number']}/comments?per_page=100")

    for repo, short in ((FIPS, "FIPs"), (CORE, "core-devs")):
        ds = [d for d in gh(f"repos/{repo}/discussions?per_page=100") if d["updated_at"][:7] >= since]
        with ThreadPoolExecutor(6) as ex:
            for d, cs in ex.map(lambda d: discussion_comments(repo, d), ds):
                t = d["title"]
                if repo == FIPS:
                    records["discussions"][d["number"]] = {
                        "title": t, "url": d["html_url"], "author": login(d), "created": d["created_at"][:10],
                        "activity": [(c["created_at"][:10], login(c)) for c in sorted(cs, key=lambda c: c["created_at"]) if login(c) != login(d)]}
                if d["created_at"][:7] >= since:
                    participants[d["created_at"][:7]].add(login(d))
                    add(d["created_at"], "discussions", item(f"{short} Discussion #{d['number']} opened: {t}", d["html_url"], d["created_at"],
                                                             login(d), repo=short, fips=fips_in(t, d.get("body"))))
                for c in cs:
                    add(c["created_at"], "discussion_comments", item(f"Post in {short} Discussion #{d['number']}: {t}", c["html_url"], c["created_at"],
                                                                     login(c), repo=short, fips=fips_in(t, c.get("body"))))

    # --- Network upgrade announcement thread ---
    for c in gh(f"repos/{COMMUNITY}/discussions/{UPGRADE_THREAD}/comments?per_page=100"):
        add(c["created_at"], "upgrade_thread", item("Post in the network upgrade announcements thread", c["html_url"], c["created_at"], login(c),
                                                    fips=fips_in(c.get("body"))))

    # --- Issues opened in FIPs and core-devs ---
    for repo in (FIPS, CORE):
        short = repo.split("/")[1]
        for i in gh(f"repos/{repo}/issues?state=all&per_page=100&since={since}-01T00:00:00Z"):
            if "pull_request" not in i:
                add(i["created_at"], "issues_opened", item(f"{short}#{i['number']} opened: {i['title']}", i["html_url"], i["created_at"], login(i), repo=short))

    # --- core-devs commits (notes, recordings, README, Core Devs list) ---
    for c in gh(f"repos/{CORE}/commits?since={since}-01T00:00:00Z&per_page=100"):
        if len(c.get("parents", [])) != 1:
            continue  # merge commits
        ts, msg = c["commit"]["committer"]["date"], c["commit"]["message"].split("\n")[0]
        add(ts, "core_commits", item(f"core-devs: {msg}", c["html_url"], ts, (c.get("author") or {}).get("login") or ""))

    meetings = core_devs_meetings(since)
    out = {}
    for mo in sorted(items):
        out[mo] = {k: sorted(v, key=lambda x: x["date"]) for k, v in items[mo].items()}
        out[mo]["participants"] = sorted(participants.get(mo, []))
    return out, meetings, records


def core_devs_meetings(since):
    """Calls from the core-devs README table, with the agenda issue and its author."""
    text = base64.b64decode(subprocess.run(["gh", "api", f"repos/{CORE}/contents/README.md", "--jq", ".content"],
                                           capture_output=True, text=True).stdout).decode("utf-8")
    agendas = {}
    for i in gh(f"repos/{CORE}/issues?state=all&per_page=100&since=2024-01-01T00:00:00Z"):
        mt = re.search(r"Core Devs\s*#?(\d+)", i["title"], re.I)
        if "pull_request" not in i and mt and re.search(r"agenda|^core devs \d+$", i["title"], re.I):
            agendas[int(mt.group(1))] = i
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
        rows[n] = {"n": n, "date": date, "notes_url": links.get("notes"), "recording_url": links.get("video") or links.get("meeting")}
    for n, i in agendas.items():
        rows.setdefault(n, {"n": n}).update(agenda_url=i["html_url"], agenda_created=i["created_at"], agenda_by=login(i))
    for n, o in overrides.items():
        rows.setdefault(int(n), {"n": int(n)}).update({k: v for k, v in o.items() if not k.startswith("_")})
    meetings = []
    for n, m in sorted(rows.items()):
        if not m.get("date") or m["date"][:7] < since:
            continue
        m["agenda_created"] = m.get("agenda_created") or ""
        m["decisions"] = m.get("decisions") or notes_decisions(n)
        if m.get("agenda_url"):
            m["agenda_comments"] = [{"by": login(c), "date": c["created_at"][:10], "url": c["html_url"]}
                                    for c in gh(f"repos/{CORE}/issues/{m['agenda_url'].rsplit('/', 1)[1]}/comments?per_page=100")]
        if m["agenda_created"][:10] > m["date"]:
            m["agenda_created"] = ""  # posted after the call: not an agenda in advance
        meetings.append(m)
    return meetings


DECISION_HEADING = re.compile(r"decision|action item|next step|outcome|resolution|takeaway|agreed|accepted|confirmed|key dates|final(ized)? scope", re.I)


def notes_decisions(n):
    """Lines under decision-type headings in Meeting 00NN.md."""
    path = f"Core Dev Meetings/Meeting {n:04d}.md"
    out = subprocess.run(["gh", "api", f"repos/{CORE}/contents/{urllib.parse.quote(path)}", "--jq", ".content"], capture_output=True, text=True)
    if out.returncode != 0 or not out.stdout.strip():
        return []
    text = base64.b64decode(out.stdout).decode("utf-8", "replace")
    stack, found = [], []
    for line in text.splitlines():
        h = re.match(r"\s*(#+)\s*(.*)", line)
        if h:
            lvl = len(h.group(1))
            stack = [x for x in stack if x[0] < lvl] + [(lvl, bool(DECISION_HEADING.search(h.group(2))))]
            continue
        body = re.sub(r"^\s*([-*•]|\d+\.)\s+", "", line).strip()
        if any(x[1] for x in stack) and body and not body.startswith(("---", "|")):
            found.append(re.sub(r"[*_`]", "", body)[:160])
    return found


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--since", default="2024-07")
    args = ap.parse_args()
    data, meetings, records = collect(args.since)
    (ROOT / "data" / "records.json").write_text(json.dumps(records, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    (ROOT / "data" / "items.json").write_text(json.dumps(data, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    (ROOT / "data" / "meetings.json").write_text(json.dumps(meetings, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"Wrote data/items.json ({len(data)} months) and data/meetings.json ({len(meetings)} meetings)")


if __name__ == "__main__":
    main()

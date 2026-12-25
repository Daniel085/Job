#!/usr/bin/env python3
"""List the postings a weekly round still has to look at: everything the sources found that the tracker
does not already account for. No date window, so a posting published the day before the window opened
cannot slip past (the gap that hid a role for a week in December 2026).

Usage:
  python3 -I scripts/untracked.py jobs/sweep-latest.json [more.json ...] [--pipeline jobs/pipeline.csv]
      [--tracker jobs/Similar-Job-Postings.md] [--max-age 60] [--json out.json]

Inputs are any mix of sweep-boards.py output (a list of postings), a sweep snapshot (a dict with "jobs"),
workday-search.py output, or careers-watch.py output. A posting counts as tracked
when its link appears in pipeline.csv or the tracker, or when pipeline.csv already has a row with the same
company and title (any stage, screened_out included). Everything else is listed, newest first, with the
quick screens applied as labels rather than drops, so the round still logs each screen-out:
  stale     first published more than --max-age days ago (60 by default)
  not-remote  the posting says nothing about remote work, or its board marks it hybrid or on-site
Rows labeled only "ok" are the ones to read and score.
"""
import argparse
import csv
import datetime as dt
import json
import os
import re
import sys


def norm_url(u):
    u = (u or "").strip().lower()
    u = re.sub(r"^https?://(www\.)?", "", u)
    u = u.split("?")[0].split("#")[0].rstrip("/")
    return re.sub(r"/(application|apply)$", "", u)


def norm(s):
    return re.sub(r"[^a-z0-9]+", " ", (s or "").lower()).strip()


def company_key(s):
    s = norm(s)
    s = re.sub(r"\b(inc|llc|ltd|corp|corporation|co|technologies|labs|ai|hq|the)\b", " ", s)
    return re.sub(r"\s+", "", s)


def load_postings(path):
    data = json.load(open(path))
    if isinstance(data, dict):
        data = data.get("jobs") or data.get("postings") or data.get("results") or []
    out = []
    for j in data:
        if not isinstance(j, dict):
            continue
        url = j.get("url") or j.get("link") or j.get("apply_url") or ""
        out.append({
            "company": j.get("company") or j.get("company_name") or "",
            "title": j.get("title") or "",
            "url": url,
            "date": (j.get("first_published") or j.get("date") or j.get("posted") or "")[:10],
            "location": j.get("location") or "",
            "remote": j.get("remote"),
            "comp": j.get("comp") or j.get("salary") or "",
            "source": j.get("ats") or j.get("source") or os.path.basename(path),
        })
    return out


def tracked_sets(pipeline, tracker):
    urls, pairs = set(), set()
    if pipeline and os.path.exists(pipeline):
        for r in csv.DictReader(open(pipeline, newline="")):
            if r.get("link"):
                urls.add(norm_url(r["link"]))
            pairs.add((company_key(r.get("company")), norm(r.get("role"))))
    if tracker and os.path.exists(tracker):
        for m in re.finditer(r"https?://[^\s)\]>\"']+", open(tracker).read()):
            urls.add(norm_url(m.group()))
    return urls, pairs


def label(p, today, max_age):
    tags = []
    if p["date"]:
        try:
            if (today - dt.date.fromisoformat(p["date"])).days > max_age:
                tags.append("stale")
        except ValueError:
            pass
    if p["remote"] is False or (p["remote"] is None and not re.search(r"remote", p["location"] or "", re.I)):
        tags.append("not-remote")
    return tags or ["ok"]


def untracked(postings, urls, pairs, today=None, max_age=60):
    today = today or dt.date.today()
    seen, out = set(), []
    for p in postings:
        u = norm_url(p["url"])
        key = (company_key(p["company"]), norm(p["title"]))
        if (u and u in urls) or key in pairs or u in seen or key in seen:
            continue  # the same title posted under several ids (one per city) shows once
        seen.update(x for x in (u, key) if x)
        out.append(dict(p, tags=label(p, today, max_age)))
    out.sort(key=lambda p: (p["tags"] != ["ok"], -(int(p["date"].replace("-", "")) if p["date"][:4].isdigit() else 0)))
    return out


def main():
    ap = argparse.ArgumentParser(description="Postings the tracker does not account for yet.")
    ap.add_argument("inputs", nargs="+")
    ap.add_argument("--pipeline", default="jobs/pipeline.csv")
    ap.add_argument("--tracker", default="jobs/Similar-Job-Postings.md")
    ap.add_argument("--max-age", type=int, default=60)
    ap.add_argument("--today", help="YYYY-MM-DD (for tests)")
    ap.add_argument("--json", help="also write the list here")
    a = ap.parse_args()
    postings = [p for path in a.inputs for p in load_postings(path)]
    urls, pairs = tracked_sets(a.pipeline, a.tracker)
    today = dt.date.fromisoformat(a.today) if a.today else None
    rows = untracked(postings, urls, pairs, today, a.max_age)
    ok = sum(r["tags"] == ["ok"] for r in rows)
    print(f"{len(postings)} postings read; {len(rows)} not in the tracker; {ok} to read and score.\n")
    for r in rows:
        print(f"{','.join(r['tags']):17s} {r['date'] or '----------'}  {r['company'][:22]:22s} {r['title'][:60]:60s} {r['url']}")
    if a.json:
        json.dump(rows, open(a.json, "w"), indent=1)
    return 0


if __name__ == "__main__":
    sys.exit(main())

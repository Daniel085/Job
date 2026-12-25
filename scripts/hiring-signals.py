#!/usr/bin/env python3
"""Hiring signals: which companies opened, reposted, and closed roles between two sweeps.

Usage:
  python3 -I scripts/hiring-signals.py                         # the last two snapshots in jobs/snapshots
  python3 -I scripts/hiring-signals.py --dir examples/jobs/snapshots
  python3 -I scripts/hiring-signals.py --old jobs/snapshots/2026-01-05.json --new jobs/snapshots/2026-01-19.json
  python3 -I scripts/hiring-signals.py --csv jobs/hiring-signals.csv --company northwind

Reads the dated snapshots sweep-boards.py writes and prints a Markdown section to paste under the
sweep's dated heading in jobs/Similar-Job-Postings.md (or a company brief). --csv also writes one row per
posting for a chart or spreadsheet.

  new        a link in the newer snapshot that no earlier snapshot had
  reposted   a new link whose company and title were seen before under a link that has since gone
  another    a new link whose company and title are already open under another link, or a second new
             link for the same title in this sweep (more headcount, or a second location)
  closed     a link in the older snapshot that is gone from the newer one, at a board that answered.
             A board that errored or was missing in the newer sweep is listed apart; its postings
             are not counted as closed.
  days open  from the posting's first-published date (or the first snapshot it appeared in) to the
             newer snapshot, or to the last snapshot that showed it, for a closed posting

The signal is only as wide as the sweep: boards not in the slug lists, and roles the title filter
drops, are invisible here. Workday and other systems are not snapshotted. When the two snapshots were
made with different title filters, only titles both filters keep are compared, and the report says so: a
title that one of them drops would look new or closed. If the filters have no posting in common, there is
nothing to compare and the script stops.
"""
import argparse
import csv
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import jobdata as jd  # noqa: E402


def key(j):
    return (jd.norm_company(j.get("company")), jd.norm_title(j.get("title")))


def compare(snaps):
    """snaps: loaded snapshots, oldest first. Compares the last two; uses all of them for history."""
    old, new = snaps[-2], snaps[-1]
    new_date = jd.parse_date(new["date"])
    old_urls = {j["url"]: j for j in old["jobs"]}
    new_urls = {j["url"]: j for j in new["jobs"]}

    first_seen, last_seen, history = {}, {}, {}
    for s in snaps:
        d = jd.parse_date(s["date"])
        for j in s["jobs"]:
            first_seen.setdefault(j["url"], d)
            last_seen[j["url"]] = d
            history.setdefault(key(j), set()).add(j["url"])
    seen_before = set()
    for s in snaps[:-1]:
        seen_before.update(j["url"] for j in s["jobs"])

    def opened(j):
        return jd.parse_date(j.get("first_published")) or first_seen.get(j["url"])

    rows = []
    claimed = set()  # titles that already have an earlier-seen open link, or a new link counted in this run
    for url, j in new_urls.items():
        if url in seen_before:
            claimed.add(key(j))
    # new links oldest first, so the first new link for a title is new or reposted and later ones are another
    for url, j in sorted(new_urls.items(), key=lambda kv: (kv[0] in seen_before, kv[1].get("first_published") or "", kv[0])):
        o = opened(j)
        days = (new_date - o).days if o and new_date else None
        if url in seen_before:
            status = "open"
        elif key(j) in claimed:
            status = "another"
        elif (history.get(key(j), set()) - {url}) & (seen_before - set(new_urls)):
            status = "reposted"
        else:
            status = "new"
        claimed.add(key(j))
        rows.append(dict(j, status=status, days_open=days, first_seen=first_seen.get(url)))

    unanswered = []
    for url, j in old_urls.items():
        if url in new_urls:
            continue
        if not jd.board_answered(new, j):
            unanswered.append(j)
            continue
        o = opened(j)
        end = last_seen.get(url)
        rows.append(dict(j, status="closed", days_open=(end - o).days if o and end else None,
                         first_seen=first_seen.get(url)))
    return old, new, rows, unanswered


def common_titles(snaps):
    """The snapshots cut to the titles that both of the last two filters keep, and a note when that applied."""
    f_old, f_new = snaps[-2].get("filter"), snaps[-1].get("filter")
    if not f_old or not f_new or (f_old.get("titles"), f_old.get("exclude") or "") == (f_new.get("titles"), f_new.get("exclude") or ""):
        return snaps, ""

    def keeps(title):
        return all(re.search(f.get("titles") or "", title, re.I)
                   and not (f.get("exclude") and re.search(f["exclude"], title, re.I)) for f in (f_old, f_new))

    cut = [dict(s, jobs=[j for j in s["jobs"] if keeps(j.get("title") or "")]) for s in snaps]
    left = [len(s["jobs"]) for s in cut[-2:]]
    if not any(left):
        sys.exit(f"The two snapshots used different title filters ({snaps[-2]['date']} and {snaps[-1]['date']}) with no "
                 "posting in common, so there is nothing to compare. If you changed your target roles, the next sweep "
                 "makes a pair that compares; until then use --old and --new on two snapshots from the same filter.")
    out = [len(s["jobs"]) - n for s, n in zip(snaps[-2:], left)]
    return cut, (f"The title filter changed between the two sweeps, so only titles both filters keep are compared "
                 f"(left out: {out[0]} from {snaps[-2]['date']}, {out[1]} from {snaps[-1]['date']}).")


def describe(j):
    bits = [j.get("location") or "", j.get("comp") or ""]
    if j.get("first_published"):
        bits.append(f"first published {j['first_published']}")
    if j.get("days_open") is not None:
        bits.append(f"{j['days_open']} days")
    return f"{j['company']}: {j['title']} ({'; '.join(b for b in bits if b)})"


def report(old, new, rows, unanswered, company=None, note=""):
    if company:
        rows = [r for r in rows if jd.same_company(r["company"], company)]
        unanswered = [u for u in unanswered if jd.same_company(u["company"], company)]
    out = [f"### Hiring signals, {old['date']} to {new['date']}", ""]
    boards = new.get("boards") or {}
    bad = sorted(b for b, s in boards.items() if s.startswith(("ERR", "no board")))
    if boards:
        out.append(f"Boards checked in the newer sweep: {len(boards)}; did not answer: {len(bad)}"
                   + (f" ({', '.join(bad)})." if bad else "."))
    if note:
        out.append(note)
    if unanswered:
        n = len(unanswered)
        out.append(f"Not counted as closed, because their board did not answer: {n} posting{'s' if n != 1 else ''}.")
    out.append("")

    per = {}
    for r in rows:
        p = per.setdefault(r["company"], {"open": 0, "new": 0, "reposted": 0, "another": 0, "closed": 0, "longest": 0})
        if r["status"] != "closed":
            p["open"] += 1
            p["longest"] = max(p["longest"], r["days_open"] or 0)
        if r["status"] in p and r["status"] != "open":
            p[r["status"]] += 1
    order = sorted(per.items(), key=lambda kv: (-(kv[1]["new"] + kv[1]["reposted"] + kv[1]["another"]), -kv[1]["open"], kv[0]))
    out.append(jd.md_table(
        ["Company", "Open now", "New", "Reposted", "Another opening", "Closed", "Longest open (days)"],
        [(c, p["open"], p["new"], p["reposted"], p["another"], p["closed"], p["longest"] or "") for c, p in order]))
    for status, title in [("new", "New postings"), ("reposted", "Reposted (the earlier posting closed)"),
                          ("another", "Another opening for a title already open"), ("closed", "Closed")]:
        items = sorted((r for r in rows if r["status"] == status), key=lambda r: (r["company"], r["title"]))
        if items:
            out += ["", f"**{title}:**"] + [f"- {describe(r)}" for r in items]
    stale = sorted((r for r in rows if r["status"] == "open" and (r["days_open"] or 0) >= 60),
                   key=lambda r: -(r["days_open"] or 0))
    if stale:
        out += ["", "**Open 60 days or more** (hard to fill, or not being worked):"] + [f"- {describe(r)}" for r in stale]
    return "\n".join(out)


def main():
    ap = argparse.ArgumentParser(description="Compare the last two sweep snapshots.")
    ap.add_argument("--dir", help="snapshot folder (default: jobs/snapshots)")
    ap.add_argument("--old", help="older snapshot file")
    ap.add_argument("--new", help="newer snapshot file")
    ap.add_argument("--company", help="limit the report to one board slug or company name")
    ap.add_argument("--csv", help="also write one row per posting to this CSV")
    a = ap.parse_args()

    if bool(a.old) != bool(a.new):
        ap.error("give both --old and --new, or neither")
    directory = a.dir or (os.path.dirname(os.path.abspath(a.old)) if a.old else None)
    snaps = [jd.load_snapshot(p) for p in jd.snapshot_paths(directory)]
    if a.old:
        old, new = jd.load_snapshot(a.old), jd.load_snapshot(a.new)
        if not (old["date"] < new["date"]):
            ap.error(f"--old ({old['date']}) must be dated before --new ({new['date']})")
        skip = {os.path.realpath(a.old), os.path.realpath(a.new)}
        # history: every snapshot in the folder dated before --old, then --old and --new themselves
        snaps = [s for s in snaps if s["date"] < old["date"] and os.path.realpath(s["path"]) not in skip] + [old, new]
    if len(snaps) < 2:
        sys.exit(f"Need two snapshots; found {len(snaps)} in {directory or jd.path('jobs', 'snapshots')}. "
                 "Run scripts/sweep-boards.py on two different days first.")
    snaps, note = common_titles(snaps)
    old, new, rows, unanswered = compare(snaps)
    print(report(old, new, rows, unanswered, a.company, note))
    if a.csv:
        fields = ["status", "company", "title", "url", "first_published", "first_seen", "days_open", "location", "remote", "comp"]
        with open(a.csv, "w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=fields, extrasaction="ignore")
            w.writeheader()
            for r in sorted(rows, key=lambda r: (r["company"], r["status"], r["title"])):
                w.writerow(r)
        print(f"\n{len(rows)} rows written to {a.csv}", file=sys.stderr)


if __name__ == "__main__":
    main()

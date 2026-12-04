#!/usr/bin/env python3
"""Gap study list: which gaps keep costing points in your fit analyses, and how often postings ask for them.

Usage:
  python3 -I scripts/gap-study.py                                       # jobs/Similar-Job-Postings.md + latest snapshot
  python3 -I scripts/gap-study.py --tracker examples/jobs/Similar-Job-Postings.md --snapshot-dir examples/jobs/snapshots
  python3 -I scripts/gap-study.py --term pricing="pricing|monetization|packaging" --term sql="\\bsql\\b"

Reads every "**Gap, {category}:**" line in the tracker's fit analyses (and the reasons in the below-threshold
tables), groups them by category, and ranks the categories by how many roles named them. For each category,
it counts how many postings in the newest sweep snapshot mention it, so a gap that recurs in the market ranks
above one that came up once.

Categories that are about the role rather than a skill (band, level, location, relocation, hybrid, title,
seniority) are listed apart: they are search filters, not study items. --skip changes that pattern; it is matched against the whole category name.

The output is the input to the study list. Claude turns the top categories into jobs/gap-study.md with a few
free sources each and an honest note of what studying can and cannot fix (reading about marketplaces is not
marketplace experience; the resume and letter still state the gap plainly).

--term NAME=REGEX adds or overrides the pattern used to find a category in posting text; by default the
category name itself is the pattern.
"""
import argparse
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import jobdata as jd  # noqa: E402

DEFAULT_SKIP = (r"^(?:pay|comp|compensation|salary|band|pay band|level|leveling|location|relocation|hybrid|on-?site|remote|"
                r"title|seniority|travel|time ?zone|geography)$")


def norm_cat(c):
    c = c.lower().strip().rstrip(".")
    c = re.sub(r"\s+", " ", c)
    return c


def main():
    ap = argparse.ArgumentParser(description="Rank recurring gaps from the tracker's fit analyses.")
    ap.add_argument("--tracker", action="append", help="tracker file(s); default jobs/Similar-Job-Postings.md")
    ap.add_argument("--snapshot-dir", default=jd.path("jobs", "snapshots"))
    ap.add_argument("--no-snapshot", action="store_true")
    ap.add_argument("--term", action="append", default=[], metavar="NAME=REGEX",
                    help="pattern for finding a category in posting text; repeatable")
    ap.add_argument("--skip", default=DEFAULT_SKIP, help="regex of categories that are filters, not study items")
    ap.add_argument("--min", type=int, default=1, help="list categories named by at least this many roles")
    a = ap.parse_args()

    trackers = a.tracker or [jd.path("jobs", "Similar-Job-Postings.md")]
    entries = []
    for t in trackers:
        if not os.path.exists(t):
            sys.exit(f"No tracker at {t}.")
        entries += jd.parse_tracker(t)

    terms = {}
    for s in a.term:
        name, _, rx = s.partition("=")
        if not rx:
            ap.error(f"--term needs NAME=REGEX, got {s!r}")
        terms[norm_cat(name)] = re.compile(rx, re.I)

    cats = {}
    for e in entries:
        label = e["title"] + (f", {e['company']}" if e.get("company") else "")
        for cat, text in e["gaps"]:
            c = cats.setdefault(norm_cat(cat), {"roles": [], "scores": [], "texts": [], "below_mentions": 0})
            c["roles"].append(label)
            c["scores"].append(e["score"])
            c["texts"].append(text)
    # below-threshold reasons have no category; count a mention when a known category's pattern appears
    for e in entries:
        if not e["below"]:
            continue
        for name, c in cats.items():
            rx = terms.get(name) or re.compile(r"\b" + re.escape(name) + r"\b", re.I)
            if rx.search(e.get("reason") or ""):
                c["below_mentions"] += 1
                c["roles"].append(e["title"] + " (below threshold)")
                c["scores"].append(e["score"])

    postings, snap_date = [], None
    if not a.no_snapshot:
        paths = jd.snapshot_paths(a.snapshot_dir)
        if paths:
            snap = jd.load_snapshot(paths[-1])
            postings, snap_date = snap["jobs"], snap["date"]

    skip = re.compile(a.skip, re.I)
    study, filters = [], []
    for name, c in cats.items():
        rx = terms.get(name) or re.compile(r"\b" + re.escape(name) + r"\b", re.I)
        market = sum(1 for j in postings if rx.search(f"{j.get('title', '')} {j.get('desc', '')}"))
        scores = [s for s in c["scores"] if s is not None]
        row = (name, len(c["roles"]), round(sum(scores) / len(scores)) if scores else "",
               f"{market} of {len(postings)}" if postings else "", "; ".join(c["roles"][:3]),
               c["texts"][0][:140] if c["texts"] else "")
        if len(c["roles"]) < a.min:
            continue
        (filters if skip.search(name) else study).append((len(c["roles"]) + (market / max(1, len(postings))), row))

    head = ["Gap", "Roles naming it", "Their average score", f"Postings mentioning it ({snap_date})" if snap_date else "Postings mentioning it",
            "Roles (first three)", "How it was put"]
    print(f"### Recurring gaps ({len(entries)} roles read from {', '.join(os.path.relpath(t) for t in trackers)})\n")
    print("**Study items** (ranked by roles naming the gap, then by how often postings mention it)\n")
    print(jd.md_table(head, [r for _, r in sorted(study, key=lambda x: -x[0])]) if study else "None found.")
    if filters:
        print("\n**Search filters, not study items** (adjust the sweep or Profile.md's preferences instead)\n")
        print(jd.md_table(head, [r for _, r in sorted(filters, key=lambda x: -x[0])]))
    if not postings and not a.no_snapshot:
        print("\nNo snapshot found, so market mentions are blank. Run scripts/sweep-boards.py to make one.")


if __name__ == "__main__":
    main()

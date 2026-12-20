#!/usr/bin/env python3
"""Pay bands from posted ranges: what roles like yours pay, by level, remote rule, and slice.

Usage:
  python3 -I scripts/pay-bands.py                                   # jobs/pipeline.csv + latest snapshot
  python3 -I scripts/pay-bands.py --pipeline examples/jobs/pipeline.csv --snapshot-dir examples/jobs/snapshots
  python3 -I scripts/pay-bands.py --slice api="api|platform|developer|sdk" --slice payments="payment|checkout|billing"
  python3 -I scripts/pay-bands.py --level Staff --remote remote --figure 220000
  python3 -I scripts/pay-bands.py --tracker jobs/Similar-Job-Postings.md   # when you keep no pipeline.csv

Sources, de-duplicated by link (then by company and title):
  --pipeline   jobs/pipeline.csv, columns comp_min and comp_max (default, if the file exists)
  --snapshot   the newest file in jobs/snapshots, its "comp" text (default, if any exist); --all-snapshots
               reads every snapshot instead, for a longer view
  --tracker    the "Compensation:" lines and below-threshold rows of a tracker (only when named)

Bands are base pay as posted. The parser takes the first two dollar amounts in a band's text, so a
posting with several location tiers counts at its first tier; hourly figures are skipped. Levels come
from the title (Director and above, Principal, Staff or Group, Senior, No level in title; a title that
names no level is senior at some companies and in some fields, so read that row with care). Fewer than four
bands in a group shows the median only.

--figure N reports where a number sits against the band tops in the filtered set: useful before a
recruiter asks for your expectation. The number you give a recruiter is yours; this only shows the market.
"""
import argparse
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import jobdata as jd  # noqa: E402


def from_pipeline(p):
    out = []
    for r in jd.read_csv(p):
        try:
            lo, hi = int(float(r.get("comp_min") or 0)), int(float(r.get("comp_max") or 0))
        except ValueError:
            continue
        if not hi:
            continue
        out.append({"company": r.get("company", ""), "title": r.get("role", ""), "link": r.get("link", ""),
                    "low": lo or hi, "high": hi,
                    "remote": {"yes": "remote", "hybrid": "hybrid", "no": "on-site"}.get((r.get("remote") or "").lower(), "unknown"),
                    "text": f"{r.get('role', '')} {r.get('notes', '')}", "source": "pipeline",
                    "date": r.get("found_date", "")})
    return out


def from_snapshot(snap):
    out = []
    for j in snap["jobs"]:
        band = jd.parse_band(j.get("comp"))
        if not band:
            continue
        out.append({"company": j.get("company", ""), "title": j.get("title", ""), "link": j.get("url", ""),
                    "low": band[0], "high": band[1],
                    "remote": jd.remote_rule(j.get("location", ""), j.get("remote")),
                    "text": f"{j.get('title', '')} {j.get('dept', '')} {(j.get('desc') or '')[:3000]}",
                    "source": "snapshot " + snap["date"], "date": j.get("first_published") or snap["date"]})
    return out


def from_tracker(p):
    out = []
    for e in jd.parse_tracker(p):
        text = e.get("compensation") if not e["below"] else e.get("detail")
        band = jd.parse_band(text)
        if not band:
            continue
        loc = e.get("location", "") if not e["below"] else (e.get("detail") or "")
        company = e.get("company", "")
        if e["below"] and not company and "," in e["title"]:
            company = e["title"].rsplit(",", 1)[1].strip()  # "Role, Area, Company" in the example table
        out.append({"company": company, "title": e["title"], "link": e.get("link", ""),
                    "low": band[0], "high": band[1], "remote": jd.remote_rule(loc), "text": e["title"],
                    "source": "tracker", "date": e.get("posted", "")})
    return out


def dedupe(rows):
    """One band per posting: same link, or the same company with the same title or the same band."""
    seen_links, seen, out = set(), [], []
    for r in rows:
        link = (r.get("link") or "").rstrip("/")
        if link and link in seen_links:
            continue
        t, band = jd.norm_title(r["title"]), (r["low"], r["high"])
        if r["company"] and any(jd.same_company(r["company"], c2) and (t == t2 or band == b2) for c2, t2, b2 in seen):
            continue
        if link:
            seen_links.add(link)
        seen.append((r["company"], t, band))
        out.append(r)
    return out


def summarize(rows, label_fn, order=None):
    groups = {}
    for r in rows:
        groups.setdefault(label_fn(r), []).append(r)
    keys = [k for k in (order or []) if k in groups] + sorted(k for k in groups if k not in (order or []))
    table = []
    for g in keys:
        rs = groups[g]
        lows = [r["low"] for r in rs]
        p25, med, p75 = jd.quartiles([r["high"] for r in rs])
        table.append((g, len(rs), jd.k(jd.quartiles(lows)[1]), jd.k(p25), jd.k(med), jd.k(p75), jd.k(max(r["high"] for r in rs))))
    return jd.md_table(["Group", "Bands", "Median bottom", "Top, 25th pct", "Top, median", "Top, 75th pct", "Highest top"], table)


def main():
    ap = argparse.ArgumentParser(description="Summarize posted pay bands.")
    ap.add_argument("--pipeline", default=jd.path("jobs", "pipeline.csv"))
    ap.add_argument("--snapshot-dir", default=jd.path("jobs", "snapshots"))
    ap.add_argument("--all-snapshots", action="store_true", help="read every snapshot, not only the newest")
    ap.add_argument("--no-snapshot", action="store_true")
    ap.add_argument("--tracker", help="also read bands from this tracker file")
    ap.add_argument("--slice", action="append", default=[], metavar="NAME=REGEX",
                    help="a named group matched against title, team, and description; repeatable")
    ap.add_argument("--company", help="keep one company (board slug or name)")
    ap.add_argument("--level", help="keep one level (matches the start of the level name, e.g. Staff)")
    ap.add_argument("--remote", choices=["remote", "hybrid", "on-site", "unknown"])
    ap.add_argument("--since", help="keep bands found or published on or after this date (YYYY-MM-DD)")
    ap.add_argument("--figure", type=int, help="a base salary to place against the band tops")
    a = ap.parse_args()

    rows = from_pipeline(a.pipeline)
    if not a.no_snapshot:
        paths = jd.snapshot_paths(a.snapshot_dir)
        for p in (reversed(paths) if a.all_snapshots else paths[-1:]):
            rows += from_snapshot(jd.load_snapshot(p))
    if a.tracker:
        rows += from_tracker(a.tracker)
    rows = dedupe(rows)
    for r in rows:
        r["level"] = jd.level(r["title"])
    if a.company:
        rows = [r for r in rows if jd.same_company(r["company"], a.company)]
    if a.level:
        rows = [r for r in rows if r["level"].lower().startswith(a.level.lower())]
    if a.remote:
        rows = [r for r in rows if r["remote"] == a.remote]
    if a.since:
        since = jd.parse_date(a.since)
        rows = [r for r in rows if (jd.parse_date(r["date"]) or since) >= since]
    if not rows:
        sys.exit("No bands found. Check --pipeline, --snapshot-dir, or --tracker, and the filters.")

    sources = sorted({r["source"] for r in rows})
    print(f"### Pay bands ({len(rows)} posted base ranges; sources: {', '.join(sources)})\n")
    print("**By level**\n")
    print(summarize(rows, lambda r: r["level"], jd.LEVELS))
    print("\n**By level and remote rule**\n")
    print(summarize(rows, lambda r: f"{r['level']}, {r['remote']}",
                    [f"{l}, {m}" for l in jd.LEVELS for m in ("remote", "hybrid", "on-site", "unknown")]))
    slices = []
    for s in a.slice:
        name, _, rx = s.partition("=")
        if not rx:
            ap.error(f"--slice needs NAME=REGEX, got {s!r}")
        slices.append((name, re.compile(rx, re.I)))
    if slices:
        tagged = []
        for r in rows:
            for name, rx in slices:
                if rx.search(r["text"]):
                    tagged.append(dict(r, slice=name))
        print("\n**By slice** (a band can fall in more than one)\n")
        print(summarize(tagged, lambda r: r["slice"], [n for n, _ in slices]) if tagged else "No band matched a slice.")
    if a.figure:
        tops = sorted(r["high"] for r in rows)
        at_or_above = sum(1 for t in tops if a.figure >= t)
        within = sum(1 for r in rows if r["low"] <= a.figure <= r["high"])
        print(f"\n**{jd.k(a.figure)} against these {len(rows)} bands:** at or above the top of {at_or_above} "
              f"({round(100 * at_or_above / len(rows))}%); inside {within}; under the bottom of "
              f"{sum(1 for r in rows if a.figure < r['low'])}.")


if __name__ == "__main__":
    main()

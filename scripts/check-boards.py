#!/usr/bin/env python3
"""Find where the sweep's dead board names went.

Usage:
  python3 -I scripts/check-boards.py [jobs/snapshots/YYYY-MM-DD.json] [--add system:name,...]

Reads the latest sweep snapshot (or the one named), takes every company that answered "no board" on
every system the sweep asked it on, and tries the name on all seven systems the sweep reads (Greenhouse,
Ashby, Lever, Workable, SmartRecruiters, Recruitee, Rippling). Prints three lists:
  moved     the name answers on another system: add it to that list (Kong moved from Lever to Ashby)
  partial   the company answers on one system; the other lists' entries for it are dead weight
  not found no system answers to this name: find the careers page by hand, fix the name (Glean's
            Greenhouse board is "gleanwork"), or move the company to jobs/watchlist.txt
A name can belong to a different company on another system (in December 2026 "oasis" on Greenhouse was a
physical-therapy clinic, not Oasis Security, and "gong" on SmartRecruiters was a Polish agency), so each
match prints a sample title and the opening of a description. Read them, then add only the real moves:
  python3 -I scripts/check-boards.py --add ashby:kong,greenhouse:tailscale
--add puts each system:name on that system's list in scripts/sweep-boards.py and takes the name off the
lists where it answered "no board". Names that answer nowhere are left alone; a board can be down a day.
"""
import argparse
import concurrent.futures as cf
import glob
import importlib.util
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("sweep", os.path.join(HERE, "sweep-boards.py"))
sweep = importlib.util.module_from_spec(spec)
spec.loader.exec_module(sweep)

SYSTEMS = {"greenhouse": (sweep.gh, "GREENHOUSE"), "ashby": (sweep.ashby, "ASHBY"), "lever": (sweep.lever, "LEVER"),
           "workable": (sweep.workable, "WORKABLE"), "smartrecruiters": (sweep.smartrecruiters, "SMARTRECRUITERS"),
           "recruitee": (sweep.recruitee, "RECRUITEE"), "rippling": (sweep.rippling, "RIPPLING")}


def latest_snapshot():
    snaps = sorted(glob.glob(os.path.join(HERE, "..", "jobs", "snapshots", "*.json")))
    return snaps[-1] if snaps else None


def classify(boards):
    """boards: {"system:slug": status}. Returns (dead slugs, slugs alive somewhere with their dead entries)."""
    by_slug = {}
    for key, status in boards.items():
        system, slug = key.split(":", 1)
        by_slug.setdefault(slug, {})[system] = status
    dead = sorted(s for s, st in by_slug.items() if all(v == "no board" for v in st.values()))
    partial = {s: sorted(k for k, v in st.items() if v == "no board")
               for s, st in by_slug.items() if s not in dead and any(v == "no board" for v in st.values())}
    return dead, partial


def probe(slug):
    sweep.TITLE_RE, sweep.EXCLUDE_RE = re.compile("."), re.compile("^$")
    found = []
    for system, (fn, _) in SYSTEMS.items():
        try:
            res = fn(slug)
        except Exception:  # noqa
            res = None
        if res:  # a board with no postings at all tells us nothing; require at least one
            found.append((system, len(res), f"{res[0]['title'][:45]} | {(res[0].get('desc') or '').strip()[:70]}"))
    return slug, found


def edit_lists(path, add, remove):
    src = open(path).read()
    for system, (_, var) in SYSTEMS.items():
        m = re.search(rf'^{var} = """(.*?)"""', src, re.S | re.M)
        if not m:
            continue
        words = m.group(1).split()
        words = [w for w in words if (system, w) not in remove]
        words += [s for (sy, s) in add if sy == system and s not in words]
        body = "\n".join(" ".join(words[i:i + 14]) for i in range(0, len(words), 14))
        src = src[:m.start(1)] + body + ("\n" if "\n" in m.group(1) else "") + src[m.end(1):]
    open(path, "w").write(src)


def main():
    ap = argparse.ArgumentParser(description="Find where dead board names went.")
    ap.add_argument("snapshot", nargs="?")
    ap.add_argument("--add", help="comma-separated system:name pairs to add (after reading the samples)")
    a = ap.parse_args()
    path = a.snapshot or latest_snapshot()
    if not path:
        sys.exit("No snapshot found; run scripts/sweep-boards.py first.")
    boards = json.load(open(path)).get("boards", {})
    dead, _ = classify(boards)
    print(f"{os.path.basename(path)}: {len(dead)} names answer nowhere they were asked; probing all systems.\n")
    with cf.ThreadPoolExecutor(max_workers=12) as ex:
        results = dict(ex.map(probe, dead))
    moved = {s: f for s, f in results.items() if f}
    missing = [s for s, f in results.items() if not f]
    print(f"Moved ({len(moved)}):")
    for s, f in sorted(moved.items()):
        for sy, n, sample in f:
            print(f"  {sy + ':' + s:32s} {n:4d} postings  {sample}")
    print(f"\nNot found ({len(missing)}): find the careers page, fix the name, or add to jobs/watchlist.txt")
    print("  " + " ".join(missing))
    if a.add:
        add = {tuple(x.strip().split(":", 1)) for x in a.add.split(",") if ":" in x}
        bad = [x for x in add if x[0] not in SYSTEMS]
        if bad:
            sys.exit(f"Unknown system in --add: {bad}")
        names = {n for _, n in add}
        remove = {(sy, n) for key, st in boards.items() if st == "no board"
                  for sy, n in [key.split(":", 1)] if n in names} - add
        edit_lists(os.path.join(HERE, "sweep-boards.py"), add, remove)
        print(f"\nsweep-boards.py: {len(add)} names added, {len(remove)} dead entries removed.")

if __name__ == "__main__":
    main()

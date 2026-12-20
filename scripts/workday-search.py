#!/usr/bin/env python3
"""Search large employers' Workday career sites by title.

Usage:
  python3 -I scripts/workday-search.py tenant:wdN:site [tenant:wdN:site ...] [--query "senior accountant"]

Each target is the three parts of a Workday careers URL: https://<tenant>.<wdN>.myworkdayjobs.com/<site>
(for example workday:wd5:Workday, adobe:wd5:external_experienced). Open the company's careers page once
in a browser to read them off the address bar. Some tenants refuse scripted searches (HTTP 401 or 422);
search those in the browser instead.

Searches for the "queries" in jobs/target-roles.json (or each --query) and keeps results whose titles match
that file's titles and seniority; scripts/targets.py explains the file, and --preset or --titles replace it
for one run. With --query and no targets at all, every result is listed. The number of results the title
filter dropped is printed, so an empty list can be told from an empty site.

Prints each matching posting with its location, Workday's remote type, and age. Read the posting itself
before scoring it. Python 3 standard library only.
"""
import argparse
import json
import os
import sys
import urllib.request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import targets  # noqa: E402


def search(tenant, wd, site, query):
    url = f"https://{tenant}.{wd}.myworkdayjobs.com/wday/cxs/{tenant}/{site}/jobs"
    body = json.dumps({"appliedFacets": {}, "limit": 20, "offset": 0, "searchText": query}).encode()
    req = urllib.request.Request(url, data=body, headers={"Content-Type": "application/json",
                                                          "Accept": "application/json", "User-Agent": "Mozilla/5.0"})
    return json.load(urllib.request.urlopen(req, timeout=25)).get("jobPostings", [])


def plan(a, root=targets.ROOT):
    """(title filter or None, search texts) for this run."""
    try:
        target = targets.choose(a.preset, a.titles, a.exclude, root)
    except targets.TargetError as e:
        if a.query and not (a.preset or a.titles or a.exclude or os.path.exists(os.path.join(root, targets.FILE))):
            return None, a.query
        sys.exit(str(e))
    if not (a.query or target.queries):
        sys.exit('Nothing to search for: pass --query "job title", or add "queries" to jobs/target-roles.json.')
    return target, a.query or target.queries


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("targets", nargs="+", help="tenant:wdN:site")
    ap.add_argument("--query", action="append",
                    help='search text; repeat for several (default: "queries" in jobs/target-roles.json)')
    targets.add_args(ap)
    a = ap.parse_args()
    target, queries = plan(a)
    for t in a.targets:
        try:
            tenant, wd, site = t.split(":")
        except ValueError:
            print(f"== {t}: expected tenant:wdN:site")
            continue
        seen, dropped = [], set()
        try:
            for q in queries:
                for j in search(tenant, wd, site, q):
                    if target and not target.matches_senior(j["title"]):
                        dropped.add(j.get("externalPath") or j["title"])
                    else:
                        line = (f"{j['title']} | {j.get('locationsText', '')} | {j.get('remoteType', '') or 'n/a'} | "
                                f"{j.get('postedOn', '')} | https://{tenant}.{wd}.myworkdayjobs.com/{site}{j.get('externalPath', '')}")
                        if line not in seen:
                            seen.append(line)
        except Exception as e:
            print(f"== {tenant}: {str(e)[:80]} (search it in the browser)")
            continue
        note = f" ({len(dropped)} other results dropped by the title filter)" if dropped else ""
        print(f"== {tenant}: {len(seen)} match{'es' if len(seen) != 1 else ''}{note}")
        for line in seen:
            print("   " + line)


if __name__ == "__main__":
    main()

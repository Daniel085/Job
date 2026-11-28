#!/usr/bin/env python3
"""Search large employers' Workday career sites by title.

Usage:
  python3 -I scripts/workday-search.py tenant:wdN:site [tenant:wdN:site ...] [--query "principal product manager"]

Each target is the three parts of a Workday careers URL: https://<tenant>.<wdN>.myworkdayjobs.com/<site>
(for example workday:wd5:Workday, adobe:wd5:external_experienced). Open the company's careers page once
in a browser to read them off the address bar. Some tenants refuse scripted searches (HTTP 401 or 422);
search those in the browser instead.

Prints each matching posting with its location, Workday's remote type, and age. Read the posting itself
before scoring it. Python 3 standard library only.
"""
import argparse
import json
import re
import urllib.request

TITLE = re.compile(r"product (manager|management)", re.I)
LEVEL = re.compile(r"principal|staff|director|lead|head|group", re.I)


def search(tenant, wd, site, query):
    url = f"https://{tenant}.{wd}.myworkdayjobs.com/wday/cxs/{tenant}/{site}/jobs"
    body = json.dumps({"appliedFacets": {}, "limit": 20, "offset": 0, "searchText": query}).encode()
    req = urllib.request.Request(url, data=body, headers={"Content-Type": "application/json",
                                                          "Accept": "application/json", "User-Agent": "Mozilla/5.0"})
    return json.load(urllib.request.urlopen(req, timeout=25)).get("jobPostings", [])


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("targets", nargs="+", help="tenant:wdN:site")
    ap.add_argument("--query", action="append",
                    help="search text; repeat for several (default: principal, staff, and director product queries)")
    a = ap.parse_args()
    queries = a.query or ["principal product manager", "staff product manager", "director product management"]
    for t in a.targets:
        try:
            tenant, wd, site = t.split(":")
        except ValueError:
            print(f"== {t}: expected tenant:wdN:site")
            continue
        seen = []
        try:
            for q in queries:
                for j in search(tenant, wd, site, q):
                    if TITLE.search(j["title"]) and LEVEL.search(j["title"]) and "marketing" not in j["title"].lower():
                        line = (f"{j['title']} | {j.get('locationsText', '')} | {j.get('remoteType', '') or 'n/a'} | "
                                f"{j.get('postedOn', '')} | https://{tenant}.{wd}.myworkdayjobs.com/{site}{j.get('externalPath', '')}")
                        if line not in seen:
                            seen.append(line)
        except Exception as e:
            print(f"== {tenant}: {str(e)[:80]} (search it in the browser)")
            continue
        print(f"== {tenant}: {len(seen)} match{'es' if len(seen) != 1 else ''}")
        for line in seen:
            print("   " + line)


if __name__ == "__main__":
    main()

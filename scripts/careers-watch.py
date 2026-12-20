#!/usr/bin/env python3
"""Check a short list of company careers pages that no board API covers, and list matching titles on them.

Usage:
  python3 -I scripts/careers-watch.py [jobs/watchlist.txt] [--out jobs/watchlist-latest.json]

jobs/watchlist.txt has one company per line: `Company | https://careers.example.com/jobs`. Lines
starting with # are comments. Keep it short (10 to 20 companies you actually want); every other company
belongs on a board list in scripts/sweep-boards.py or a Workday tenant in workday-search.py.

For each page the script reads the links and headings in the HTML, keeps the ones whose text matches the
titles in jobs/target-roles.json (or --preset / --titles), and writes them in the sweep's format, so scripts/untracked.py
can take the file with the sweep's. Many careers pages draw their listings with JavaScript; those come
back with no titles and are marked "check in browser". Open those in the built-in browser during the
round, or find the hiring system behind them (scripts/check-boards.py) and move them to a board list.
"""
import argparse
import datetime as dt
import html
import importlib.util
import json
import os
import re
import sys
import urllib.parse

HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("sweep", os.path.join(HERE, "sweep-boards.py"))
sweep = importlib.util.module_from_spec(spec)
spec.loader.exec_module(sweep)
targets = sweep.targets

BOARD_HOSTS = re.compile(r"greenhouse\.io|ashbyhq\.com|lever\.co|workable\.com|smartrecruiters\.com|recruitee\.com|"
                         r"rippling\.com|myworkdayjobs\.com|icims\.com|bamboohr\.com|teamtailor\.com|jobvite\.com", re.I)


def read_watchlist(path):
    out = []
    for line in open(path):
        line = line.strip()
        if not line or line.startswith("#") or "|" not in line:
            continue
        company, url = (x.strip() for x in line.split("|", 1))
        out.append((company, url))
    return out


def titles_on(page, base, target):
    found = []
    for m in re.finditer(r'<a\b[^>]*href="([^"]+)"[^>]*>(.*?)</a>', page, re.S | re.I):
        text = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", m.group(2)))).strip()
        if 4 < len(text) < 140 and target.matches(text):
            found.append((text, urllib.parse.urljoin(base, html.unescape(m.group(1)))))
    return list(dict.fromkeys(found))


def check(company, url, target):
    r = sweep.requests.get(url, headers=sweep.HDRS, timeout=sweep.TIMEOUT)
    if r.status_code != 200:
        return {"company": company, "url": url, "status": f"HTTP {r.status_code}", "jobs": [], "board": ""}
    page = sweep.body_of(r)
    board = BOARD_HOSTS.search(page)
    jobs = [{"ats": "careers-page", "company": company, "title": t, "location": "", "date": "",
             "first_published": "", "url": u, "remote": None, "comp": "", "desc": ""} for t, u in titles_on(page, url, target)]
    status = f"{len(jobs)} matching titles" if jobs else "no titles in the HTML: check in browser"
    return {"company": company, "url": url, "status": status, "jobs": jobs,
            "board": board.group().lower() if board else ""}


def main():
    ap = argparse.ArgumentParser(description="Matching titles on watched careers pages.")
    ap.add_argument("watchlist", nargs="?", default="jobs/watchlist.txt")
    ap.add_argument("--out", default="jobs/watchlist-latest.json")
    targets.add_args(ap)
    a = ap.parse_args()
    target = targets.from_args(a)
    if not os.path.exists(a.watchlist):
        sys.exit(f"No watchlist at {a.watchlist}; see examples/jobs/watchlist.txt.")
    jobs = []
    for company, url in read_watchlist(a.watchlist):
        try:
            res = check(company, url, target)
        except Exception as e:  # noqa
            res = {"company": company, "url": url, "status": f"ERR {type(e).__name__}", "jobs": [], "board": ""}
        hint = f"  (page links to {res['board']}: try scripts/check-boards.py)" if res["board"] else ""
        print(f"{company[:24]:24s} {res['status']}{hint}", file=sys.stderr)
        for j in res["jobs"]:
            print(f"    {j['title'][:70]:70s} {j['url']}", file=sys.stderr)
        jobs.extend(res["jobs"])
    json.dump({"date": dt.date.today().isoformat(), "jobs": jobs}, open(a.out, "w"), indent=1)
    print(f"\n{len(jobs)} titles written to {a.out}", file=sys.stderr)


if __name__ == "__main__":
    main()

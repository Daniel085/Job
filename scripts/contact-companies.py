#!/usr/bin/env python3
"""Find job boards at the companies your LinkedIn connections work at, and list their senior product roles.

Usage:
  python3 -I scripts/contact-companies.py <Connections.csv> <out.json> [--titles REGEX] [--locations REGEX]

<Connections.csv> comes from LinkedIn's data export (see docs/Network-Lead-Research.md, "Companies your
contacts work at"). Keep it outside this repository: it holds other people's names and emails. The script
reads only the Company column and never writes a name.

For each company it guesses board slugs from the name and tries Greenhouse, Ashby, and Lever. Boards
already in scripts/sweep-boards.py are reported as "already swept" and not fetched again. On each board it
finds, it keeps titles that match --titles (default: senior product management) and locations that match
--locations (default: remote or United States). Read every match on the employer's own posting before
scoring it: a slug guessed from a generic word ("university", "seed") can hit the wrong company's board.

Writes <out.json> (every company: connection count, board found, matching roles) and prints a summary.
Python 3 standard library only. Run it with the Bash sandbox off if your sandbox blocks network access.
"""
import argparse
import concurrent.futures as cf
import csv
import json
import os
import re
import sys
import urllib.request
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
HDRS = {"User-Agent": "Mozilla/5.0"}
SUFFIX = re.compile(r"(inc|llc|ltd|corp|corporation|company|co|group|holdings|technologies|technology|systems|"
                    r"solutions|labs|software|ai|hq|gmbh|plc|the)\.?", re.I)
DEFAULT_TITLES = (r"(principal|staff|lead|head|director|group|senior|sr\.?|vp|chief).{0,40}product (manager|management|lead)|"
                  r"head of product|product.{0,20}(director|lead)")
EXCLUDE = re.compile(r"marketing|design|analyst|operations|counsel|support|specialist|engineer|sales|account|intern|associate product", re.I)
DEFAULT_LOCATIONS = r"remote|united states|\bus\b|usa|anywhere|north america"


def known_boards():
    """Board slugs the standing sweep already covers."""
    try:
        src = open(os.path.join(HERE, "sweep-boards.py"), encoding="utf-8").read()
    except OSError:
        return set()
    slugs = set()
    for name in ("GREENHOUSE", "ASHBY", "LEVER"):
        m = re.search(name + r'\s*=\s*"""(.*?)"""', src, re.S)
        if m:
            slugs |= set(m.group(1).split())
    return slugs


def read_companies(path):
    rows = list(csv.reader(open(path, encoding="utf-8-sig")))
    start = next((i for i, r in enumerate(rows) if r and r[0] == "First Name"), None)
    if start is None:
        sys.exit("No header row starting with 'First Name'. Is this LinkedIn's Connections.csv?")
    col = rows[start].index("Company")
    counts = Counter(r[col].strip() for r in rows[start + 1:] if len(r) > col and r[col].strip())
    return counts.most_common()


def slugs(name):
    n = re.sub(r"\(.*?\)", "", name).replace("&", "and")
    words = re.sub(r"[^a-z0-9 ]", "", n.lower()).split()
    core = [w for w in words if not SUFFIX.fullmatch(w)]
    out = []
    for ws in (words, core):
        if ws:
            out += ["".join(ws), "-".join(ws)]
    if core:
        out.append(core[0])
    return [s for s in dict.fromkeys(out) if len(s) > 2]


def get(url):
    try:
        with urllib.request.urlopen(urllib.request.Request(url, headers=HDRS), timeout=20) as r:
            return json.loads(r.read())
    except Exception:
        return None


def boards_for(slug):
    d = get(f"https://boards-api.greenhouse.io/v1/boards/{slug}/jobs")
    if d and d.get("jobs") is not None:
        return "greenhouse", [{"title": j["title"], "location": j["location"]["name"], "url": j["absolute_url"],
                               "updated": j.get("updated_at", "")[:10]} for j in d["jobs"]]
    d = get(f"https://api.ashbyhq.com/posting-api/job-board/{slug}")
    if d and d.get("jobs") is not None:
        return "ashby", [{"title": j["title"], "location": (j.get("location") or "") + (" (remote)" if j.get("isRemote") else ""),
                          "url": j.get("jobUrl", ""), "updated": (j.get("publishedAt") or "")[:10]} for j in d["jobs"]]
    d = get(f"https://api.lever.co/v0/postings/{slug}?mode=json")
    if isinstance(d, list) and d:
        return "lever", [{"title": j["text"], "location": (j.get("categories") or {}).get("location", "") + (" (" + j["workplaceType"] + ")" if j.get("workplaceType") else ""),
                          "url": j.get("hostedUrl", ""), "updated": ""} for j in d]
    return None, []


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("connections")
    ap.add_argument("out")
    ap.add_argument("--titles", default=DEFAULT_TITLES)
    ap.add_argument("--locations", default=DEFAULT_LOCATIONS)
    a = ap.parse_args()
    titles, locs = re.compile(a.titles, re.I), re.compile(a.locations, re.I)
    known = known_boards()
    companies = read_companies(a.connections)

    def probe(item):
        company, n = item
        entry = {"company": company, "connections": n, "board": None, "slug": None, "open_jobs": 0, "matches": []}
        for s in slugs(company):
            if s in known:
                entry.update(board="already swept", slug=s)
                return entry
            system, jobs = boards_for(s)
            if system:
                entry.update(board=system, slug=s, open_jobs=len(jobs))
                entry["matches"] = [j for j in jobs if titles.search(j["title"]) and not EXCLUDE.search(j["title"])
                                    and locs.search(j["location"] or "") and "hybrid" not in (j["location"] or "").lower()]
                return entry
        return entry

    with cf.ThreadPoolExecutor(16) as ex:
        results = list(ex.map(probe, companies))
    json.dump(results, open(a.out, "w", encoding="utf-8"), indent=1)

    swept = [r for r in results if r["board"] == "already swept"]
    found = [r for r in results if r["board"] not in (None, "already swept")]
    total = sum(n for _, n in companies)
    print(f"{total} connections at {len(companies)} companies: {len(swept)} boards already in the sweep, "
          f"{len(found)} new boards found, {len(results) - len(swept) - len(found)} with no public board.")
    for r in sorted(found, key=lambda r: -r["connections"]):
        if r["matches"]:
            print(f"\n{r['company']} ({r['connections']} connections) [{r['board']}: {r['slug']}]")
            for j in r["matches"]:
                print(f"  {j['title']} | {j['location']} | {j['updated']} | {j['url']}")
    print(f"\nFull results: {a.out}. Add useful new boards to scripts/sweep-boards.py so the standing sweep covers them.")


if __name__ == "__main__":
    main()

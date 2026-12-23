#!/usr/bin/env python3
"""Civilian occupations related to a military occupational code, from the O*NET military crosswalk.

  python3 -I scripts/military-crosswalk.py 92Y --branch army
  python3 -I scripts/military-crosswalk.py LS --branch navy --file ~/Downloads/military_crosswalk.csv
  python3 -I scripts/military-crosswalk.py 92Y --branch army --pick 1,4 --targets jobs/target-roles-draft.json

For a veteran who does not know which civilian titles to look for. It answers "which occupations share
duties with this code," which is where to look. It is never evidence of what the candidate did: only
Profile.md is, and every title is the candidate's to keep or drop.

Two sources:

  O*NET Web Services (default)  Set ONET_API_KEY to your own key (free; register at
                                https://services.onetcenter.org/). The key is sent only to
                                api-v2.onetcenter.org, in a header.
  --file crosswalk.csv          A crosswalk you downloaded yourself, as CSV: the military crosswalk from
                                https://www.onetcenter.org/crosswalks.html, or any CSV with a military
                                code column and an occupation code or title column. Column names are
                                matched loosely; --columns shows what was recognized. In the O*NET
                                file a rescinded code is shown only when it has no current row.

  --branch   air_force, army, coast_guard, marine_corps, navy, space_force, or all (default)
  --pick     numbers from the printed list, comma-separated: the occupations the candidate chose
  --targets  write a draft target-roles file from the picked occupations (with the web service, the
             job titles employers use for each one). Never overwrites a file.
  --json     print the result as JSON
  --limit N  occupations to show (default 40)
  --all      with the web service: also show the occupations listed without shared duties

O*NET occupation titles ("First-Line Supervisors of ...") are not the titles employers post. With the
web service, --pick fetches each occupation's "also called" titles, which are. With --file there are
none, so the draft holds the occupation titles and says so.

This script includes information from O*NET Web Services and the O*NET Resource Center by the U.S.
Department of Labor, Employment and Training Administration (USDOL/ETA), used under the CC BY 4.0
license. O*NET(R) is a trademark of USDOL/ETA. Standard library only.
"""
import argparse
import csv
import json
import os
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

API = "https://api-v2.onetcenter.org"
BRANCHES = ("all", "air_force", "army", "coast_guard", "marine_corps", "navy", "space_force")
# How each match is described to the candidate. Keys are the web service's match_type values.
MATCH = {
    "most_duties": "shares most duties",
    "some_duties": "shares some duties",
    "crosswalk": "listed in the crosswalk",
    "keyword": "matched on the words only",
    "file": "listed in the crosswalk file",
}
ORDER = {k: i for i, k in enumerate(("most_duties", "some_duties", "crosswalk", "file", "keyword"))}
ATTRIBUTION = ("Includes information from O*NET Web Services and the O*NET Resource Center by the U.S. "
               "Department of Labor, Employment and Training Administration (USDOL/ETA). Used under the "
               "CC BY 4.0 license. O*NET(R) is a trademark of USDOL/ETA. This repository has modified all "
               "or some of this information. USDOL/ETA has not approved, endorsed, or tested these "
               "modifications.")


# The credit O*NET Web Services asks for wherever its results are shown.
API_CREDIT = ("This site incorporates information from O*NET Web Services (https://services.onetcenter.org/) "
              "by the U.S. Department of Labor, Employment and Training Administration (USDOL/ETA).")


class CrosswalkError(Exception):
    """Something the user can act on; the message says what."""


# --- O*NET Web Services ---------------------------------------------------------------------------

def _get(path, params, key, opener=urllib.request.urlopen):
    url = API + path + ("?" + urllib.parse.urlencode(params) if params else "")
    req = urllib.request.Request(url, headers={"X-API-Key": key, "Accept": "application/json"})
    for attempt in range(3):
        try:
            with opener(req, timeout=25) as r:
                return json.load(r)
        except urllib.error.HTTPError as e:
            if e.code == 429 and attempt < 2:
                time.sleep(0.5 * (attempt + 1))
                continue
            if e.code in (401, 403):
                raise CrosswalkError(f"O*NET Web Services refused the key in ONET_API_KEY ({e.code}). Keys for "
                                     "version 2.0 are issued at https://services.onetcenter.org/.")
            if e.code == 422:
                try:
                    why = json.load(e).get("error", "")
                except ValueError:
                    why = ""
                raise CrosswalkError(f"O*NET Web Services did not accept the request (422). {why}".strip())
            raise CrosswalkError(f"O*NET Web Services answered {e.code} for {path}.")
        except (urllib.error.URLError, TimeoutError, ValueError) as e:
            raise CrosswalkError(f"Could not read O*NET Web Services ({e}). Try again, or use --file.")
    raise CrosswalkError("O*NET Web Services is busy (429). Try again in a minute.")


def from_api(code, branch, key, limit=40, opener=urllib.request.urlopen, meta=None):
    """(military matches, occupations) for one code from the web service. meta, if given, receives
    the service's total count of occupations."""
    data = _get("/veterans/military", {"keyword": code, "branch": branch, "start": 1, "end": max(limit, 20)},
                key, opener)
    military = [{"branch": m.get("branch", ""), "code": m.get("code", ""), "title": m.get("title", ""),
                 "active": m.get("active", True)} for m in data.get("military_match") or []]
    if meta is not None:
        meta["total"] = data.get("total") or 0
    careers = []
    for c in data.get("career") or []:
        if not c.get("code") or not c.get("title"):
            continue
        careers.append({
            "code": c["code"], "title": c["title"], "match": c.get("match_type") or "crosswalk",
            "preparation": c.get("preparation_needed") or "", "pay_grade": c.get("pay_grade") or "",
            "bright_outlook": bool((c.get("tags") or {}).get("bright_outlook")),
        })
    return military, careers


def also_called(soc, key, opener=urllib.request.urlopen):
    """The job titles employers use for one occupation, and what the occupation does."""
    data = _get(f"/veterans/careers/{urllib.parse.quote(soc)}/", None, key, opener)
    titles = []
    for t in data.get("also_called") or []:
        name = t.get("title") if isinstance(t, dict) else t
        if isinstance(name, str) and name.strip():
            titles.append(name.strip())
    return titles, (data.get("what_they_do") or "").strip()


# --- A downloaded crosswalk file ------------------------------------------------------------------

# Header words that identify each column, most specific first. Punctuation and case are ignored.
COLUMNS = {
    "mil_code": ("moc", "militarycode", "milcode", "mos", "afsc", "rating", "occupationcode", "code"),
    "branch": ("svc", "service", "branch"),
    "mil_title": ("moctitle", "militarytitle", "miltitle", "militaryoccupationtitle"),
    "soc_code": ("onetsoccode", "onetsoc", "onetcode", "soccode", "soc"),
    "soc_title": ("onetsoctitle", "onettitle", "soctitle", "civiliantitle", "occupationtitle", "title"),
}
BRANCH_WORDS = {
    "army": ("army", "a"), "navy": ("navy", "n"), "air_force": ("airforce", "f", "af", "usaf"),
    "marine_corps": ("marinecorps", "marines", "m", "mc", "usmc"), "coast_guard": ("coastguard", "c", "cg", "uscg"),
    "space_force": ("spaceforce", "s", "sf", "ussf"),
}


# The O*NET download (milx*.csv, from the Defense Manpower Data Center) is one row per military code with
# up to four occupations side by side (ONET1..4, ONET1_TITLE..4), a one-letter service code that also says
# what kind of code the row is, and a status. Letters are from the download's Read Me.
SVC_LETTERS = {
    "army": "AJQ", "navy": "NPSV", "air_force": "FXYZ", "marine_corps": "M", "coast_guard": "C",
    "space_force": "HLOU",
}
SVC_NAMES = {letter: name for name, letters in SVC_LETTERS.items() for letter in letters}
SVC_NAMES.update({"D": "dod", "G": "federal civilian", "K": "federal civilian"})


def wide_pairs(headers):
    """[(code header, title header)] for ONET1..n, or SOC1..n if there are no O*NET columns."""
    for stem in ("ONET", "SOC"):
        pairs = [(h, f"{h}_TITLE") for h in headers if re.fullmatch(rf"{stem}\d", h) and f"{h}_TITLE" in headers]
        if pairs:
            return sorted(pairs)
    return []


def _key(s):
    return re.sub(r"[^a-z0-9]", "", (s or "").lower())


def recognize(headers):
    """Which header is which column: {role: header}. A header is used for one role only."""
    keys = {h: _key(h) for h in headers}
    found, used = {}, set()
    for role in ("mil_title", "soc_code", "soc_title", "branch", "mil_code"):
        for word in COLUMNS[role]:
            exact = [h for h in headers if h not in used and keys[h] == word]
            part = [h for h in headers if h not in used and word in keys[h]]
            hit = (exact or part)[:1]
            if hit:
                found[role] = hit[0]
                used.add(hit[0])
                break
    return found


def _branch_matches(value, branch):
    if branch == "all" or not value:
        return True
    return _key(value) in BRANCH_WORDS.get(branch, ()) or _key(value) == _key(branch)


def from_file(path, code, branch):
    """(military matches, occupations, recognized columns) for one code from a CSV crosswalk."""
    path = os.path.expanduser(path)
    if not os.path.exists(path):
        raise CrosswalkError(f"No file at {path}.")
    if path.lower().endswith((".xlsx", ".xls", ".zip", ".accdb", ".mdb")):
        raise CrosswalkError("This reads CSV only. Unzip the download and pass the .csv file, or open the "
                             "spreadsheet and save it as CSV.")
    with open(path, newline="", encoding="utf-8-sig", errors="replace") as f:
        rows = list(csv.reader(f))
    # The header is the first row that names both a military code and an occupation.
    cols, body = {}, []
    for i, row in enumerate(rows[:15]):
        got = recognize([c for c in row if c.strip()])
        if "mil_code" in got and ("soc_code" in got or "soc_title" in got):
            header, cols = row, got
            body = [dict(zip(header, r)) for r in rows[i + 1:]]
            break
    if not cols:
        raise CrosswalkError("Could not find a header row with a military code column and an occupation "
                             "column in the first 15 rows. Columns are recognized by name: " +
                             "; ".join(f"{k}: {', '.join(v[:3])}" for k, v in COLUMNS.items()))
    want = _key(code)
    pairs = wide_pairs(header)
    if pairs and "branch" in cols:
        cols = dict(cols, soc_code=pairs[0][0], soc_title=pairs[0][1])
        return (*_from_wide(body, cols, pairs, want, code, branch), cols)
    military, careers, seen = [], [], set()
    for r in body:
        if _key(r.get(cols["mil_code"])) != want:
            continue
        b = r.get(cols.get("branch", ""), "") if "branch" in cols else ""
        if not _branch_matches(b, branch):
            continue
        mt = (r.get(cols.get("mil_title", ""), "") or "").strip()
        m = (b.strip(), mt)
        if m not in [(x["branch"], x["title"]) for x in military]:
            military.append({"branch": b.strip(), "code": code.upper(), "title": mt, "active": True})
        soc = (r.get(cols.get("soc_code", ""), "") or "").strip()
        title = (r.get(cols.get("soc_title", ""), "") or "").strip()
        if not (soc or title) or (soc, title) in seen:
            continue
        seen.add((soc, title))
        careers.append({"code": soc, "title": title or soc, "match": "file", "preparation": "",
                        "pay_grade": "", "bright_outlook": False})
    return military, careers, cols


def _from_wide(body, cols, pairs, want, code, branch):
    """The O*NET download: current rows for the code, or its rescinded rows if it has no current one."""
    letters = SVC_LETTERS.get(branch)
    def matching(is_code):
        found = []
        for r in body:
            if not is_code(_key(r.get(cols["mil_code"]))):
                continue
            svc = (r.get(cols["branch"]) or "").strip().upper()
            if letters is not None and svc not in letters:
                continue
            if letters is None and branch != "all" and _key(svc) != _key(branch):
                continue
            found.append((svc, r))
        return found

    rows = matching(lambda k: k == want)
    if not rows and "x" in want:
        # Air Force codes are often written with X for the skill level: 2A5X1 covers 2A531, 2A551, 2A571.
        family = re.compile(want.replace("x", "[a-z0-9]"))
        rows = matching(lambda k: bool(family.fullmatch(k)))
    current = [p for p in rows if (p[1].get("STATUS") or "A").strip().upper() in ("A", "1")]
    military, careers, seen = [], [], set()
    for svc, r in current or rows:
        name = SVC_NAMES.get(svc, svc).replace("_", " ")
        mt = (r.get(cols.get("mil_title", ""), "") or "").strip()
        if (name, mt) not in [(x["branch"], x["title"]) for x in military]:
            military.append({"branch": name, "code": (r.get(cols["mil_code"]) or code).strip().upper(),
                             "title": mt, "active": bool(current)})
        for ch, th in pairs:
            soc, title = (r.get(ch) or "").strip(), (r.get(th) or "").strip()
            if not (soc or title) or soc in seen:
                continue
            seen.add(soc)
            careers.append({"code": soc, "title": title or soc, "match": "file", "preparation": "",
                            "pay_grade": "", "bright_outlook": False})
    return military, careers


# --- Output ---------------------------------------------------------------------------------------

def ranked(careers, limit):
    """Closest matches first; the web service's own order within each kind of match."""
    indexed = sorted(enumerate(careers), key=lambda p: (ORDER.get(p[1]["match"], 9), p[0]))
    return [c for _, c in indexed][:limit]


def closest(careers, total=0, keep=10):
    """(occupations to show, how many were left out). The web service lists every occupation in the
    code's broad crosswalk group, alphabetically, after the ones that share duties: over 150 for an Army
    supply specialist, animal breeders among them. When some occupations share duties and the rest run
    past `keep`, only the ones that share duties are shown."""
    shared = [c for c in careers if c["match"] in ("most_duties", "some_duties")]
    rest = len(careers) - len(shared)
    if not shared or rest <= keep:
        return careers, max(0, total - len(careers))
    return shared, max(total, len(careers)) - len(shared)


def title_pattern(title):
    """A case-insensitive pattern for one job title that also catches the employer's variants:
    'Warehouse Supervisor' matches 'Warehouse Supervisor II' and 'Supervisor, Warehouse'."""
    words = [re.escape(w) for w in re.findall(r"[A-Za-z0-9&+#']+", title.lower())]
    if not words:
        return ""
    plain = r"[\s/-]+".join(words)
    if len(words) == 2:
        return rf"{plain}|{words[1]},? {words[0]}"
    return plain


def clean_title(title):
    """A posted title fit for a search: the abbreviation in brackets dropped ("Electrical and
    Instrumentation Supervisor (E and I Supervisor)"), and a one-word title ("Inspector", "Carman")
    refused, because as a search it matches every posting that contains the word."""
    t = re.sub(r"\s*\([^)]*\)", "", title or "").strip(" ,;")
    return t if len(t.split()) >= 2 else ""


def draft_targets(code, branch, picked, with_titles):
    """A target-roles draft from the picked occupations. `with_titles` maps an occupation code to the
    job titles employers use for it (empty when the source was a file)."""
    queries, about = [], []
    for c in picked:
        names = [t for t in (clean_title(n) for n in with_titles.get(c["code"]) or []) if t]
        about.append(c["title"])
        for n in (names[:6] if names else [c["title"]]):
            if n.lower() not in [q.lower() for q in queries]:
                queries.append(n)
    note = ("the job titles O*NET lists for each" if any(with_titles.values()) else
            "the occupation titles themselves, which are not what employers post: replace them with posted titles")
    return {
        "_about": (f"DRAFT from the O*NET military crosswalk for {branch} {code.upper()}, for the candidate to edit: "
                   f"occupations picked were {'; '.join(about)}. Titles and queries are {note}. Read "
                   "postings before trusting them, add the titles of the jobs the candidate actually held "
                   "(from the assignments in Profile.md: the crosswalk knows the code, not the person), add "
                   "exclusions, then save as jobs/target-roles.json. "
                   "The crosswalk says where to look, not what the candidate did. " + ATTRIBUTION),
        "preset": None,
        "titles": [p for p in (title_pattern(q) for q in queries) if p],
        "exclude": [],
        "seniority": "",
        "queries": [q.lower() for q in queries],
    }


def report(code, branch, military, careers, picked_titles=None, hidden=0):
    out = []
    if military:
        out.append("Military occupations matched:")
        for m in military:
            name = m["branch"].replace("_", " ")
            b = f" ({name})" if name and name not in m["title"].lower() else ""
            out.append(f"  {m['code']}  {m['title']}{b}" + ("" if m["active"] else "  [no longer an active code]"))
        if len({(m["branch"], m["title"]) for m in military}) > 1 and branch == "all":
            out.append("  More than one occupation uses this code. Pass --branch to keep one service's.")
    else:
        out.append(f"No military occupation matched {code.upper()}" + ("" if branch == "all" else f" in {branch}") + ".")
    if not careers:
        out.append("No related civilian occupations were listed.")
        return "\n".join(out)
    out.append("")
    out.append("Related civilian occupations (closest first). Each is a place to look, for the candidate to keep or drop:")
    for i, c in enumerate(careers, 1):
        notes = [MATCH.get(c["match"], c["match"])]
        if c["preparation"]:
            notes.append(f"preparation: {c['preparation']}")
        if c["pay_grade"]:
            notes.append(f"typical from pay grade {c['pay_grade']}")
        if c["bright_outlook"]:
            notes.append("O*NET bright outlook")
        out.append(f"  {i:>2}. {c['title']}  [{c['code']}]  ({'; '.join(notes)})")
        for t in (picked_titles or {}).get(c["code"], [])[:8]:
            out.append(f"        posted as: {t}")
    if hidden:
        out.append(f"  {hidden} more are listed in the crosswalk without shared duties; --all shows them.")
    out.append("")
    if any(c["preparation"] or c["pay_grade"] for c in careers):
        out.append("\"Preparation\" is O*NET's estimate of how much service the occupation draws on (a first term, a "
                   "first term plus further training, or a long career); the pay grade is where people in this code "
                   "typically start doing that work. Both describe the code in general, not this candidate.")
    out.append("Next: go through the list with the candidate, then --pick the numbers they choose "
               "(add --targets FILE for a draft target-roles file).")
    if any(c["match"] != "file" for c in careers):
        out.append(API_CREDIT)
    out.append(ATTRIBUTION)
    return "\n".join(out)


def parse_picks(text, n, codes=None):
    """Picks as numbers from the printed list. An occupation code (49-1011.00) works too, and does not
    change when the list is shown to the candidate in another order."""
    picks = []
    for part in (text or "").split(","):
        part = part.strip()
        if not part:
            continue
        if codes and part in codes:
            part = str(codes.index(part) + 1)
        if not part.isdigit() or not 1 <= int(part) <= n:
            raise CrosswalkError(f"--pick takes numbers from 1 to {n} from the printed list, or the occupation "
                                 f"codes in square brackets beside them; got \"{part}\".")
        if int(part) not in picks:
            picks.append(int(part))
    return picks


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("code", help="military occupational code or title, e.g. 92Y, LS, 2T2X1, 0411")
    ap.add_argument("--branch", choices=BRANCHES, default="all")
    ap.add_argument("--file", help="a crosswalk CSV you downloaded, instead of the web service")
    ap.add_argument("--columns", action="store_true", help="with --file: show which columns were recognized")
    ap.add_argument("--pick", help="numbers from the list, or occupation codes such as 49-1011.00, comma-separated")
    ap.add_argument("--targets", help="write a draft target-roles file from the picked occupations")
    ap.add_argument("--limit", type=int, default=40)
    ap.add_argument("--all", action="store_true",
                    help="with the web service: also show occupations listed without shared duties")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args(argv)

    try:
        if args.targets and not args.pick:
            raise CrosswalkError("--targets needs --pick: the candidate chooses the occupations first.")
        if args.targets and os.path.exists(args.targets):
            raise CrosswalkError(f"{args.targets} exists and is not overwritten. Choose another name.")
        key = os.environ.get("ONET_API_KEY", "").strip()
        meta, hidden = {}, 0
        if args.file:
            military, careers, cols = from_file(args.file, args.code, args.branch)
            if args.columns:
                print("Columns recognized: " + ", ".join(f"{k} = \"{v}\"" for k, v in cols.items()), file=sys.stderr)
        elif key:
            military, careers = from_api(args.code, args.branch, key, args.limit, meta=meta)
        else:
            raise CrosswalkError(
                "No source. Either set ONET_API_KEY to your own O*NET Web Services key (free; register at "
                "https://services.onetcenter.org/ and wait for the key by email), or pass --file with the "
                "military crosswalk CSV from https://www.onetcenter.org/crosswalks.html. Without either, "
                "the same search is at https://www.mynextmove.org/vets/ in a browser.")
        careers = ranked(careers, args.limit)
        if not args.file and not args.all:
            careers, hidden = closest(careers, meta.get("total", 0))
        picks = parse_picks(args.pick, len(careers), [c["code"] for c in careers]) if args.pick else []
        picked = [careers[i - 1] for i in picks]
        titles = {}
        if picked and key and not args.file:
            for c in picked:
                titles[c["code"]], c["what_they_do"] = also_called(c["code"], key)
        draft = draft_targets(args.code, args.branch, picked, titles) if picked else None
        if args.targets:
            with open(args.targets, "w", encoding="utf-8") as f:
                json.dump(draft, f, indent=2)
                f.write("\n")
        if args.json:
            print(json.dumps({"code": args.code.upper(), "branch": args.branch, "military": military,
                              "occupations": careers, "not_shown": hidden, "picked": picked, "posted_titles": titles,
                              "draft_targets": draft, "attribution": ATTRIBUTION}, indent=2))
        else:
            print(report(args.code, args.branch, military, careers, titles, hidden))
            if args.targets:
                print(f"\nDraft written to {args.targets}. It is a draft: read it with the candidate before it "
                      "becomes jobs/target-roles.json.")
    except CrosswalkError as e:
        sys.exit(str(e))


if __name__ == "__main__":
    main()

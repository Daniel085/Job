"""Shared parsing for the insight scripts (hiring-signals, pay-bands, funnel, gap-study).

Standard library only. The scripts run with `python3 -I`, which leaves the script's own folder off
sys.path, so each one adds this folder explicitly before importing this module.

Nothing here touches the network. Inputs are the files the repository already keeps:
  jobs/snapshots/YYYY-MM-DD.json   written by sweep-boards.py on every run
  jobs/Similar-Job-Postings.md     the tracker (full entries and below-threshold tables)
  jobs/pipeline.csv                optional; one row per role seen (templates/pipeline-template.csv)
  jobs/outreach.csv                optional; one row per message sent (templates/outreach-template.csv)
"""
import csv
import datetime as dt
import glob
import json
import os
import re
import statistics

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))


def path(*parts):
    return os.path.join(ROOT, *parts)


# ---------- dates ----------

MONTHS = {m: i for i, m in enumerate(
    "january february march april may june july august september october november december".split(), 1)}
MONTHS.update({m[:3]: i for m, i in list(MONTHS.items())})


def parse_date(s, default_year=None):
    """ISO dates, "January 6, 2026", "Jan 6, 2026", or "Jan 6" (needs default_year). None if unreadable."""
    s = (s or "").strip()
    if not s:
        return None
    m = re.match(r"(\d{4})-(\d{2})-(\d{2})", s)
    if m:
        return dt.date(*map(int, m.groups()))
    m = re.match(r"([A-Za-z]+)\.?\s+(\d{1,2})(?:,\s*(\d{4}))?", s)
    if m and m.group(1).lower() in MONTHS:
        year = int(m.group(3)) if m.group(3) else default_year
        if year:
            return dt.date(year, MONTHS[m.group(1).lower()], int(m.group(2)))
    return None


# ---------- pay ----------

_NUM = r"(\d{1,3}(?:,\d{3})+|\d+(?:\.\d+)?)\s?([kK]\b)?"
# A dollar sign not preceded by a letter (so CA$, A$, NZ$ are skipped), or USD / US$.
_CUR = r"(?:(?<![A-Za-z])\$|\bUSD\s?|\bUS\$)"
_RANGE = re.compile(_CUR + r"\s?" + _NUM + r"\s?(?:-|–|—|to)\s?(?:" + _CUR + r")?\s?" + _NUM)
_SINGLE = re.compile(_CUR + r"\s?" + _NUM)
# Words right after an amount that mean it is not annual base pay.
_NOT_BASE = re.compile(r"^\W{0,3}(?:/\s?(?:hr|hour)|per hour|hourly|an hour|(?:in\s)?(?:sign|signing|sign-on|bonus|ote|on-target|"
                       r"commission|variable|funding|raised|equity|stock|rsus?|relocation|stipend|total comp))", re.I)


def _amount(num, kk):
    v = float(num.replace(",", ""))
    return v * 1000 if kk else v


def parse_band(text):
    """Return (low, high) annual base pay in dollars from posting text, or None.

    Reads "$195,000 - $245,000", "$160K-$200K", "$160,000-200,000", "$160k-200k", "$180-220K", and
    "USD 180,000 - 220,000". A range is preferred to single amounts; a single amount returns (x, x).
    Skipped: amounts followed by hourly, bonus, OTE, commission, equity, or funding words; other
    currencies written with a dollar sign (CA$, A$); amounts under $40,000 or over $1,500,000.
    """
    if not text:
        return None

    def ok(v, end):
        return 40000 <= v <= 1500000 and not _NOT_BASE.match(text[end:end + 30])

    for m in _RANGE.finditer(text):
        n1, k1, n2, k2 = m.groups()
        if k2 and not k1 and float(n1.replace(",", "")) < 1000:
            k1 = k2  # "$180-220K"
        lo, hi = _amount(n1, k1), _amount(n2, k2)
        if ok(lo, m.end()) and ok(hi, m.end()) and lo <= hi <= lo * 3:
            return (int(round(lo)), int(round(hi)))
    vals = []
    for m in _SINGLE.finditer(text):
        v = _amount(*m.groups())
        if ok(v, m.end()):
            vals.append(int(round(v)))
        if len(vals) == 2:
            break
    if not vals:
        return None
    return (min(vals), max(vals))


def quartiles(values):
    """(p25, median, p75) of a list; p25 and p75 are None when there are fewer than four values."""
    v = sorted(values)
    if not v:
        return (None, None, None)
    if len(v) < 4:
        return (None, statistics.median(v), None)
    q = statistics.quantiles(v, n=4, method="inclusive")
    return (q[0], q[1], q[2])


def k(v):
    return "" if v is None else f"${round(v / 1000):,}K"


# ---------- titles and locations ----------

LEVELS = ["Director and above", "Principal", "Staff or Group", "Senior", "No level in title"]

_LEVEL_RULES = [
    ("Director and above", r"\b(director|head of|vp|svp|evp|vice president|chief|"
                           r"ceo|cfo|coo|cto|cio|cro|cmo|cpo|cco|cgo|chro|ciso)\b"),
    ("Principal", r"\bprincipal\b"),
    ("Staff or Group", r"\b(staff|group|lead)\b"),
    ("Senior", r"\b(senior|sr)\b"),
]


def level(title):
    """Seniority from the title's leading part; the team or area after a comma or dash is read only when
    the leading part names no level ("Senior Product Manager, Group Payments" is Senior, not Group)."""
    t = (title or "").lower()
    parts = [p.strip() for p in re.split(r",|\s[-–—|]\s|\(|\)|:", t) if p.strip()]
    head, rest = (parts[0] if parts else ""), parts[1:]
    for name, rx in _LEVEL_RULES:
        if re.search(rx, head):
            return name
    for part in rest:  # "Product Management, Director" or "Product Manager - Senior"
        if len(part.split()) <= 2:
            for name, rx in _LEVEL_RULES:
                if re.fullmatch(r"(?:" + rx + r")(?:\s\w+)?", part):
                    return name
    return LEVELS[-1]


def remote_rule(location="", remote=None, text=""):
    """remote, hybrid, on-site, or unknown. An explicit remote flag wins; "not remote" reads as on-site."""
    s = f"{location} {text}".lower()
    negated = re.search(r"\b(not|non|no)[- ]remote\b|\bremote (?:is )?not\b", s)
    if "hybrid" in s:
        return "hybrid"
    if remote is True:
        return "remote"
    if remote is False:
        return "on-site"
    if "remote" in s and not negated:
        return "remote"
    if negated or location:
        return "on-site"
    return "unknown"


def ashby_remote(j):
    """True when an Ashby posting can be done remotely. isRemote alone is wrong both ways: it is true for
    hybrid roles, and empty on some postings whose location is "Remote (US)"."""
    places = [j.get("location")] + [s.get("location") for s in j.get("secondaryLocations") or []]
    if any("remote" in (p or "").lower() for p in places):
        return True
    kind = (j.get("workplaceType") or "").lower()
    return kind == "remote" if kind else bool(j.get("isRemote"))


def norm_title(t):
    t = (t or "").lower()
    t = re.sub(r"\(.*?\)|\[.*?\]", " ", t)
    t = re.sub(r"[^a-z0-9 ]+", " ", t)
    t = re.sub(r"\b(sr)\b", "senior", t)
    return re.sub(r"\s+", " ", t).strip()


def norm_company(c):
    return re.sub(r"[^a-z0-9]+", "", (c or "").lower())


def same_company(a, b):
    """A board slug and a company name refer to the same company ("northwind", "Northwind Payments")."""
    a, b = norm_company(a), norm_company(b)
    return bool(a and b) and (a.startswith(b) or b.startswith(a))


# ---------- snapshots ----------

def snapshot_paths(directory=None):
    directory = directory or path("jobs", "snapshots")
    return sorted(glob.glob(os.path.join(directory, "*.json")))


def load_snapshot(p):
    """A snapshot is {"date", "boards": {"ats:slug": status}, "jobs": [...]}.

    A plain sweep output (a list of jobs, no board statuses) is accepted too; its date comes from the
    file name, and every board is treated as having answered.
    """
    with open(p, encoding="utf-8") as f:
        data = json.load(f)
    if isinstance(data, list):
        m = re.search(r"(\d{4}-\d{2}-\d{2})", os.path.basename(p))
        data = {"date": m.group(1) if m else "", "boards": None, "jobs": data}
    data["path"] = p
    return data


def board_answered(snapshot, job):
    boards = snapshot.get("boards")
    if boards is None:
        return True
    status = boards.get(f"{job.get('ats')}:{job.get('company')}")
    return status is not None and not status.startswith(("ERR", "no board"))


# ---------- the tracker ----------

_HEAD = re.compile(r"^#{3,4}\s+(?:[A-Z]{0,3}\d+[a-z]?\.\s+)?(.+?)[\s.,;:(\u2013\u2014-]*\**Fit score\**:?\s*\**(\d+)\s*/\s*100", re.I)
_FIELD = re.compile(r"^(?:[-*]\s+)?\*\*(Company|Location|Compensation|Posted|Link|Status|Source|Referral)(?::\*\*|\*\*:)\s*(.*)$", re.I)
_BULLET = re.compile(r"^\s*[-*]\s+\*\*(Strength|Gap),\s*([^:*]+)(?::\*\*|\*\*:)\s*(.*)$", re.I)


def parse_tracker(p):
    """Read a tracker in the format of examples/jobs/Similar-Job-Postings.md.

    Returns a list of dicts. Full entries: title, score, company, location,
    compensation, posted, link, status, strengths [(category, text)], gaps [(category, text)], below=False. Below-threshold table rows:
    title (the "Role" cell), score, detail (the comp/location/posted cell), reason, below=True.
    """
    entries, cur, header = [], None, None
    year = None
    with open(p, encoding="utf-8") as f:
        lines = f.read().splitlines()
    for line in lines:
        ym = re.search(r"\b(20\d\d)\b", line) if line.startswith("#") else None
        if ym:
            year = int(ym.group(1))
        m = _HEAD.match(line)
        if m:
            cur = {"title": m.group(1).strip(), "score": int(m.group(2)), "strengths": [], "gaps": [],
                   "below": False, "section_year": year}
            entries.append(cur)
            header = None
            continue
        if line.startswith("## ") or line.startswith("### "):
            cur = None
            header = None
        if cur is not None:
            f = _FIELD.match(line)
            if f:
                key = f.group(1).lower()
                val = f.group(2).strip()
                if key == "link":
                    lm = re.search(r"\((https?://[^)]+)\)", val)
                    val = lm.group(1) if lm else val
                cur[key] = val
                continue
            b = _BULLET.match(line)
            if b:
                kind = "strengths" if b.group(1).lower() == "strength" else "gaps"
                cur[kind].append((b.group(2).strip(), b.group(3).strip()))
                continue
        if line.startswith("|"):
            cells = [c.strip() for c in line.strip().strip("|").split("|")]
            if header is None:
                low = [c.lower() for c in cells]
                # only a below-threshold table: it has a score column and a reason column
                if any(c == "score" for c in low) and any("why" in c or "reason" in c for c in low):
                    header = low
                else:
                    header = False
                continue
            if header is False:
                continue
            if set("".join(cells)) <= set("-: "):
                continue
            row = dict(zip(header, cells))
            sc = re.search(r"\d+", row.get("score", ""))
            entries.append({
                "title": row.get("role", cells[0]),
                "company": row.get("company", ""),
                "score": int(sc.group()) if sc else None,
                "detail": next((v for kk, v in row.items() if re.match(r"comp\b|comp |compensation|pay|band|location", kk)), ""),
                "reason": next((v for kk, v in row.items() if "why" in kk or "reason" in kk), cells[-1]),
                "below": True, "strengths": [], "gaps": [], "section_year": year,
            })
        elif header is not None and line.strip():
            header = None  # a table ended
    return entries


# ---------- CSV files ----------

def read_csv(p):
    if not p or not os.path.exists(p):
        return []
    with open(p, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def md_table(headers, rows):
    out = ["| " + " | ".join(headers) + " |", "|" + "|".join("---" for _ in headers) + "|"]
    for r in rows:
        out.append("| " + " | ".join("" if c is None else str(c) for c in r) + " |")
    return "\n".join(out)

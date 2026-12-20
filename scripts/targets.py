"""Which roles you are looking for, read by every script that searches for postings.

Your targets live in jobs/target-roles.json (start from templates/target-roles-template.json; Claude
writes it during setup and whenever you change direction):

  preset     optional: start from a built-in set below ("pm" or "gtm"); the other fields override it
  titles     titles to keep: a regular expression, or a list of them (any one may match)
  exclude    titles to drop, same form; optional
  seniority  same form; optional. contact-companies.py and workday-search.py, which read whole career
             sites, also require a match here; the board sweep does not
  queries    plain titles to type into a search box, for mobius-search.py and workday-search.py

Matching ignores case. There is no default role: with no targets file and no flags a search stops and
says so, rather than quietly looking for somebody else's job. Standard library only.
"""
import json
import os
import re
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
FILE = os.path.join("jobs", "target-roles.json")
FIELDS = ("titles", "exclude", "seniority", "queries")

PRESETS = {
    # Product management: individual contributors through heads of product.
    "pm": {
        "titles": (
            r"product (manager|management|lead|leader|owner)|head of product|"
            r"(director|vp|vice president|chief).*product(?!ion)|product(?!ion).*(director|vp)|"
            r"platform pm\b|\bpm\b"),
        "exclude": (
            r"product marketing|product design|product analyst|product operations|"
            r"product counsel|product security|product support|product specialist|"
            r"product engineer|sales|account|solutions"),
        "seniority": r"\b(principal|staff|lead|leader|head|director|group|senior|sr|vp|vice president|chief)\b",
        "queries": [
            "principal product manager", "staff product manager", "senior staff product manager",
            "group product manager", "director of product", "director, product management",
            "head of product", "lead product manager", "product lead"],
    },
    # Go-to-market leadership: sales, revenue, growth, commercial, customer success, partnerships.
    "gtm": {
        "titles": (
            r"chief (growth|revenue|commercial|sales|customer|business) officer|\b(cro|cco|cgo)\b|"
            r"(vp|vice president|svp|evp|head|director|general manager|\bgm\b).*(sales|revenue|growth|commercial|"
            r"go[- ]to[- ]market|gtm|customer success|partnerships?|alliances|business development|channel)|"
            r"(sales|revenue|growth|commercial|partnerships?|alliances|channel).*(vp|vice president|head|director|leader)"),
        "exclude": (
            r"sales engineer|solutions engineer|engineering|software|intern|coordinator|associate|"
            r"representative|\bsdr\b|\bbdr\b|recruit"),
        "seniority": "",  # the title pattern already asks for leadership
        "queries": [
            "vp of sales", "vice president of sales", "head of sales", "chief revenue officer",
            "vp of growth", "head of growth", "vp of customer success", "director of sales",
            "director of partnerships"],
    },
}


class TargetError(Exception):
    """No usable target roles; the message says what to do."""


def _pattern(value, field):
    """A regular expression from a string or a list of them."""
    if value is None:
        return ""
    if isinstance(value, list) and all(isinstance(v, str) for v in value):
        value = "|".join(v for v in value if v.strip())
    if not isinstance(value, str):
        raise TargetError(f'"{field}" must be a string or a list of strings.')
    try:
        re.compile(value, re.I)
    except re.error as e:
        raise TargetError(f'"{field}" is not a valid regular expression ({e}): {value}')
    return value.strip()


class Target:
    def __init__(self, titles, exclude="", seniority="", queries=(), preset=None):
        self.titles, self.exclude = _pattern(titles, "titles"), _pattern(exclude, "exclude")
        self.seniority = _pattern(seniority, "seniority")
        if not self.titles:
            raise TargetError('"titles" is empty: name at least one title to look for.')
        if isinstance(queries, str) or not all(isinstance(q, str) for q in queries or ()):
            raise TargetError('"queries" must be a list of plain titles.')
        self.queries = [q.strip() for q in queries or () if q.strip()]
        self.preset = preset
        self.title_re = re.compile(self.titles, re.I)
        # An empty pattern would match, and so drop, every title; (?!) never matches.
        self.exclude_re = re.compile(self.exclude or r"(?!)", re.I)
        self.seniority_re = re.compile(self.seniority, re.I)  # empty matches everything: no limit

    def matches(self, title):
        return bool(self.title_re.search(title)) and not self.exclude_re.search(title)

    def matches_senior(self, title):
        return self.matches(title) and bool(self.seniority_re.search(title))

    def same_filter(self, other):
        return other is not None and (self.titles, self.exclude) == (other.titles, other.exclude)


def build(spec):
    """A Target from the targets file's fields."""
    name = spec.get("preset") or None
    if name and name not in PRESETS:
        raise TargetError(f'unknown preset "{name}"; the built-in ones are {", ".join(sorted(PRESETS))}.')
    merged = dict(PRESETS[name]) if name else {}
    merged.update({k: spec[k] for k in FIELDS if spec.get(k) is not None})
    return Target(merged.get("titles"), merged.get("exclude"), merged.get("seniority"), merged.get("queries"), name)


def from_file(root=ROOT):
    """The saved targets, or None when there is no file."""
    p = os.path.join(root, FILE)
    if not os.path.exists(p):
        return None
    try:
        with open(p, encoding="utf-8") as f:
            spec = json.load(f)
    except ValueError as e:
        raise TargetError(f"{FILE} is not valid JSON: {e}")
    if not isinstance(spec, dict):
        raise TargetError(f"{FILE} must hold one JSON object.")
    try:
        return build(spec)
    except TargetError as e:
        raise TargetError(f"{FILE}: {e}")


def add_args(ap):
    ap.add_argument("--preset", choices=sorted(PRESETS), help=f"use a built-in title filter instead of {FILE}")
    ap.add_argument("--titles", help=f"regex of titles to keep, instead of {FILE}")
    ap.add_argument("--exclude", help="regex of titles to drop")


def choose(preset=None, titles=None, exclude=None, root=ROOT):
    """The targets for one run: flags if given, otherwise the file. --titles alone starts clean, so the
    saved exclusions (written for other titles) do not silently drop what was asked for."""
    if preset:
        spec = {"preset": preset}
    elif titles:
        spec = {}
    else:
        saved = from_file(root)
        if saved is None:
            raise TargetError(
                f"No target roles set: {FILE} does not exist. Ask Claude to \"set my target roles\", or copy "
                "templates/target-roles-template.json there and edit it. For a one-off search, pass --titles "
                f"REGEX or --preset {'|'.join(sorted(PRESETS))}.")
        if exclude is None:
            return saved
        return Target(saved.titles, exclude, saved.seniority, saved.queries, saved.preset)
    if titles:
        spec.update(titles=titles, seniority="", queries=[])
    if exclude is not None:
        spec["exclude"] = exclude
    return build(spec)


def from_args(args):
    """choose() for a command line: prints the problem and exits instead of raising."""
    try:
        return choose(args.preset, args.titles, args.exclude)
    except TargetError as e:
        sys.exit(str(e))

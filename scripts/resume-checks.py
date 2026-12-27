#!/usr/bin/env python3
"""Resume checks: things resume scanners flag that the claim and style linters do not look at.

Usage: python3 -I scripts/resume-checks.py <resume.html> [--posting posting.md] [--skip WORDS] [--json] [--strict]

  --posting  a saved job description; adds a count of the posting's repeated terms the resume never uses
  --skip     words to leave out of the term count, such as the company's name (comma or space separated)
  --json     print the findings as JSON
  --strict   exit 1 when there is any finding (the default is to exit 0: every finding is for the user to weigh)

The checks:
  location       no city or "Remote" in the header
  first-person   I, my, we, our in the resume text
  paragraphs     summary or role paragraphs over 40 words
  verbs          an opening verb used on three or more bullets
  numbers        how many bullets carry no number (candidates for the resume interview, never for invented figures)
  structure      headings and lines that resume parsers split, rename, or drop
  military-terms acronyms, rank abbreviations, pay grades, and unit words a civilian reader may not parse
  posting-terms  with --posting: repeated posting terms that are absent from the resume

Nothing here rewrites the resume, and no finding is a reason to claim something the record does not support.
A term from the posting is mirrored only where Profile.md backs it; the rest are interview questions.
Standard library only. The claims review tool shows the same findings beside the preview.
"""
import html.parser
import json
import re
import sys
from collections import Counter

PARAGRAPH_WORDS = 40
VERB_REPEATS = 3
MAX_TERMS = 12
VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "source", "track", "wbr"}
SKIP_TEXT = {"style", "script", "title", "head"}

STANDARD_HEADINGS = {
    "summary", "professional summary", "profile", "experience", "professional experience", "work experience",
    "employment", "education", "certifications", "skills", "technical skills", "projects", "selected projects",
    "publications", "patents", "awards", "recognition", "writing", "volunteering", "languages", "areas of expertise",
}

STOPWORDS = set("""
a about above across after again against all also am an and any are as at be because been before being below
between both but by can could did do does doing down during each either else every few for from further had has
have having he her here hers him his how i if in into is it its itself just let like may me might more most must
my no nor not of off on once only or other our ours out over own per same she should so some such than that the
their theirs them then there these they this those through to too under until up upon us very was we were what
when where which while who whom why will with within without would you your yours yourself
able ability across around based best bring build builds building built care clear day daily deep done ensure
etc every everything experience experienced fast first get give gives go good great help helps high including
join keep know known learn level looking make makes making many need needs new next nice one ones part people
plus prior real right role roles strong team teams thing things think time track turn two understand use used
uses using want way ways well work working works world year years apply interested criteria nobody someone
company companies looking excited
""".split())


class Node:
    def __init__(self, tag, attrs, parent):
        self.tag, self.attrs, self.parent, self.kids = tag, dict(attrs), parent, []

    @property
    def classes(self):
        return (self.attrs.get("class") or "").split()

    def text(self):
        out = []
        for k in self.kids:
            out.append(k if isinstance(k, str) else k.text())
        return re.sub(r"\s+", " ", "".join(out)).strip()

    def walk(self):
        yield self
        for k in self.kids:
            if not isinstance(k, str):
                yield from k.walk()

    def find(self, test):
        return [n for n in self.walk() if test(n)]

    def inside(self, test):
        p = self.parent
        while p is not None:
            if test(p):
                return True
            p = p.parent
        return False


class Tree(html.parser.HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.root = Node("root", [], None)
        self.cur = self.root

    def handle_starttag(self, tag, attrs):
        n = Node(tag, attrs, self.cur)
        self.cur.kids.append(n)
        if tag not in VOID:
            self.cur = n

    def handle_startendtag(self, tag, attrs):
        self.cur.kids.append(Node(tag, attrs, self.cur))

    def handle_endtag(self, tag):
        n = self.cur
        while n is not None and n.tag != tag:
            n = n.parent
        if n is not None and n.parent is not None:
            self.cur = n.parent

    def handle_data(self, data):
        if self.cur.tag not in SKIP_TEXT and not self.cur.inside(lambda p: p.tag in SKIP_TEXT):
            self.cur.kids.append(data.replace(" ", " "))


def parse(source):
    t = Tree()
    t.feed(source)
    return t.root


def words(s):
    return re.findall(r"[A-Za-z0-9][A-Za-z0-9'’.+#/-]*", s)


def clip(s, n=70):
    return s if len(s) <= n else s[:n - 3].rstrip() + "..."


# ---------- the checks ----------

def header_items(root):
    """The lines of the header: the name, then each contact item split on its separators."""
    head = root.find(lambda n: n.tag == "header")
    if head:
        blocks = head[0].find(lambda n: "contact-info" in n.classes) or [head[0]]
        text = " | ".join(b.text() for b in blocks)
    else:  # no <header>: everything before the first section heading
        text, body = "", root.text()
        first = root.find(lambda n: n.tag == "h2")
        if first:
            text = body.split(first[0].text(), 1)[0]
    return [x.strip() for x in re.split(r"\s*[|•·]\s*", text) if x.strip()]


def is_contact(item):
    return bool(re.fullmatch(r"[+()\d][\d\s().+-]{6,}", item) or re.fullmatch(r"\S+@\S+\.\S+", item)
                or re.fullmatch(r"(https?://)?[\w.-]+\.[a-z]{2,}(/\S*)?", item, re.I))


def is_location(item):
    if is_contact(item) or len(item.split()) > 6:
        return False
    return bool(re.search(r"\bRemote\b", item) or re.fullmatch(r"[A-Z][\w .'-]+(,\s*[A-Z][\w .'-]+){1,2}", item)
                or re.search(r"\b(Area|County)$", item))


def check_location(root):
    items = header_items(root)
    if any(is_location(i) for i in items):
        return []
    return [{"check": "location", "message": "No location in the header. Scanners and recruiters look for a city "
             "and state, or \"Remote, US\", next to the contact details.", "items": []}]


def body_blocks(root):
    """Visible text blocks: header lines, paragraphs, bullets, and the short lines of the lower sections."""
    return root.find(lambda n: n.tag in ("p", "li") or (n.tag == "div" and set(n.classes) &
                                                      {"contact-info", "cert-item", "edu-details"}))


def check_first_person(root):
    pat = r"(?<![\w'’])(I|I'm|I've|[Mm]y|[Mm]yself|[Ww]e|[Oo]ur)(?![\w'’])"
    hits, n = [], 0
    for b in body_blocks(root):
        t = b.text()
        found = list(re.finditer(pat, t))
        if found:
            n += len(found)
            a, z = max(0, found[0].start() - 30), min(len(t), found[-1].end() + 30)
            hits.append(("..." if a else "") + clip(t[a:z], 110) + ("..." if z < len(t) else ""))
    if not hits:
        return []
    return [{"check": "first-person", "message": "First person in %d place%s. Resumes usually drop the pronoun; "
             "keep it only where it carries the attribution." % (n, "" if n == 1 else "s"), "items": hits}]


def check_paragraphs(root):
    long_ = []
    for p in root.find(lambda n: n.tag == "p"):
        n = len(words(p.text()))
        if n > PARAGRAPH_WORDS:
            label = "Summary" if "summary" in p.classes else "Paragraph"
            long_.append("%s, %d words: %s" % (label, n, clip(p.text(), 60)))
    if not long_:
        return []
    return [{"check": "paragraphs", "message": "%d paragraph%s over %d words. The summary's own cap is about 80; "
             "scanners flag anything past %d as hard to skim." % (len(long_), "" if len(long_) == 1 else "s",
                                                                  PARAGRAPH_WORDS, PARAGRAPH_WORDS), "items": long_}]


def bullets(root):
    jobs = root.find(lambda n: n.tag == "li" and n.inside(lambda p: "job" in p.classes or "experience" in p.classes))
    return jobs or root.find(lambda n: n.tag == "li")


def check_verbs(root):
    first = Counter()
    for b in bullets(root):
        w = words(b.text())
        if w:
            first[w[0]] += 1
    rep = [(v, c) for v, c in first.most_common() if c >= VERB_REPEATS]
    if not rep:
        return []
    return [{"check": "verbs", "message": "Opening verbs used on %d or more bullets. Vary one only if the "
             "replacement claims the same thing: a different verb can be a different tier of claim." % VERB_REPEATS,
             "items": ["%s, %d bullets" % (v, c) for v, c in rep]}]


def check_numbers(root):
    bs = bullets(root)
    bare = [b for b in bs if not re.search(r"\d", b.text())]
    if not bs or not bare:
        return []
    return [{"check": "numbers", "message": "%d of %d bullets carry no number. Each is a question for the resume "
             "interview; add a figure only when the record has one." % (len(bare), len(bs)), "items": []}]


def check_structure(root):
    out = []
    for h in root.find(lambda n: n.tag == "h2"):
        t = h.text()
        if t.lower() not in STANDARD_HEADINGS and re.search(r",|&| and ", t):
            out.append("Heading \"%s\" joins several sections; parsers split or rename it and can drop lines under it"
                       % t)
    for j in root.find(lambda n: "job-title" in n.classes):
        if re.search(r",\s*then\b|\bthen\b.*,| / ", j.text()):
            out.append("Role line \"%s\" holds two titles; a parser may split it into two jobs and guess the dates"
                       % clip(j.text(), 60))
    for item in header_items(root)[1:] if root.find(lambda n: n.tag == "header" and not n.find(
            lambda c: "contact-info" in c.classes)) else header_items(root):
        if not is_contact(item) and not is_location(item) and len(item.split()) > 3:
            out.append("Header line \"%s\" is a sentence; parsers keep the link and drop the words" % clip(item, 60))
    if not out:
        return []
    return [{"check": "structure", "message": "%d line%s a resume parser is likely to split, rename, or drop. "
             "Check what an application form shows after it reads the PDF." % (len(out), "" if len(out) == 1 else "s"),
             "items": out}]


# ---------- military terms ----------

# Only terms that are military wherever they appear. Left out on purpose because civilians use them for
# something else: MOS, PCS, CO, XO, SOP, POC, SPC, CPT, CPL, CPO, CSM, CDR, FOB, NEC, EPR, S3, AFB, RMF, and
# words such as squad, flight, wing, division, and underway.
MILITARY_ACRONYMS = """
NCO NCOIC OIC NCOER FITREP CHIEFEVAL TDY CONUS OCONUS MTOE CSDP FLIPL PMCS OPORD FRAGO OPTEMPO METL UCMJ
1SG SSG SFC SGT GySgt SSgt TSgt MSgt SMSgt CMSgt LCpl AFSC LPO LCPO DFAC JRTC ARCOM
SNCO SNCOIC JEPES MCTIMS RFMSS NAVMC Sgt Cpl
DIVO NAVPERS BUPERS ESWS EIWS TAD PO1 PO2 PO3 NIPRNet SIPRNet NMCI CCRI
A1C SrA EPB IMDS AMXS
MISLE FOSCR COTP OCMI USSF SOPS CCAF
ARNG USAR JFHQ USPFO MUTA ADOS IPPS-A iPERMS SIDPERS MEDPROS PERSTAT ACFT APFT HHC
""".split()
# Navy and Coast Guard rates: a rating and a class, as in IT1, HM2, or MST1. A fixed list, so EC2 and S3 are not caught.
NAVY_RATINGS = ("AD AM AO AT BM CS CTN CTR DC EM EN ET FC GM HM HT IS IT LS MA MM OS QM ST YN "
                "AMT AST ME MK MST").split()  # the last five are Coast Guard ratings
MILITARY_PATTERNS = [
    (r"\b(?:%s)\b" % "|".join(MILITARY_ACRONYMS), False),
    (r"\b(?:%s)[123]\b" % "|".join(NAVY_RATINGS), False),
    (r"\b[3579]-level\b", False),                      # Air Force skill levels
    (r"\b[EOW]-[1-9]\b", False),                       # pay grades
    (r"\bMOS\s+\d\d\w*", False),                      # "MOS 92Y"; MOS alone is also a Microsoft credential
    (r"\b[SGJ]-[1-9]\b", False),                        # staff sections: S-4, G-3
    (r"\b(?:platoons?|battalions?|brigades?|regiments?|squadrons?|fire ?teams?|garrison|downrange|"
     r"in theater|area of operations|chain of command|division officers?|work ?center supervisors?|"
     r"coxswains?|captain of the port|combat mission ready|battle assembl(?:y|ies)|"
     r"m-day|title (?:10|32) (?:orders|status|duty))\b", True),
]


BLOCKS = {"li", "p", "div", "td", "th", "tr", "h1", "h2", "h3", "h4", "ul", "ol", "section", "header", "br"}


def spaced_text(node):
    """Text with a space at every block boundary, so the last word of one bullet and the first of the
    next are not read as one word."""
    out = []
    for k in node.kids:
        if isinstance(k, str):
            out.append(k)
        else:
            out.append((" %s " if k.tag in BLOCKS else "%s") % spaced_text(k))
    return "".join(out)


def check_military_terms(root):
    text = re.sub(r"\s+", " ", spaced_text(root))
    found = Counter()
    for pattern, any_case in MILITARY_PATTERNS:
        for m in re.finditer(pattern, text, re.I if any_case else 0):
            found[m.group(0) if not any_case else m.group(0).lower()] += 1
    if not found:
        return []
    n = len(found)
    return [{"check": "military-terms", "message": "%d military term%s a civilian reader may not parse. Use the "
             "plain words from Profile.md's terms table, or keep one on purpose (an official duty title beside its "
             "plain-words title is fine). A translation is a claim until the candidate approves it."
             % (n, "" if n == 1 else "s"),
             "items": ["%s, %d place%s" % (t, c, "" if c == 1 else "s") for t, c in sorted(found.items())]}]


# ---------- posting terms ----------

def norm(w):
    w = w.lower().strip(".'’-/")
    if len(w) > 3 and w.endswith("s") and not w.endswith(("ss", "us", "sis", "xis")):
        w = w[:-1]
    return w


def phrases(text):
    """Runs of words between punctuation, so a term never spans a sentence or list break."""
    text = re.sub(r"`[^`]*`|https?://\S+|\*\*[^*\n]*:\*\*", " ", text)
    for chunk in re.split(r"[.,;:!?()\[\]\"“”\n•*|]+|\s[-–—]\s", text):
        # a contraction (we're, you'll) is never a term: it becomes a stopword so it also breaks a bigram
        ws = ["the" if re.search(r"['’]\w", w) else norm(w) for w in re.findall(r"[A-Za-z][A-Za-z0-9+#'’/-]*", chunk)]
        ws = [w for w in ws if w]
        if ws:
            yield ws


def term_counts(text, skip=()):
    skip = STOPWORDS | {norm(s) for s in skip}
    uni, bi = Counter(), Counter()
    for ws in phrases(text):
        for i, w in enumerate(ws):
            if w not in skip and len(w) > 2:
                uni[w] += 1
                if i + 1 < len(ws) and ws[i + 1] not in skip and len(ws[i + 1]) > 2:
                    bi[w + " " + ws[i + 1]] += 1
    return uni, bi


def check_posting_terms(root, posting, skip=()):
    p_uni, p_bi = term_counts(posting, skip)
    r_uni, r_bi = term_counts(root.text())
    missing = [(t, c) for t, c in p_bi.items() if c >= 2 and not r_bi[t]]
    in_missing_bigram = {w for t, _ in missing for w in t.split()}
    missing += [(t, c) for t, c in p_uni.items() if c >= 3 and not r_uni[t] and t not in in_missing_bigram]
    missing.sort(key=lambda x: (-x[1], x[0]))
    if not missing:
        return []
    shown = missing[:MAX_TERMS]
    return [{"check": "posting-terms", "message": "%d repeated posting term%s never appear in the resume. Mirror a "
             "term only where Profile.md backs it; the rest are gaps or interview questions."
             % (len(missing), "" if len(missing) == 1 else "s"),
             "items": ["%s (posting %d)" % (t, c) for t, c in shown]}]


def run(source, posting=None, skip=()):
    """All findings for one resume's HTML source: a list of {check, message, items}."""
    root = parse(source)
    out = []
    for fn in (check_location, check_first_person, check_paragraphs, check_verbs, check_numbers, check_structure,
               check_military_terms):
        out += fn(root)
    if posting:
        out += check_posting_terms(root, posting, skip)
    return out


def main(argv):
    args, posting, skip, as_json, strict = [], None, [], False, False
    it = iter(argv)
    for a in it:
        if a == "--posting":
            posting = next(it, None)
        elif a == "--skip":
            skip = re.split(r"[,\s]+", next(it, "") or "")
        elif a == "--json":
            as_json = True
        elif a == "--strict":
            strict = True
        else:
            args.append(a)
    if len(args) != 1 or (posting is None and "--posting" in argv):
        sys.stderr.write(__doc__.split("\n\n")[1] + "\n")
        return 2
    with open(args[0], encoding="utf-8") as f:
        source = f.read()
    ptext = None
    if posting:
        with open(posting, encoding="utf-8") as f:
            ptext = f.read()
    found = run(source, ptext, skip)
    if as_json:
        print(json.dumps(found, indent=2, ensure_ascii=False))
    elif not found:
        print("resume-checks: nothing to look at (%s)" % args[0])
    else:
        print("resume-checks: %d to look at (%s)" % (len(found), args[0]))
        for f_ in found:
            print("CHECK %s: %s" % (f_["check"], f_["message"]))
            for i in f_["items"]:
                print("  " + i)
    return 1 if (strict and found) else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

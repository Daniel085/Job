#!/usr/bin/env python3
"""Sweep Greenhouse / Ashby / Lever / Workable / SmartRecruiters / Recruitee / Rippling boards for postings whose titles match your target roles.

Usage:
  python3 -I scripts/sweep-boards.py out.json                      # product-management titles (default)
  python3 -I scripts/sweep-boards.py out.json --preset gtm         # sales, growth, revenue, partnerships leadership
  python3 -I scripts/sweep-boards.py out.json --titles "data scientist|ml engineer" --exclude "intern"
Then filter out.json by date, title, and location; see jobs/Seed-Jobs.md.

--preset picks a built-in title filter (see PRESETS below; add your own there). --titles and --exclude
take regular expressions (case-insensitive) and override the preset's patterns. Edit the board slug
lists below to point the sweep at your target companies.
Prints a per-board status line to stderr and writes every matching job to out.json.

Each run also writes a dated snapshot, jobs/snapshots/YYYY-MM-DD.json: the jobs (descriptions cut to
8,000 characters) plus every board's status, so scripts/hiring-signals.py can tell a closed posting from
a board that did not answer. A second run on the same day replaces that day's snapshot. Runs with another
preset or a custom --titles filter go to jobs/snapshots/<preset> or jobs/snapshots/custom, so each history
compares like with like. --snapshot-dir changes the folder; --no-snapshot skips it.
"""
import argparse
import concurrent.futures as cf
import datetime as dt
import json
import os
import re
import sys

import urllib.error
import urllib.request


class _Resp:
    def __init__(self, status_code, body):
        self.status_code, self._body = status_code, body

    def json(self):
        return json.loads(self._body)


class requests:  # minimal stand-in so the sweep runs on a stock Python with no installs
    @staticmethod
    def get(url, headers=None, timeout=25):
        req = urllib.request.Request(url, headers=headers or {})
        try:
            with urllib.request.urlopen(req, timeout=timeout) as r:
                return _Resp(r.status, r.read().decode("utf-8", "replace"))
        except urllib.error.HTTPError as e:
            return _Resp(e.code, "")

TIMEOUT = 25
HDRS = {"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130.0.0.0 Safari/537.36"}

PRESETS = {
    # Product management: individual contributors through heads of product.
    "pm": (
        r"product (manager|management|lead|leader|owner)|head of product|"
        r"(director|vp|vice president|chief).*product(?!ion)|product(?!ion).*(director|vp)|"
        r"platform pm\b|\bpm\b",
        r"product marketing|product design|product analyst|product operations|"
        r"product counsel|product security|product support|product specialist|"
        r"product engineer|sales|account|solutions",
    ),
    # Go-to-market leadership: sales, revenue, growth, commercial, customer success, partnerships.
    "gtm": (
        r"chief (growth|revenue|commercial|sales|customer|business) officer|\b(cro|cco|cgo)\b|"
        r"(vp|vice president|svp|evp|head|director|general manager|\bgm\b).*(sales|revenue|growth|commercial|"
        r"go[- ]to[- ]market|gtm|customer success|partnerships?|alliances|business development|channel)|"
        r"(sales|revenue|growth|commercial|partnerships?|alliances|channel).*(vp|vice president|head|director|leader)",
        r"sales engineer|solutions engineer|engineering|software|intern|coordinator|associate|"
        r"representative|\bsdr\b|\bbdr\b|recruit",
    ),
}
TITLE_RE = re.compile(PRESETS["pm"][0], re.I)
EXCLUDE_RE = re.compile(PRESETS["pm"][1], re.I)

GREENHOUSE = """gleanwork anthropic twilio mercury pagerduty postman gitlab vercel telnyx54 pindropsecurity stytch withpersona cloudflare datadog confluent
hashicorp netlify launchdarkly workato zapier shopify atlassian plaid stripe adyen checkoutcom lithic unit modern-treasury
databricks snowflake sinch infobip plivo bandwidth dialpad ringcentral eightbyeight pubnub ably getstream sendbird deepgram
assemblyai speechmatics livekit daily cresta observeai polyai hume vapi retellai bland replit render railway
flyio planetscale neon turso resend knock courier svix hookdeck merge finch nango paragon retool
airtable notion linear figma segment rudderstack braze customerio intercom zendesk ada glean writer harvey
cognition anysphere perplexity scale labelbox weightsandbiases elastic mongodb redis cockroachlabs timescale clickhouse grafana newrelic
sentry honeycomb chronosphere pulumi spacelift env0 harness circleci buildkite sonarsource snyk wiz lacework orca
okta auth0 pingidentity sailpoint cyberark saviynt beyondidentity transmitsecurity frontegg authzed ory oso osohq permitio
cerbos aembit astrixsecurity sgnl veza conductorone opalsecurity britive natoma prove telesign socure alloy sardine
persona idme jumio onfido veriff mulesoft boomi tyk gravitee solo stoplight smartbear redocly bumpsh
readme mintlify speakeasy stainless zuplo apollographql hasura stepzen fauna supabase nhost appwrite convex openai
mistral togetherai baseten modal replicate langchain composio arcade browserbase elevenlabs cartesia smallest rime gladia
observe soundhound dubber miarec revmo genesys five9 nice talkdesk aircall gong kore uniphore box
dropbox docusign asana monday smartsheet coinbase kraken circle ripple fireblocks samsara verkada gusto deel
remote lattice block squareup affirm klarna marqeta moov highnote dwolla increase column brex ramp
mercuryfinance calendly cal hubspot pipedrive attentive klaviyo iterable duolingo coursera udemy gitpod coder jetbrains
twilio-segment sendgrid cisco webex discord reddit pinterest instacart doordash samsara scaleai descope tailscale make
nebius coreweave chainguard
""".split()

ASHBY = """apollo-graphql g2 wheel temporal clickhouse harvey lambda twelve-labs 1password openai temporal livekit supabase plaid deepgram
snowflake decagon sierra code-metal elevenlabs clerk workos opal basis traba loancrate solvea mercury notion
linear ramp vercel replit cursor anysphere cognition perplexity harvey glean writer sierra-ai modal baseten
fireworks-ai togetherai together-ai replicate langchain composio arcade-ai browserbase vapi retell cartesia bland smallest rime
hume gladia assemblyai speechmatics stripe lithic unit moderntreasury increase column highnote moov alloy sardine
persona socure resend knock courier svix hookdeck merge finch nango paragon retool airtable figma
segment braze customerio intercom zendesk ada hasura convex neon turso planetscale railway render flyio
mintlify speakeasy stainless zuplo readme redocly bump oso osohq permitio cerbos aembit astrix sgnl
veza conductorone britive natoma p0 token-security oasis authzed ory frontegg transmit stytch pulumi spacelift
harness buildkite snyk wiz grafana sentry honeycomb chronosphere clickhouse elastic cockroachlabs timescale redis deel
lattice gusto coinbase kraken circle fireblocks calendly cal attentive klaviyo iterable duolingo gitpod coder
discord instacart doordash samsara verkada twelve-labs twelvelabs pipedream zapier n8n smithery superhuman warp posthog
sourcegraph teleport cloudflare anthropic scale weave wandb openrouter groq cerebras sambanova lambda lambdalabs crusoe
vast runpod cohere trulioo fireworks nylas goteleport kong
""".split()

LEVER = """agiloft findem telnyx bandwidth dialpad ringcentral pubnub ably getstream sendbird plaid mulesoft boomi tyk
gravitee readme apollo hasura okta auth0 pingidentity sailpoint cyberark saviynt transmit frontegg veza conductorone
prove telesign socure alloy jumio onfido veriff genesys five9 nice talkdesk aircall gong kore
uniphore cresta observeai polyai soundhound box dropbox docusign asana monday smartsheet coinbase kraken circle
ripple samsara verkada gusto lattice block affirm klarna marqeta moov dwolla brex calendly hubspot
pipedrive attentive klaviyo iterable duolingo coursera udemy gitpod coder palantir databricks snowflake elastic mongodb
redis cockroachlabs clickhouse grafana newrelic sentry honeycomb pulumi harness circleci buildkite sonarsource snyk wiz
lacework orca mistral labelbox wandb twilio sinch infobip plivo elevenlabs deepgram assemblyai speechmatics airslate
anchorage
""".split()

# Four more systems with public job lists (added December 13, 2026). The slug is the company name in the
# careers URL: apply.workable.com/<slug>, jobs.smartrecruiters.com/<slug>, <slug>.recruitee.com,
# ats.rippling.com/<slug>/jobs. scripts/check-boards.py finds which system a company moved to.
WORKABLE = """flosum""".split()

SMARTRECRUITERS = """""".split()

RECRUITEE = """apideck""".split()

RIPPLING = """anaconda shippo rippling agora""".split()


def body_of(r):
    """Response text from either HTTP stand-in (the requests library or the urllib fallback)."""
    t = getattr(r, "text", None)
    return t if isinstance(t, str) else r._body


def money(text):
    if not text:
        return ""
    tail = r"(?:\s?(?:-|\u2013|\u2014|to)\s?\$?\s?\d{2,3}(?:,\d{3})?(?:\.\d+)?(?:\s?[kK])?)?"  # "-200,000" or "-220K"
    not_base = re.compile(r"^\W{0,3}(?:/\s?(?:hr|hour)|per hour|hourly|(?:in\s)?(?:sign|bonus|ote|on-target|commission|"
                          r"variable|funding|raised|equity|stock|rsu|relocation|stipend))", re.I)
    m = [x.group() for x in re.finditer(r"(?<![A-Za-z])\$\s?\d{2,3}(?:,\d{3})(?:\.\d+)?(?:\s?[kK])?" + tail
                                        + r"|(?<![A-Za-z])\$\s?\d{2,3}[kK]?" + tail, text)
         if not not_base.match(text[x.end():x.end() + 30])]
    return " ".join(dict.fromkeys(m))[:120]


def strip_html(s):
    import html
    s = html.unescape(s or "")
    return re.sub(r"<[^>]+>", " ", s)


def gh(slug):
    r = requests.get(f"https://boards-api.greenhouse.io/v1/boards/{slug}/jobs?content=true",
                     headers=HDRS, timeout=TIMEOUT)
    if r.status_code != 200:
        return None
    out = []
    for j in r.json().get("jobs", []):
        t = j.get("title", "")
        if not TITLE_RE.search(t) or EXCLUDE_RE.search(t):
            continue
        content = strip_html(j.get("content", ""))
        out.append({
            "ats": "greenhouse", "company": slug, "title": t,
            "location": (j.get("location") or {}).get("name", ""),
            "date": (j.get("updated_at") or j.get("first_published") or "")[:10],
            "first_published": (j.get("first_published") or "")[:10],
            "url": j.get("absolute_url"),
            "remote": bool(re.search(r"remote", (j.get("location") or {}).get("name", "") + " " + content[:3000], re.I)),
            "comp": money(content),
            "desc": content,
        })
    return out


def ashby(slug):
    r = requests.get(f"https://api.ashbyhq.com/posting-api/job-board/{slug}?includeCompensation=true",
                     headers=HDRS, timeout=TIMEOUT)
    if r.status_code != 200:
        return None
    out = []
    for j in r.json().get("jobs", []):
        t = j.get("title", "")
        if not TITLE_RE.search(t) or EXCLUDE_RE.search(t):
            continue
        comp = ""
        c = j.get("compensation") or {}
        if c.get("compensationTierSummary"):
            comp = c["compensationTierSummary"]
        else:
            comp = money(j.get("descriptionPlain", ""))
        out.append({
            "ats": "ashby", "company": slug, "title": t,
            "location": j.get("location", "") + (" | " + ", ".join(a.get("location", "") for a in j.get("secondaryLocations", [])) if j.get("secondaryLocations") else ""),
            "date": (j.get("publishedAt") or "")[:10],
            "first_published": (j.get("publishedAt") or "")[:10],
            "url": j.get("jobUrl"),
            "remote": bool(j.get("isRemote")),
            "comp": comp,
            "dept": j.get("department", ""),
            "desc": j.get("descriptionPlain", ""),
        })
    return out


def lever(slug):
    r = requests.get(f"https://api.lever.co/v0/postings/{slug}?mode=json", headers=HDRS, timeout=TIMEOUT)
    if r.status_code != 200:
        return None
    out = []
    for j in r.json():
        t = j.get("text", "")
        if not TITLE_RE.search(t) or EXCLUDE_RE.search(t):
            continue
        cats = j.get("categories") or {}
        desc = strip_html(j.get("descriptionPlain") or j.get("description") or "") + " " + strip_html(j.get("additionalPlain") or "")
        created = dt.datetime.utcfromtimestamp((j.get("createdAt") or 0) / 1000).date().isoformat()
        out.append({
            "ats": "lever", "company": slug, "title": t,
            "location": cats.get("location", "") + " / " + (j.get("workplaceType") or ""),
            "date": created, "first_published": created,
            "url": j.get("hostedUrl"),
            "remote": "remote" in ((j.get("workplaceType") or "") + cats.get("location", "")).lower(),
            "comp": money(desc),
            "dept": cats.get("team", ""),
            "desc": desc,
        })
    return out


def workable(slug):
    r = requests.get(f"https://apply.workable.com/api/v1/widget/accounts/{slug}?details=true", headers=HDRS, timeout=TIMEOUT)
    if r.status_code == 429:
        raise RateLimited(slug)
    if r.status_code != 200:
        return None
    out = []
    for j in r.json().get("jobs", []):
        t = j.get("title", "")
        if not TITLE_RE.search(t) or EXCLUDE_RE.search(t):
            continue
        desc = strip_html(j.get("description", ""))
        loc = ", ".join(x for x in (j.get("city"), j.get("state"), j.get("country")) if x)
        out.append({
            "ats": "workable", "company": slug, "title": t,
            "location": loc + (" / Remote" if j.get("telecommuting") else ""),
            "date": (j.get("published_on") or j.get("created_at") or "")[:10],
            "first_published": (j.get("published_on") or j.get("created_at") or "")[:10],
            "url": j.get("url") or j.get("shortlink"),
            "remote": bool(j.get("telecommuting")),
            "comp": money(desc), "dept": j.get("department", ""), "desc": desc,
        })
    return out


def smartrecruiters(slug):
    out, offset = [], 0
    while True:
        r = requests.get(f"https://api.smartrecruiters.com/v1/companies/{slug}/postings?limit=100&offset={offset}",
                         headers=HDRS, timeout=TIMEOUT)
        if r.status_code == 429:
            raise RateLimited(slug)
        if r.status_code != 200:
            return None
        data = r.json()
        if offset == 0 and not data.get("totalFound"):
            return None  # unknown companies answer 200 with nothing in them
        for j in data.get("content", []):
            t = j.get("name", "")
            if not TITLE_RE.search(t) or EXCLUDE_RE.search(t):
                continue
            d = requests.get(j.get("ref") or "", headers=HDRS, timeout=TIMEOUT) if j.get("ref") else None
            ad = (d.json().get("jobAd") or {}).get("sections", {}) if d is not None and d.status_code == 200 else {}
            desc = " ".join(strip_html((ad.get(k) or {}).get("text", "")) for k in
                            ("jobDescription", "qualifications", "additionalInformation"))
            loc = j.get("location") or {}
            out.append({
                "ats": "smartrecruiters", "company": slug, "title": t,
                "location": loc.get("fullLocation", ""),
                "date": (j.get("releasedDate") or "")[:10], "first_published": (j.get("releasedDate") or "")[:10],
                "url": f"https://jobs.smartrecruiters.com/{slug}/{j.get('id')}",
                "remote": bool(loc.get("remote")),
                "comp": money(desc), "dept": (j.get("department") or {}).get("label", ""), "desc": desc,
            })
        offset += 100
        if offset >= data.get("totalFound", 0):
            return out


def recruitee(slug):
    r = requests.get(f"https://{slug}.recruitee.com/api/offers/", headers=HDRS, timeout=TIMEOUT)
    if r.status_code != 200:
        return None
    out = []
    for j in r.json().get("offers", []):
        t = j.get("title", "")
        if not TITLE_RE.search(t) or EXCLUDE_RE.search(t):
            continue
        desc = strip_html((j.get("description") or "") + " " + (j.get("requirements") or ""))
        out.append({
            "ats": "recruitee", "company": slug, "title": t,
            "location": j.get("location", "") + (" / Remote" if j.get("remote") else ""),
            "date": (j.get("published_at") or j.get("created_at") or "")[:10],
            "first_published": (j.get("published_at") or j.get("created_at") or "")[:10],
            "url": j.get("careers_url"),
            "remote": bool(j.get("remote")),
            "comp": money(desc), "dept": j.get("department", ""), "desc": desc,
        })
    return out


def rippling(slug):
    r = requests.get(f"https://ats.rippling.com/api/v2/board/{slug}/jobs", headers=HDRS, timeout=TIMEOUT)
    if r.status_code != 200:
        return None
    out = []
    for j in r.json().get("items", []):
        t = j.get("name", "")
        if not TITLE_RE.search(t) or EXCLUDE_RE.search(t):
            continue
        locs = j.get("locations") or []
        created, desc = "", ""
        page = requests.get(j.get("url") or "", headers=HDRS, timeout=TIMEOUT) if j.get("url") else None
        if page is not None and page.status_code == 200:  # the list has no date or text; the page's data does
            m = re.search(r'<script id="__NEXT_DATA__"[^>]*>(.*?)</script>', body_of(page), re.S)
            if m:
                stack = [json.loads(m.group(1))]
                while stack:  # find the job object: it has createdOn and a description with a "role" part
                    o = stack.pop()
                    if isinstance(o, dict):
                        dsc = o.get("description")
                        if isinstance(dsc, dict) and "role" in dsc and isinstance(o.get("createdOn"), str):
                            created = o["createdOn"][:10]
                            desc = strip_html(dsc.get("role") or "")
                            break
                        stack.extend(o.values())
                    elif isinstance(o, list):
                        stack.extend(o)
        out.append({
            "ats": "rippling", "company": slug, "title": t,
            "location": " | ".join(f"{x.get('name', '')} ({x.get('workplaceType', '')})" for x in locs),
            "date": created, "first_published": created,
            "url": j.get("url"),
            "remote": any((x.get("workplaceType") or "") == "REMOTE" for x in locs),
            "comp": money(desc), "dept": (j.get("department") or {}).get("name", ""), "desc": desc,
        })
    return out


class RateLimited(Exception):
    """A board that answered 429 is busy, not gone; reported as an error so check-boards.py skips it."""


def run(fn, slug):
    try:
        res = fn(slug)
    except Exception as e:  # noqa
        return slug, fn.__name__, f"ERR {type(e).__name__}", []
    if res is None:
        return slug, fn.__name__, "no board", []
    return slug, fn.__name__, f"{len(res)} matching roles", res


def main():
    global TITLE_RE, EXCLUDE_RE
    ap = argparse.ArgumentParser(description="Sweep job boards for matching titles.")
    ap.add_argument("out", help="output JSON file")
    ap.add_argument("--preset", choices=sorted(PRESETS), default="pm", help="built-in title filter (default: pm)")
    ap.add_argument("--titles", help="regex of titles to keep (overrides the preset)")
    ap.add_argument("--exclude", help="regex of titles to drop (overrides the preset)")
    ap.add_argument("--snapshot-dir", help="folder for the dated snapshot (default: jobs/snapshots for the pm preset, "
                                           "jobs/snapshots/<preset> or jobs/snapshots/custom otherwise)")
    ap.add_argument("--no-snapshot", action="store_true", help="do not write a snapshot")
    args = ap.parse_args()
    TITLE_RE = re.compile(args.titles or PRESETS[args.preset][0], re.I)
    EXCLUDE_RE = re.compile(args.exclude if args.exclude is not None else PRESETS[args.preset][1], re.I)
    out_path = args.out
    jobs = []
    boards = {}
    tasks = ([(gh, s) for s in dict.fromkeys(GREENHOUSE)] + [(ashby, s) for s in dict.fromkeys(ASHBY)] + [(lever, s) for s in dict.fromkeys(LEVER)]
             + [(workable, s) for s in dict.fromkeys(WORKABLE)] + [(smartrecruiters, s) for s in dict.fromkeys(SMARTRECRUITERS)]
             + [(recruitee, s) for s in dict.fromkeys(RECRUITEE)] + [(rippling, s) for s in dict.fromkeys(RIPPLING)])
    with cf.ThreadPoolExecutor(max_workers=12) as ex:
        for slug, ats, status, res in ex.map(lambda t: run(*t), tasks):
            print(f"{ats:11s} {slug:22s} {status}", file=sys.stderr)
            boards[f"{ {'gh': 'greenhouse'}.get(ats, ats)}:{slug}"] = status
            jobs.extend(res)
    # de-dup by url
    seen = {}
    for j in jobs:
        seen.setdefault(j["url"], j)
    jobs = sorted(seen.values(), key=lambda j: j["date"], reverse=True)
    json.dump(jobs, open(out_path, "w"), indent=1)
    print(f"\n{len(jobs)} matching jobs written to {out_path}", file=sys.stderr)
    if not args.no_snapshot:
        if not args.snapshot_dir:
            base = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "jobs", "snapshots")
            custom = args.titles or args.exclude is not None
            args.snapshot_dir = base if (args.preset == "pm" and not custom) else os.path.join(base, "custom" if custom else args.preset)
        today = dt.date.today().isoformat()
        os.makedirs(args.snapshot_dir, exist_ok=True)
        snap_path = os.path.join(args.snapshot_dir, f"{today}.json")
        snap = {
            "date": today,
            "filter": {"preset": args.preset, "titles": TITLE_RE.pattern, "exclude": EXCLUDE_RE.pattern},
            "boards": boards,
            "jobs": [dict(j, desc=(j.get("desc") or "")[:8000]) for j in jobs],
        }
        with open(snap_path, "w") as f:
            json.dump(snap, f, indent=1)
        print(f"snapshot written to {os.path.normpath(snap_path)}", file=sys.stderr)


if __name__ == "__main__":
    main()

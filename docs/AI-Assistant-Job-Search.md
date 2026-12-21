# How roles are found, scored, and tracked

This document is the reference for the evaluation half of the repository: where postings come from, how each one is scored against `Profile.md`, what the fit analysis has to contain, and how the tracker is kept. `CLAUDE.md` summarizes it; this is the long form.

## Inputs

- `Profile.md`. Read all of it before scoring anything. The score depends on the candidate's record, their stated gaps, their pay numbers, and their location rules, and all four live there.
- The posting. Fetched from the employer's own page where possible. Many careers pages are rendered by JavaScript and return an empty shell to a plain fetch; the applicant-tracking systems behind them usually expose a JSON endpoint (Greenhouse, Ashby, Lever, Workday, SmartRecruiters), and a headless browser works for the rest.
- `jobs/target-roles.json`, for the titles every search looks for, and `jobs/Seed-Jobs.md`, for the patterns behind them.

## Output

`jobs/Similar-Job-Postings.md`, with a status block at the top, one full entry per role at or above the bar, and a table of below-threshold roles after each run.

## The scoring method

Start at zero and add or subtract. Use the posting's own requirements, not a generic idea of the role.

Add:

| For | Points |
|---|---|
| Direct experience with the tools, methods, or responsibilities the posting names | 10 to 20 |
| Exceeding the years of experience required | 5 to 10 |
| Domain match (the posting's industry or customer is one on the record) | 10 to 15 |
| Previous experience at a similar company (size, stage, business model) | 5 to 10 |
| Leadership experience the posting asks for, of the kind the record has | 10 to 15 |
| Matching seniority | 5 to 10 |
| Licenses, certifications, patents, or publications the posting values | up to 5 |

Subtract:

| For | Points |
|---|---|
| A required skill or domain that is not on the record | 10 to 20 |
| Fewer years than required | 10 to 15 |
| Industry mismatch | 5 to 10 |
| A location constraint the candidate has not accepted (on-site, hybrid in a city they are not in, residency) | 5 to 10 |
| A pay band between the acceptable and preferred numbers | small, about 3 to 5 |
| A title two or more levels under the record | 5 to 10 |

Then apply the exclusions, which are not point deductions:

- A band whose top is under the candidate's acceptable base is excluded, whatever the score.
- A posting older than sixty days is excluded unless it has been refreshed or the employer confirms it is open.
- A posting with no working application link is excluded.
- A posting that requires a legal status the candidate lacks (a right to work in a region, a clearance) is excluded. So is one that requires a license the candidate does not hold and cannot get in time (a nursing license, a CPA, a bar admission); a license that is only preferred is a deduction.

For a candidate whose record is military service (`docs/Military-Transition.md`):

- Years in an assignment count as years of experience in the work that assignment was, at the scope Profile.md records. Do not discount them for being military, and do not count all years of service toward a requirement only some assignments meet.
- "Or equivalent experience" is met by service that did the work. A degree required with no alternative is a missing requirement, scored as one.
- A current clearance the posting requires scores as direct experience with a named requirement. A lapsed clearance is not a held one; score it as a preferred item and say so in the analysis.
- Veterans' preference and employer veteran-hiring programs are noted in the entry and never added to the score.
- "No civilian employer yet" is not a deduction by itself. Missing commercial software, profit-and-loss responsibility, or an industry are, where the posting asks for them.

The bar is 75. A role at or above it gets a full entry and a package. A role under it gets a row in the below-threshold table.

Two deliberate exceptions are written into `CLAUDE.md`. A role shared by a friend or family member is packaged at 65 or above if the candidate accepts its location, with the location presented as their decision rather than a reason to exclude. And the candidate may ask for a package below the bar for reasons of their own (a local office, a former employer); the tracker records the score honestly and notes that the package was built at their request.

### Reading the ranges

- 90 to 100: the posting could have been written from the record. Full package, plus research on the team.
- 80 to 89: strong match with one or two named gaps. Full package.
- 75 to 79: good match with real gaps. Package when the pipeline is thin or the role has something specific going for it.
- 60 to 74: the surface fits but a requirement does not. Log it with the reason; it may come back under a different rule (a revised pay band, a location decision).
- Under 60: log it in one line.

### Things that are not points

The posting's prose is not the requirement; the requirements list is. A requirement such as "active CPA" or "8+ years on public APIs" is either on the record or it is not. Something listed under preferred qualifications ("standard costing experience preferred") is a small deduction when missing, not a large one.

The score describes fit, not desirability. A high band at a company the candidate dislikes is still a high score; the decision to apply is theirs and goes in the status block, not in the number.

### A worked example

The fictional candidate in `examples/Profile-example.md` against the fictional Northwind posting in `examples/jobs/Similar-Job-Postings.md`:

| Item | Change | Running total |
|---|---|---|
| Public API, webhooks, SDKs, portal: all named in the posting and all on the record | +20 | 20 |
| Eight years required, eleven on the record | +8 | 28 |
| "Has taken a partner-only API to self-serve": the Ledgerline move, with numbers | +15 | 43 |
| Payments domain, three years | +12 | 55 |
| "Writes API standards other teams build against": co-wrote them with Architecture (shared credit, so the middle of the range) | +10 | 65 |
| Deprecation experience: the Brightmail endpoint retirement | +10 | 75 |
| Staff title matches | +6 | 81 |
| Band top of $245K reaches the preferred $220K | 0 | 81 |
| Remote US | 0 | 81 |
| "Pricing input" under responsibilities; one usage-based launch on the record | 0 (not a requirement) | 81 |

Final: 81. Note what did not happen: the candidate's mentoring of two PMs did not count as leadership, because the posting did not ask for people management and the record does not contain it. If the posting had required "4+ years managing PMs," that would be a 15 to 20 point deduction and a line in the gaps.

A second worked example, for an accountant, is in `examples/applications/alder-creek-accounting-manager/application-checklist.md`. It shows the opposite case: the posting requires supervising staff, the record has one direct report, and the points land at the bottom of the range with the gap named.

## The fit analysis

Each full entry carries a short analysis with both strengths and gaps. The format is fixed so entries can be compared:

```
**Fit analysis:**
- **Strength, partner-only to self-serve:** Ledgerline, 60 partner integrations to 900 active API customers in fourteen months; 31% of 2025 new revenue through self-serve (Profile.md, Key Achievements)
- **Strength, API standards:** co-wrote the design standards with Architecture; reviewed every proposal across four teams
- **Gap, pricing:** "pricing input" is listed under responsibilities; one usage-based launch on the record
- **Gap, band:** top of $245K clears the preference, but the level question still needs asking
```

Rules for the analysis:

1. Every strength cites the record: a role, a number, a section of `Profile.md`. "Strong API background" is not evidence.
2. Every entry has at least one gap. A posting with no gap has not been read closely.
3. The verb in a strength is the one `Profile.md` uses. If the profile says "helped guide the structure of the API with Architecture," the strength does not say "designed the API."
4. Product facts stay product facts. What the candidate's former employer's platform does is context; what the candidate did is the claim.
5. Quote the posting where the match is specific. It makes the entry checkable and gives the cover letter its opening.

## The below-threshold table

After every run, the roles that fell short go in a table under the run's heading:

```
| Role | Comp / location / posted | Score | Why it falls short |
|------|--------------------------|-------|--------------------|
| [Director of PM, Developer Platform, Meridian Cloud](link) | $230K-$310K; remote US; Jan 3 | 62 | Leads a team of six PMs; "4+ years managing PMs" is required and the record has mentoring only |
```

One line per role, with the reason stated as the posting's requirement against the record. A role can move out of this table later: when a pay rule changes, when the candidate opens a location, or when the posting is reissued at a different level. Re-score it under the new rule and say so.

## Screened-out roles

A pass drops many titles before scoring: hybrid or in-office only (when the candidate wants remote), below the level sought, a pay band under the floor, not the kind of role sought, or posted more than 60 days ago. Log every one of them, so a later question ("didn't we see a role at that company?") has an answer in the files.

- In `jobs/Similar-Job-Postings.md`, under the run's heading, one line: **Screened out before scoring (N):** Company, title (reason); Company, title (reason); ... Reasons are short: `hybrid`, `in-office`, `below level`, `pay under floor`, `different role`, `stale`, `non-US`.
- If you keep `jobs/pipeline.csv`, add one row each with stage `screened_out`, no score, the pass date, the source, pay and location if known, the link, and the reason in the notes. Skip a role already in the file (match on link or company and title). Count these rows as "postings seen," not as roles evaluated.
- Titles matching `exclude` in `jobs/target-roles.json` are not logged: the sweep drops them before anyone sees them. Keep that list narrow for the same reason.

## Keeping the tracker

- The status block at the top lists what is submitted and awaiting a response, what is prepared and not yet submitted, what is waiting on the candidate, and when the next sweep is due. Update it on every change; it is what the candidate reads first.
- Full entries are sorted by score within their run's section. Runs are dated.
- When a posting closes, mark the heading closed with the date rather than deleting the entry. The analysis is still useful when the role is reposted.
- When a package is submitted, record the date in the status block and in the entry, and note anything to raise on the first call (the level, the pay tier, the location).
- Update the "Last Updated" line at the top of the file on every edit.

## Where postings come from

**Your target roles.** `jobs/target-roles.json` says which titles to look for, and every script below reads it: `titles` to keep, `exclude` to drop, an optional `seniority` pattern for whole career sites, and the plain `queries` typed into search boxes. Start from `templates/target-roles-template.json`, or from a built-in set with `"preset": "pm"` or `"preset": "gtm"`. `scripts/targets.py` documents the fields. With no file, the searches stop and say so. For a one-off, pass `--titles` or `--preset` to the script.

**Company boards through their APIs.** `scripts/sweep-boards.py` holds one slug list per hiring system: Greenhouse, Ashby, Lever, Workable, SmartRecruiters, Recruitee, and Rippling. Each slug is the company's board identifier, visible in the URL of its careers page. The script calls the public JSON endpoint for every slug, keeps the postings whose titles match your target roles, and writes them out with description text, location, date, URL, and any dollar figures found. The lists that come with the script are mostly software companies; edit them for the employers you care about. About 190 of the 320 or so companies listed answered in December 2026.

**Keeping the lists alive.** Companies change hiring systems (Kong moved from Lever to Ashby) and board names (Glean's Greenhouse board is `gleanwork`), and a dead name answers "no board" every week without anyone noticing. Once a month or so, run `python3 -I scripts/check-boards.py`: it takes every name that answered nowhere in the latest snapshot, tries it on all seven systems, and prints a sample title and description for each match. A name can belong to another company on another system, so read the samples, then add the real moves with `--add system:name,...`. Names that answer nowhere need a look at the company's careers page: fix the name, or put the company on the watchlist.

**Careers pages with no board API.** `jobs/watchlist.txt` lists a few companies that post only on their own site (`Company | careers URL`, 10 to 20 at most). `python3 -I scripts/careers-watch.py` reads each page and lists matching titles in the sweep's format. Pages drawn with JavaScript come back as "check in browser": open those in the built-in browser during the round. When a page turns out to link to a hiring system, move the company to that system's list.

**What the round reads: everything not yet tracked.** Do not filter the sweep by a date window. A posting published the day before the window opened is missed for good (in December 2026 a 78 sat unread for ten days that way). Start every round with:

```
python3 -I scripts/untracked.py jobs/sweep-latest.json <mobius output> jobs/watchlist-latest.json
```

It drops every posting already in `pipeline.csv` (matched by link, or by company and title) or linked from the tracker, and labels the rest `ok`, `stale` (over 60 days), or `not-remote`. Read and score the `ok` rows; log the others as screen-outs. Because every posting seen gets a row, next week's list holds only what is new.

Every run also writes `jobs/snapshots/YYYY-MM-DD.json`: the matching postings and each board's status. After the second run, `scripts/hiring-signals.py` compares the last two snapshots and lists new, reposted, and closed postings per company, with how long each has been open; a board that did not answer is reported apart, so its postings are not taken for closed. Paste its section under the run's dated heading in the tracker. A repost, or a role open sixty days or more, is worth a line in the fit analysis: it changes the odds and the questions to ask. The same snapshots feed `scripts/pay-bands.py` and `scripts/gap-study.py`.

**Aggregator boards.** Built In (by metro), Wellfound, and the boards that white-label a shared index (several newsletter job boards do) cover companies on Workday, iCIMS, and other systems the sweep script does not call. Use them through web search or their own search pages.

**JobAiro (jobairo.com).** An aggregator of roughly 544,000 postings pulled from Greenhouse, Lever, Ashby, and other employer systems; each listing links to the employer's own application URL. Its terms forbid scraping or "systematically extract[ing] data" without written permission, and its robots.txt disallows `/api`. So do not script it, even though the site's own JSON endpoints answer. Use it the way a person would:
- Run a few searches in the built-in browser each round (title plus "remote," newest first).
- When a result comes from a company not yet in `scripts/sweep-boards.py`, read the board slug from the application URL (`job-boards.greenhouse.io/<slug>`, `jobs.ashbyhq.com/<slug>`, `jobs.lever.co/<slug>`, `apply.workable.com/<slug>`, `jobs.smartrecruiters.com/<slug>`, `<slug>.recruitee.com`, `ats.rippling.com/<slug>`) and add it to the right list. From then on the sweep reads that company directly from the employer's public feed, so JobAiro's value is finding companies, not supplying data.
- Score from the employer's posting, as with every aggregator.

Bulk access would need JobAiro's written permission; its support address is on its ApplyAssist page.

**MobiusEngine Jobs Data (jobs.mobiusengine.ai).** A paid API over about 5.5 million open postings read daily from employers' own career sites: Workday, iCIMS, SmartRecruiters, Recruitee, Workable, Google Careers, Greenhouse, Lever, Ashby, and about 30 other systems. This is the breadth the board sweep lacks.
- **Access:** only through Treg, a third-party CLI. Its installer adds a skill and possibly an MCP server to every coding agent on the machine. So Treg runs in a Docker sandbox (`scripts/treg-sandbox/`): plain CLI, telemetry off, no host files mounted. The candidate signs in and connects the key there; the key never goes in this repository.
- **Weekly run:** `python3 -I scripts/mobius-search.py <out.json>` (sandbox off). It searches for the `queries` in `jobs/target-roles.json`, US, remote, posted in the last 7 days, and marks companies already in the tracker.
- **Cost:** a weekly run of about 100 postings costs well under a cent at $0.016 per 1,000 jobs. New accounts start with a small free credit; adding funds is your decision.
- **Limits:** pay and "remote" fields are the provider's parse and are sometimes wrong (a posted range can come back as a single number). Titles match exact phrases. Descriptions are 300-character previews. Score from the employer's posting, as with every aggregator.
- **Terms:** personal use only, no publishing the data in bulk. Keep pulled output out of any public repository.

**Web search.** Five to ten queries built from the seed patterns: the common title plus the year, the title plus the primary technology, the company type plus the title plus "remote" (or the city), and so on.

**Feed every find back.** Whenever discovery, LinkedIn, MobiusEngine, or a friend turns up a company the sweep does not read, add it the same day: a board name, a Workday tenant for `workday-search.py`, or a watchlist line. Each run then narrows next week's gap instead of finding the same companies again.

**People.** Roles sent by friends and family get their own dated section in the tracker and the more generous packaging rule.

Whatever the source, read the employer's own posting before scoring. Aggregators lag, truncate, and sometimes carry a stale band.

## Questions to put to the candidate

When a score turns on something `Profile.md` does not settle, ask rather than guess, and ask about every open item at once:

- "The posting requires [X]. Have you done it, and where?"
- "This is hybrid in [city]. Is that on the table, and at what base?"
- "The posting asks for people management. Your profile says you mentored. Is that the whole story?"
- "The band tops at [N]. Is that acceptable for this role?"

Record the answers in `Profile.md` so the next evaluation does not ask again.

## Mistakes this method is designed to prevent

- Scoring from the posting's prose rather than its requirements.
- Letting a product's public description stand in for the candidate's role in it.
- Counting mentoring as management.
- Re-evaluating a posting the last sweep already rejected.
- Including a posting with a dead link or an expired window.
- Dropping a role for pay when the band reaches the candidate's preferred number.
- Excluding a role for location when the candidate has not been asked.

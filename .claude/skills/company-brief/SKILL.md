---
name: company-brief
description: Write a one-page brief on a target company before outreach or an interview: open roles and their trend from the sweep snapshots, funding, layoffs, leadership changes, and product news from dated public sources, the candidate's contacts there, the roles already scored, and questions worth asking. Use when the user says "brief me on X," "company brief for X," "what's going on at X," or before a network-leads run or an interview at a company. Writes network/brief-{company}.md. Every fact carries a source and a date; inferences are labeled.
---

# Company brief

A replacement for Premium's company insights. LinkedIn's version shows headcount trends and hires from its own data; this one uses the sweep snapshots, public sources, and the candidate's own network files. See `docs/Premium-Features-Plan.md`.

## Gather

1. **Roles and hiring trend.** Find the company's board slug in `scripts/sweep-boards.py` (or `workday-search.py` for Workday employers). Run `python3 -I scripts/hiring-signals.py --company {slug}` for the latest two snapshots. Also list every snapshot in `jobs/snapshots/` that holds the company and count its open roles in each (the snapshots hold only titles that match `jobs/target-roles.json`), to show the trend across more than two sweeps. If the company is not swept, open its careers page once and say the trend is not available.
2. **The roles already scored.** Search `jobs/Similar-Job-Postings.md` (and `jobs/pipeline.csv`, if kept) for the company: each role, its score, its status, and the gaps named.
3. **Public news,** from web search, limited to the last twelve months unless older history matters: funding rounds and investors, acquisitions, layoffs and their size, leadership changes, above all in the function the candidate would join, launches and pricing changes, and public statements of strategy. Prefer the company's own press releases, blog, and filings, then established news outlets. Record the link and the publication date of each.
4. **People.** Read `network/leads-{company}.md` if it exists. If it does not, and the user wants paths, run the `network-leads` skill; do not browse LinkedIn from this skill. Read `outreach/log.md` for anyone at the company already contacted.
5. **Pay.** If the company posts bands, run `python3 -I scripts/pay-bands.py --company {slug}` for its bands and `python3 -I scripts/pay-bands.py --level {level}` for the market at the same level, and quote both.

## Write

`network/brief-{company}.md`, about one page:

```markdown
# {Company}: brief, {date}

## In one paragraph
What the company sells, to whom, its stage, and the one development that matters most for the candidate's search.

## Open roles and trend
Table from the snapshots: date, open matching roles, new, reposted, closed. Then the roles themselves with score and status from the tracker.

## Recent news (dated, sourced)
- {date}: {fact} ({source link})

## People
Paths from network/leads-{company}.md, and anyone already contacted (date, channel, status).

## What it suggests (inferences, labeled)
- Inference: {e.g., "three reposts of the same Staff role since October suggest a hard-to-fill or changing brief"}

## Questions worth asking
Three or four, each tied to a fact above.
```

## Rules

- Facts and inferences are separated, and every fact has a link and a date. A fact with no source is left out.
- Product facts stay product facts. Nothing here describes the candidate's role in anything; that comes only from Profile.md.
- Do not name the company's customers or partners in anything that leaves the repository unless the user confirms they are public and approves (CLAUDE.md, Attribution Rules).
- The brief names real people and stays in `network/`, which is private. It is never copied to a public template.
- Refresh a brief older than a month before an interview; keep the old one's date in the file name if both are kept.

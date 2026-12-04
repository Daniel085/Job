---
name: posting-brief
description: For a posting that scored below the 75 bar (normally 60 to 74), write a short brief that decides whether a package is worth building anyway: the posting's words to mirror where the record backs them, the gaps to answer and how, the questions to ask, and a recommendation the user decides on. Use when the user says "posting brief for X," "is X worth applying to," "should I build a package for X," or asks about a near-miss in the below-threshold table. Writes jobs/briefs/{company-role}.md. Never changes the score.
---

# Posting brief

A partial replacement for Premium's applicant insights and job-post tips. LinkedIn compares you with other applicants using data only it has; this compares you with the posting's own stated bar, which is all the public record allows. See `docs/Premium-Features-Plan.md`.

## When

Roles scored 60 to 74, which sit below the package bar but close to it; roles shared by family or friends at 65 or above (CLAUDE.md, "Roles shared by family or friends"); and any role the user asks about. Above 75 the package itself does this work.

## Gather

1. Read `Profile.md` in full, and the posting from `jobs/descriptions/` or its link (save the description there if it is not saved yet).
2. Read the role's entry or below-threshold row in `jobs/Similar-Job-Postings.md`: the score and every point added or subtracted.
3. If the company is swept, run `python3 -I scripts/hiring-signals.py --company {slug}`: a repost or a role open for 60 days or more changes the odds.

## Write

`jobs/briefs/{company-role}.md`, under a page:

```markdown
# {Company}, {Role}: posting brief, {date}
Score: {n}/100 ({link to the tracker entry}). Posted {date}; band {band}; {location}.

## The bar, requirement by requirement
| Requirement (posting's words) | Required or preferred | Record | Evidence in Profile.md |
Each row: backed, thin, or absent. Quote the Profile.md line for backed and thin.

## Words to mirror
Posting terms Profile.md supports, with the exact line that backs each (docs/Writing-Style.md, "Use the posting's own words where the record backs them").

## Gaps and how to answer them
For each thin or absent requirement: the plain answer the letter's gap paragraph would give, and whether the resume-interview skill might find evidence not yet in Profile.md.

## Questions to ask
Two or three questions that would settle whether the gaps matter (the leveling, the team, what "required" means in practice).

## Recommendation
Build a package, ask a contact first, or pass, with the one reason that decides it. The decision is the user's.
```

Add one line under the role in the tracker pointing to the brief: "Posting brief: jobs/briefs/{company-role}.md ({date})."

## Rules

- The score does not change because of the brief. If the brief shows the score was wrong (a requirement misread, evidence missed), say so and offer to re-score with the method in `docs/AI-Assistant-Job-Search.md`.
- Every "backed" row quotes Profile.md. A requirement the record does not back is not made to look backed by mirroring its words.
- Inferences about the employer (a repost suggests a hard-to-fill role) are labeled as inferences.

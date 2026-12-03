# LinkedIn Premium features in this repository: plan

LinkedIn Premium Career lists about twenty features. This page sorts them into three groups: what this repository already covers, what you can build from public data, and what only LinkedIn can provide. It ends with a build order. Nothing in the second group is built yet; treat it as a plan, and build a phase only when you decide you want it.

## The Premium Career features, sorted

### Already covered here

| Premium feature | What this repository already has |
|---|---|
| Top applicant jobs, AI job match | Fit scores from `Profile.md`, the 75 bar, board sweeps (`sweep-boards.py`, `workday-search.py`, `mobius-search.py`), and the standing LinkedIn searches in `templates/seed-jobs-template.md` |
| AI-powered job insights (tips on a posting) | Fit analyses with named gaps; tailored packages; `form-questions.py` drafts form answers |
| Profile writing assistance | A side-by-side rewrite of your LinkedIn profile, old and new, every line traced to `Profile.md` (a manual process; not yet a skill) |
| Refine your messages | Drafts in your voice, checked by `lint-style.sh` and `lint-claims.sh`; nothing is sent without your approval |
| Network introductions, who's hiring | The `network-leads` skill; `contact-companies.py` across your connections export |
| AI coaching (partial) | The `resume-interview` skill turns past roles into confirmed claims; there is no mock-interview practice yet |

### Can be built from public data

| Premium feature | Replacement | Data source |
|---|---|---|
| Actively hiring filter | Hiring signals: new, reposted, and closed postings per company between sweeps | Dated snapshots of sweep output |
| Company insights | A one-page company brief: open roles and their trend, funding, layoffs, leadership changes, product news, and your contacts there | Board snapshots, web search, `contact-companies.py` output |
| Salary insights | Pay bands by title, level, remote rule, and domain, with percentiles | Posted bands in the tracker (and `jobs/pipeline.csv`, if you keep one) and sweep output |
| Career insights | A funnel and market view: response rate by source, referral, and score; time to rejection; which skills and titles recur in postings | The tracker, `outreach/log.md`, sweep text |
| AI coaching, interview prep | A mock-interview skill: role-plays the recruiter screen or the hiring-manager round for one posting, draws on the stories in `Profile.md`, scores answers, and logs what to fix | `Profile.md`, the posting, the package |
| Applicant insights (partial) | How you compare with the posting's stated bar, plus a seniority and keyword check. Other applicants' data is not available outside LinkedIn | The posting |
| LinkedIn Learning (partial) | A short study list for the gaps that keep costing points in your fit scores, from free sources | Gap lines across scored postings |

### Not replicable

Who viewed your profile, InMail, open profile, private browsing, unlimited people browsing, the Premium badge, the away message, the top-choice flag on an application, and exclusive conversations. All of these are LinkedIn's own data or LinkedIn's own messaging. The closest substitutes are warm introductions through `network-leads` and email where you already have an address.

Collecting LinkedIn data automatically is against LinkedIn's terms. This repository keeps reading LinkedIn as a person would, one page at a time, in a browser you are signed in to (`docs/LinkedIn-Workflow.md`).

## Build order

### Phase 1: data features

1. **Sweep snapshots.** `sweep-boards.py` writes `jobs/snapshots/YYYY-MM-DD.json` on each run. A new `scripts/hiring-signals.py` compares the last two snapshots and reports new, reposted, and closed postings per company, and how long each has been open. Output: a dated section in the tracker and a CSV.
2. **Pay bands.** `scripts/pay-bands.py` reads the tracker and the latest snapshot and reports bands by level (Senior, Staff, Principal, Director), remote rule, and the industry slices you sweep, with medians and quartiles. It feeds negotiation prep and the compensation numbers in `Profile.md`.
3. **Funnel view.** Charts of applications, screens, and rejections by source, referral, and score band, and days from applying to an answer.

### Phase 2: coaching and briefs

4. **`interview-coach` skill.** A mock interview for one package: recruiter screen, hiring manager, or product sense. One question at a time; answers checked against the claims in `Profile.md` (no invented numbers); feedback on length, structure, and the result line. Notes saved to `interviews/`.
5. **`company-brief` skill.** One page per target company before outreach or an interview, combining the hiring signals, web research, and your network there.
6. **Posting brief.** For roles scored 60 to 74, a short list: the posting's words to mirror, the gaps to answer, and the questions to ask. It decides whether a package below the bar is worth building.

### Phase 3: upkeep

7. **Profile check.** A quarterly comparison of your live LinkedIn profile with `Profile.md`, written down as a skill.
8. **Gap study list.** Updated monthly from the gap lines in new fit analyses.

## Deciding whether to keep Premium

If you pay for Premium, decide before your renewal date what you would lose by canceling. The parts that cannot be rebuilt are InMail, profile viewers, and the applicant-comparison data. If the phases you want are built and your InMail credits are used or not needed, canceling costs little. Keep it for another month when an active referral chase depends on InMail.

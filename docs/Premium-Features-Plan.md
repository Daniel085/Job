# LinkedIn Premium features in this repository

LinkedIn Premium Career lists about twenty features. This page sorts them into three groups: what the repository already covered, what it now rebuilds from public data, and what only LinkedIn can provide. The second group was built in the order below; each item names the script or skill and how to run it.

## The Premium Career features, sorted

### Already covered here

| Premium feature | What this repository already has |
|---|---|
| Top applicant jobs, AI job match | Fit scores from `Profile.md`, the 75 bar, board sweeps (`sweep-boards.py`, `workday-search.py`, `mobius-search.py`), and the standing LinkedIn searches in `templates/seed-jobs-template.md` |
| AI-powered job insights (tips on a posting) | Fit analyses with named gaps; tailored packages; `form-questions.py` drafts form answers |
| Refine your messages | Drafts in your voice, checked by `lint-style.sh` and `lint-claims.sh`; nothing is sent without your approval |
| Network introductions, who's hiring | The `network-leads` skill; `contact-companies.py` across your connections export |

### Rebuilt from public data

| Premium feature | Replacement | Data source |
|---|---|---|
| Actively hiring filter | `hiring-signals.py`: new, reposted, and closed postings per company between sweeps, with days open | The dated snapshots `sweep-boards.py` writes |
| Company insights | `company-brief` skill: open roles and their trend, funding, layoffs, leadership changes, product news, your contacts there, questions to ask | Snapshots, web search with dated sources, `network/` files |
| Salary insights | `pay-bands.py`: bands by level, remote rule, and slice, with quartiles, and where a number of yours sits | Posted bands in `jobs/pipeline.csv`, the newest snapshot, or the tracker |
| Career insights | `funnel.py`: answer and screen rates by source, referral, score band, and level; days to an answer; outreach reply rates; an HTML report | `jobs/pipeline.csv`, `jobs/outreach.csv` |
| AI coaching, interview prep | `interview-coach` skill: a recruiter screen, hiring-manager round, or the skills round your field uses, for one package, each answer checked against `Profile.md` | `Profile.md`, the posting, the package |
| Applicant insights (partial) | `posting-brief` skill: how you compare with the posting's stated bar, requirement by requirement, for roles scored 60 to 74. Other applicants' data is not available outside LinkedIn | The posting, `Profile.md` |
| Profile writing assistance | `profile-check` skill: your live profile side by side with `Profile.md`, every proposed line traced to the record | The live profile, read one page at a time |
| LinkedIn Learning (partial) | `gap-study.py` and a monthly `jobs/gap-study.md`: the gaps that keep costing points, how often postings ask for them, and free sources | Gap lines across fit analyses, the newest snapshot |

### Not replicable

Who viewed your profile, InMail, open profile, private browsing, unlimited people browsing, the Premium badge, the away message, the top-choice flag on an application, and exclusive conversations. All of these are LinkedIn's own data or LinkedIn's own messaging. The closest substitutes are warm introductions through `network-leads` and email where you already have an address.

Collecting LinkedIn data automatically is against LinkedIn's terms. This repository keeps reading LinkedIn as a person would, one page at a time, in a browser you are signed in to (`docs/LinkedIn-Workflow.md`).

## How to use them

Each script runs from the repository root with `python3 -I` and needs no installs. The four insight scripts read files only; the searches (`sweep-boards.py`, `workday-search.py`, `contact-companies.py`, `mobius-search.py`, `careers-watch.py`, `check-boards.py`) use the network. Try every one on the fictional data first; the commands are in `examples/README.md`.

When each of these is due is kept in `cadence.json` and reported at the start of every session; see `docs/Running-It.md`. This section explains what each step is for.

### With every sweep (weekly; `scripts/weekly-sweep.sh` runs the scripts in steps 1 and 2 on its own)

1. `python3 -I scripts/sweep-boards.py out.json` writes `jobs/snapshots/YYYY-MM-DD.json` as well as `out.json`. It looks for the titles in `jobs/target-roles.json`. One-off runs with another preset or title filter go to a subfolder (`jobs/snapshots/gtm/`, `jobs/snapshots/custom/`), and `hiring-signals.py` refuses to compare snapshots made with different filters, so the first sweep after you change your target roles has nothing to compare with. Keep the snapshots in your private copy; they are the history.
2. `python3 -I scripts/hiring-signals.py` compares the last two snapshots. Paste its section under the sweep's dated heading in the tracker. Use `--company slug` for one company and `--csv` for a spreadsheet.
3. Note reposts and roles open sixty days or more in the fit analyses of the roles concerned.

Hiring signals see only what the sweep sees: the boards in the slug lists and the titles the filter keeps. A company on Workday or iCIMS shows no trend unless you check its careers page.

### When pay comes up

`python3 -I scripts/pay-bands.py --level Staff --remote remote --figure 210000` shows the bands for the roles you target and where a figure sits against their tops. Name slices that match your search (`--slice api="api|platform|developer"`). Bands are base pay as posted; a posting with several location tiers counts at its first tier. The number you give a recruiter is yours; the script shows the market.

### Monthly

- `python3 -I scripts/funnel.py --html jobs/funnel.html` for the funnel, if you keep `jobs/pipeline.csv` and `jobs/outreach.csv` (start both from the headers in `templates/`). Set each role's stage to the furthest point reached and `outcome_date` to the first answer. With fewer than ten applications in a group, read the counts, not the rates.
- `python3 -I scripts/gap-study.py` ranks the gaps in your fit analyses. Ask Claude to turn the top three or four into `jobs/gap-study.md`: what each gap is, a few free sources, and what study can and cannot change (reading about a domain is not experience in it; the letter still names the gap plainly).

### Per company or posting

- **Before outreach or an interview:** "Brief me on {company}" runs `company-brief` and writes `network/brief-{company}.md`.
- **For a near-miss role:** "Is {role} at {company} worth applying to?" runs `posting-brief` and writes `jobs/briefs/{company-role}.md` with a recommendation you decide on.
- **Before an interview:** "Mock interview for {package}, hiring manager round" runs `interview-coach`. Notes go to `interviews/`; nothing in them reaches `Profile.md` without your confirmation.

### Quarterly

"Check my LinkedIn profile" runs `profile-check` in the desktop app's browser and writes `jobs/profile-check-{date}.md`. It never edits LinkedIn.

## Tests

`python3 -I -m unittest discover -s scripts/tests` tests these scripts against the fictional data in `examples/jobs/`, along with the target roles, the coverage scripts, the schedule, the resume checks, and the claims review's gate. It touches no network.

## Deciding whether to keep Premium

If you pay for Premium, decide before your renewal date what you would lose by canceling. The parts that cannot be rebuilt are InMail, profile viewers, and the applicant-comparison data. If your InMail credits are used or not needed, canceling costs little. Keep it for another month when an active referral chase depends on InMail.

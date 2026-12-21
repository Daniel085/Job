# A job search you run with Claude Code

This repository runs a professional job search end to end with Claude Code, in whatever field you work in: finding roles, scoring them, tailoring a resume and cover letter for each one, checking every claim before anything leaves the building, filling application forms, and keeping track of who you have talked to. It is not an app. It is a folder structure, a set of rules Claude reads before it works (`CLAUDE.md`), a handful of small scripts, and a set of skills for the jobs that need a browser.

It was built for one real search, a senior product manager's, and used daily through it. What is specific to you lives in two files: `Profile.md` says who you are, and `jobs/target-roles.json` says which titles to look for. The design choices below come from what went wrong along the way, and the most important one is this: **nothing about you goes into an application unless it traces to one document you have approved.** The most common failure in AI-written application material is attribution, where the model reads a product's public documentation and writes as if you built the product. The same slip happens in any field, when a company's result becomes yours. Most of the machinery here exists to stop that.

This repository is the public template. Your search lives in your own **private** copy, made with **Use this template** on GitHub; your profile, tracker, packages, and outreach never come back here. Everything in `examples/` describes six fictional candidates: a product manager, an accountant, and four veterans (Army supply, Marine Corps infantry, Navy IT, Air Force aircraft maintenance) moving into civilian work. Veterans and service members in transition can start from their service records instead of a resume; see [`docs/Military-Transition.md`](docs/Military-Transition.md).

---

## Contents

- [What it does](#what-it-does)
- [Start here](#start-here)
- [How it works](#how-it-works)
- [What you need](#what-you-need)
- [Getting started](#getting-started)
- [A week of running it](#a-week-of-running-it)
- [The pieces in detail](#the-pieces-in-detail)
- [The rules that keep claims honest](#the-rules-that-keep-claims-honest)
- [Command reference](#command-reference)
- [Repository layout](#repository-layout)
- [Privacy and safety](#privacy-and-safety)
- [Troubleshooting](#troubleshooting)
- [What running it taught us](#what-running-it-taught-us)
- [Contributing](#contributing)
- [License](#license)

---

## What it does

**Knows who you are, accurately**
- Builds `Profile.md` from your resume and LinkedIn text, then interviews you until it is right. Every later fit score, resume, letter, and message draws only on this file.
- Records exact approved wording, the verbs you are entitled to, and the things you have explicitly not done, so tailoring cannot drift.
- Interviews you like a good headhunter (the `resume-interview` skill) to turn past roles into measured evidence: what changed, how you knew, what was yours.

**Finds roles**
- Looks for the titles you set once in `jobs/target-roles.json`. Every search script reads that file, and none of them assumes a role: with no file, they stop and say so.
- Sweeps company job boards directly through the public APIs of seven hiring systems: Greenhouse, Ashby, Lever, Workable, SmartRecruiters, Recruitee, and Rippling. The default list names about 320 companies, mostly software companies; about 190 of them answered in December 2026.
- Checks a short watchlist of careers pages that no board API covers, and searches large employers' Workday sites by title.
- Optionally pulls a weekly feed of postings from Workday, iCIMS, and about 30 other systems through MobiusEngine Jobs Data, run in a Docker sandbox.
- Reads LinkedIn's saved jobs and standing searches, the a16z speedrun list, and aggregator boards like JobAiro.
- Takes roles shared by friends and family on a more generous bar.

**Decides what is worth your time**
- Scores every posting from 0 to 100 against your profile, with written strengths and gaps.
- Keeps every role it evaluated, including the rejected ones and why, so nothing is scored twice.
- Rebuilds most of LinkedIn Premium's job-search features from public data: hiring signals between sweeps, pay bands from posted ranges, your own funnel and reply rates, company and posting briefs, mock interviews, a profile check, and a study list for recurring gaps (`docs/Premium-Features-Plan.md`).

**Builds the application**
- Writes a two-page resume and a one-page cover letter tailored to each posting, plus a checklist with the form fields filled in and the decisions you need to make.
- Lists every inferred or newly worded claim, and refuses to render PDFs until you have approved or edited each one in a local review page that shows the claim highlighted in the document.
- Lints every document for phrases you have corrected before and for wording that reads as machine-written, and lists what resume scanners would flag.

**Helps you apply**
- Reads a Greenhouse form's questions before you open it and drafts the answers.
- Fills the common fields of Greenhouse, Ashby, Lever, and Workday applications in the Claude desktop app's browser, stops before every page advances, and never touches disclosures, uploads, consents, or Submit.

**Works your network**
- Maps who you know at a target company and the best path to the hiring manager.
- Drafts short outreach messages for your approval, sends only the exact text you approve, and logs every message and reply.
- Reviews your email and LinkedIn messages for anything that needs an answer.

---

## Start here

| If you want to | Read |
|---|---|
| Understand the system in ten minutes | This README, sections 1 to 4 |
| Set up your own search | [`setup/GETTING-STARTED.md`](setup/GETTING-STARTED.md) |
| Know what to say to Claude | [`docs/Claude-User-Guide.md`](docs/Claude-User-Guide.md) |
| Understand scoring and where postings come from | [`docs/AI-Assistant-Job-Search.md`](docs/AI-Assistant-Job-Search.md) |
| Use LinkedIn without getting your account restricted | [`docs/LinkedIn-Workflow.md`](docs/LinkedIn-Workflow.md) |
| Find referral paths | [`docs/Network-Lead-Research.md`](docs/Network-Lead-Research.md) |
| Understand form filling and the autofill tools we rejected | [`docs/Form-Fill-Design.md`](docs/Form-Fill-Design.md) |
| Make drafts sound like you | [`docs/Writing-Style.md`](docs/Writing-Style.md) |
| Decide what LinkedIn Premium is worth to you | [`docs/Premium-Features-Plan.md`](docs/Premium-Features-Plan.md) |
| See the rules Claude follows | [`CLAUDE.md`](CLAUDE.md) |
| Know what runs on its own and what is due when | [`docs/Running-It.md`](docs/Running-It.md) |
| Start from military service records instead of a resume | [`docs/Military-Transition.md`](docs/Military-Transition.md) |
| See complete packages for six fictional candidates | [`examples/`](examples/) |

---

## How it works

```
                          +---------------------------+
                          |        Profile.md         |   the only source of facts about you
                          |  approved wording, verbs, |   (grows as interviews and claim
                          |  ruled-out claims         |    reviews confirm new evidence)
                          +-------------+-------------+
                                        |
    sources                             v
  +----------------+        +-----------------------+        +-------------------------+
  | board sweep,   |        |   score 0-100         |        | jobs/Similar-Job-       |
  | watchlist,     +------->|   strengths and gaps  +------->|   Postings.md (tracker) |
  | LinkedIn, aggr.|        |   75 = the bar        |        |                         |
  | friends, family|        +-----------------------+        +------------+------------+
  +----------------+                                                      |
                                                       you choose a role  |
                                                                          v
  +-------------------------+     +-------------------------+     +------------------------+
  | applications/<role>/    |     | claims review page      |     | PDFs (2-page resume,   |
  |  resume, letter,        +---->| approve / edit / reject +---->|  1-page letter),       |
  |  checklist, claims.json |     | each claim in context   |     |  page counts checked   |
  +-------------------------+     +-------------------------+     +-----------+------------+
                                                                              |
           +-------------------------------+--------------------------------+
           v                               v                                v
  +------------------+          +---------------------+          +---------------------+
  | form pre-flight  |          | form filling skills |          | network leads and   |
  | (questions and   |          | (stop before every  |          | outreach drafts     |
  |  draft answers)  |          |  page; you submit)  |          | (you approve text)  |
  +------------------+          +---------------------+          +----------+----------+
                                                                            |
                                                                            v
                                                              +-----------------------+
                                                              | outreach/log.md       |
                                                              | inbox and LinkedIn    |
                                                              | follow-up reviews     |
                                                              +-----------------------+
```

The loop closes back to the top. When a package's claims are approved, the new wording goes into `Profile.md` (with your OK), so the next package starts from a better record. When an interview uncovers a number, it becomes a confirmed claim card and then a profile line. When a claim is corrected, a pattern goes into the linter so the old phrasing cannot come back.

Three principles run through everything:

1. **One source of truth.** A claim about your role must trace to `Profile.md`. If it is not there, it is drafted, marked, and listed for you to confirm.
2. **You approve anything that leaves.** Claude drafts messages, fills forms, and builds documents. You approve the final text of every message, decide every claim, and press every Submit.
3. **Read from the source.** Aggregators find roles; scores and pay come from the employer's own posting.

---

## What you need

### Included in this repository

| Piece | What it gives you |
|---|---|
| `CLAUDE.md` | The rules: scoring, attribution, writing style, outreach, privacy |
| `templates/` and `examples/` | Profile, target-roles, resume, letter, and seed-job templates, and six complete fictional packages |
| `scripts/` | Board sweep and the other searches, the list of postings not yet tracked, hiring signals, pay bands, funnel, gap study, the schedule reminder, PDF rendering, linters and resume checks, form pre-flight, LinkedIn reconciliation, the claims review page |
| `.claude/skills/` | Nine skills for browser, interview, and research work (listed below) |
| `docs/` | Method and workflow guides |

### What you supply

| Requirement | Needed for | Notes |
|---|---|---|
| **Claude Code** | Everything | The **desktop app** is recommended: its built-in browser runs the LinkedIn, network, and form-filling skills, and you sign in there once. The terminal and web versions handle everything else. |
| **Python 3** | All scripts | The macOS system Python (3.9) is enough. No packages to install; scripts fall back to the standard library. |
| **Google Chrome or Chromium** | PDFs and the review page's Render button | Set `CHROME=/path/to/chrome` if it is not in the usual place. No pandoc, no poppler. |
| **Your resume and LinkedIn text** | Building `Profile.md` | PDF or HTML resume; the LinkedIn text copied from your profile page. |
| **Two or three seed postings** | The first discovery pass | Roles that represent what you want. |
| A LinkedIn account | LinkedIn skills, outreach | Signed in once in the desktop app's browser. |
| Docker (optional) | MobiusEngine feed | Runs the Treg CLI in a sandbox. Colima works on macOS. |
| A MobiusEngine Jobs key (optional) | MobiusEngine feed | Free credit covers about ten weekly pulls; you add funds only if you choose. |
| Gmail connector (optional) | Inbox reviews | Connected in Claude; read-only use unless you approve a send. |

---

## Getting started

### Path 1: See it work in two minutes

Run the claims review page against the six fictional example packages:

```bash
python3 -I scripts/claims-review/server.py 8765 examples/applications
```

Open http://127.0.0.1:8765. Pick a package and you will see its resume and letter with each claim highlighted. Approve, edit, or reject the claims with A, E, and R, decide the resume checks above the preview, and press Render PDFs. Your decisions are written into the example files; `git checkout examples` puts them back. Nothing in `examples/` is real.

### Path 2: Set up your own search (about an hour)

1. On GitHub, choose **Use this template** on this repository, and make the new repository **private**.
2. Clone it and put your inputs in `setup/inputs/` (the folder is git-ignored):
   ```
   setup/inputs/resume.pdf            or resume.html
   setup/inputs/linkedin-profile.txt
   setup/inputs/additional-info.txt   optional
   ```
3. Open the folder in Claude Code and say:
   > Help me set up this job search repository. I've placed my resume and LinkedIn profile in setup/inputs/.
4. Claude drafts `Profile.md`, asks about the titles you want, pay, location, priorities, seniority, and whether you have formally managed people, and shows you the draft. Correct it until it is right.
5. Give it your seed postings. It shows you the pattern it found and the titles it will search for, and on your yes saves them to `jobs/target-roles.json` and searches.
6. Pick a role and say "Build the [Company] [Role] package."

[`setup/GETTING-STARTED.md`](setup/GETTING-STARTED.md) has every step with the exact prompts and timings.

### Path 3: The full desktop setup

After Path 2, in the Claude desktop app:

1. **Sign in to LinkedIn** in the app's browser pane once. The skills reuse the session and never sign in for you.
2. **Connect Gmail** if you want inbox reviews.
3. **Create `applications/application-profile.json`** from `templates/application-profile-template.json`: contact details, work history with LinkedIn's month dates, and standard answers. Every form-filling skill reads it.
4. **Optional: the MobiusEngine feed.** Build the sandbox, sign in to Treg, and connect your key inside it:
   ```bash
   docker build -t treg-sandbox:0.30.0 scripts/treg-sandbox
   ```
   ```bash
   docker run --rm -it --name treg-sandbox -v treg-sandbox-home:/home/treg treg-sandbox:0.30.0 bash
   ```
   Inside the container, run `treg login`, then `treg connections connect --provider mobiusengine-jobs` and paste the key when asked. The key never touches the repository. The weekly reminder for this feed is off until you add `{"id": "mobius-search", "enabled": true}` to `cadence.local.json` (`docs/Running-It.md`).

### Already running an older copy?

Copies made before December 2026 looked for product-management titles unless told otherwise. After you bring in the current scripts, create `jobs/target-roles.json` before the next sweep. A product search needs one line, `{"preset": "pm"}`, which keeps the same titles, so your snapshot history still compares. Until the file exists the weekly sweep stops and logs a failure, and each session's reminder says the file is missing.

---

## A week of running it

You do not have to remember a schedule. Every Claude session starts by checking `cadence.json` against the files your work leaves behind and says what is due; the board sweep can run on its own each Monday. The full guide, including how to change the schedule, is `docs/Running-It.md`.

| When | Say or run | What happens |
|---|---|---|
| Monday, on its own | `python3 -I scripts/schedule.py install board-sweep` once | The board sweep runs unattended and saves a dated snapshot and the week's hiring signals |
| Monday | "Run this week's round" | The sweep's finds, LinkedIn, and other sources scored and recorded |
| Monday | "Review email and LinkedIn for follow-ups" | A list of what needs an answer, with drafts; nothing sent until you approve the text |
| Every two weeks | "Check LinkedIn" | LinkedIn's tracker and standing searches, in the desktop app's browser |
| Every three weeks | "Run the discovery search again" | Web searches from the seed patterns, for employers the board lists do not know |
| Monthly | "Run the gap study", `scripts/funnel.py`, "Interview me about [role]" | What keeps costing points, which sources get answers, new evidence for the profile |
| Quarterly | "Check my LinkedIn profile" | The live profile against `Profile.md` |
| As needed | "Build the [Company] [Role] package", "Open the claims review", "Who do I know at [Company]?", "Fill the application", "Submitted [Company]" | Packages, claims decided and PDFs rendered, lead maps, forms up to Submit, and the tracker kept current |

`python3 -I scripts/due.py` shows every task with its last run and next due date.

---

## The pieces in detail

### Profile.md

The single source of truth. Beyond the usual sections (roles, achievements, skills, education, pay, location), it holds three things that make tailoring safe:

- **Approved wording**, quoted, with the date you approved it. Tailoring reuses it instead of paraphrasing.
- **Verb tiers** for each piece of work: built or designed (yours alone), helped guide (shared), documented or presented (exposed).
- **Ruled-out claims**: things you have explicitly not done, so a later draft cannot quietly add them.

Claude changes `Profile.md` only after showing you the exact edit and getting a yes.

### Target roles

`jobs/target-roles.json` holds the titles every search looks for. Claude writes it during setup; say "set my target roles" to change it. The fields:

| Field | What it holds |
|---|---|
| `titles` | Titles to keep. Plain words work (`"senior accountant"`); regular expressions do too |
| `exclude` | Titles to drop, such as `"intern"` |
| `seniority` | Optional. An extra match required where whole career sites are read: your contacts' companies and Workday |
| `queries` | What to type into a search box, for Workday and MobiusEngine |
| `preset` | Optional. A built-in set to start from: `pm` (product management) or `gtm` (sales, revenue, growth, and partnerships leadership) |

For a one-off search in another direction, pass `--titles` or `--preset` to a script instead; those runs keep their snapshots in a separate folder. If you change direction for good, also edit the company lists in `scripts/sweep-boards.py`. They lean toward software companies, so a search in healthcare, education, or manufacturing will depend more on Workday, LinkedIn, and your own additions.

### Discovery sources

| Source | How it is read | Covers | Script or skill |
|---|---|---|---|
| Company boards | Public JSON APIs | The companies listed in the script, on Greenhouse, Ashby, Lever, Workable, SmartRecruiters, Recruitee, and Rippling | `scripts/sweep-boards.py` |
| Watched careers pages | The page's own HTML | 10 to 20 companies with no board API, listed in `jobs/watchlist.txt` | `scripts/careers-watch.py` |
| Workday career sites | Each site's own search | Large employers you name | `scripts/workday-search.py` |
| Your contacts' companies | LinkedIn's connections export, then public board APIs | Greenhouse, Ashby, and Lever boards at companies where you know someone | `scripts/contact-companies.py` |
| MobiusEngine Jobs Data | Paid API through Treg, in Docker | Workday, iCIMS, SmartRecruiters, Recruitee, and about 30 more | `scripts/mobius-search.py` |
| a16z speedrun | Its public job list | Portfolio startups | read through a fetch tool |
| LinkedIn | Your saved jobs and standing searches, read in the browser | Anything posted there | `linkedin-search` skill |
| JobAiro | Browser search only (its terms forbid scraping) | About 540,000 ATS postings | by hand; new companies go into the sweep list |
| Friends and family | You paste the link | Anything | scored on a more open bar |

Every source finds roles; the score and pay always come from the employer's own posting. When an aggregator surfaces a company the sweep does not know, its board slug goes into `sweep-boards.py`, and from then on that company is read directly. `scripts/untracked.py` then lists every posting the sources found that the tracker does not have yet, and that list is what the weekly round reads. `scripts/check-boards.py` finds companies whose boards have moved.

### Scoring and the tracker

Each posting is scored from zero up: direct technology experience, years beyond the requirement, domain match, similar companies, and relevant leadership add points; missing required skills, too few years, an industry mismatch, and location constraints subtract. "Technology" means the tools, methods, and credentials of your field. **75 is the bar** for a full entry and a package. Pay is judged against two numbers you set (acceptable and preferred base). Roles shared by friends or family are packaged at 65 or above if you accept the location.

`jobs/Similar-Job-Postings.md` keeps:
- a dated status block at the top: what is submitted, prepared, waiting on you;
- a full entry for every role at the bar, with requirements and a fit analysis in "Strength, category" and "Gap, category" form;
- a below-threshold table for every role that fell short, with the score and the reason.

### Application packages

One folder per role in `applications/<company-role>/`:

| File | What it is |
|---|---|
| `resume-<role>.html` | Two pages, built from `applications/generic/resume-designed.html`, summary and bullets reordered and reworded for the posting |
| `cover-letter-<role>.md` | One page: the posting's need and your matching record, a second experience, how you work, what you have not done, and a plain closing |
| `application-checklist.md` | Posting facts, form fields pre-filled, decisions to make, the approved reason-for-leaving wording, and the claims list |
| `claims.json` | Every inferred, combined, or newly worded claim, with the exact text and file of every place it appears |
| `form-answers.md` | Optional: the form's questions and drafted answers |
| `<Name>-Resume-<Role>.pdf`, `<Name>-Cover-Letter-<Role>.pdf` | Rendered only after every claim and resume check is decided |

Closed roles' folders are deleted, not archived; they stay in git history and regenerate from the profile in minutes.

### The claims review page

`scripts/claims-review/` is a local web page (Python standard library, port 8765, localhost only) that shows each package's claims next to the resume and letter, with the claim highlighted where it appears.

| Key | Action |
|---|---|
| J / K | Next / previous claim |
| A | Approve |
| E | Edit (the edit is written into the source file, so what you approve is what renders) |
| R | Reject (render stays blocked until the text is removed) |
| U | Back to pending |
| Cmd+Enter | Save an edit |

Render produces both PDFs with Chrome and checks the page counts. It is refused while any claim is pending, or rejected with its text still in a document.

Above the preview, a Resume checks panel lists what `scripts/resume-checks.py` finds in the resume (no location, first person, long paragraphs, repeated verbs, bullets without a number, parser risks, posting terms the resume never uses). Render also waits until each finding is decided: fix it in the resume and it disappears, press Keep as is, or, for a finding only you can answer (bullets without a number, posting terms), press Interview me: the finding counts as decided, the page gives a prompt to paste into Claude Code to start the resume interview, and what you confirm reaches later packages through `Profile.md`. A decided finding that changes after an edit has to be decided again.

### Rendering and linting

- `scripts/build-resume.sh in.html out.pdf` fails unless the resume is exactly two pages.
- `scripts/build-letter.sh in.md out.pdf` fails unless the letter is one page.
- Both call `scripts/render.py`, the same renderer as the review page. On macOS it stages files in a temp folder so Chrome can read them.
- `scripts/lint-claims.sh [files]` greps for every phrase that has been corrected once and exits 1 on a hit. Add a pattern every time you correct a phrase.
- `scripts/lint-style.sh [files]` does the same for phrasing that reads as machine-written (`docs/Writing-Style.md`).
- `scripts/resume-checks.py <resume.html>` lists what resume scanners flag; the review page runs it for you.

### Skills

Skills are instruction sets Claude loads when a task calls for them. The browser skills run in the Claude desktop app.

| Skill | Say | What it does | Never does |
|---|---|---|---|
| `linkedin-search` | "Check LinkedIn" | Pulls saved jobs and standing searches, finds each on the employer's board, scores, records | Scrape in bulk |
| `network-leads` | "Who do I know at X?" | Maps referral and intro paths, ranks them, drafts outreach in `network/leads-<company>.md` | Send anything |
| `resume-interview` | "Interview me about X" | One question at a time, turns a role or a posting's gaps into claim cards | Suggest a number or a stronger verb |
| `ats-apply` | "Fill the application" | Fills Greenhouse, Ashby, and Lever forms from your profile and approved answers | Upload, answer disclosures, consent, or submit |
| `workday-apply` | "Fill out Workday" | Fills Workday page by page, stopping before each Save and Continue | Sign in, upload, answer disclosures, or submit |
| `interview-coach` | "Mock interview for X" | Recruiter screen, hiring manager, or the skills round your field uses, one question at a time, each answer checked against `Profile.md` | Write your answer or supply a number |
| `company-brief` | "Brief me on X" | One page: open roles and trend, dated news, your contacts, questions to ask, in `network/brief-<company>.md` | State a fact without a source and date |
| `posting-brief` | "Is X worth applying to?" | For a role scored 60 to 74: the bar requirement by requirement, words to mirror, gaps, and a recommendation | Change the score |
| `profile-check` | "Check my LinkedIn profile" | Your live profile side by side with `Profile.md`: stale, unsupported, missing | Edit LinkedIn |

### Form filling

1. **Pre-flight.** `python3 -I scripts/form-questions.py <greenhouse-url> applications/<pkg>` reads the form through Greenhouse's public API and writes `form-answers.md`. Each question gets an owner: `PROFILE` (answered from your profile), `DRAFT` (free text that goes through claims review), or the candidate (uploads, consents, export-control questions, anything company-specific).
2. **Fill.** The `ats-apply` or `workday-apply` skill fills from approved answers only, refuses protected fields, and stops for your review.
3. **Submit.** You read the page and press Submit yourself.

Before filling, the skill checks the posting for an AI-use policy and stops if the employer forbids assisted filling. `docs/Form-Fill-Design.md` explains why third-party autofill extensions were assessed and not adopted.

### Network and outreach

- `network/leads-<company>.md`: ranked paths to a hiring manager, with facts kept apart from inferences.
- `outreach/log.md`: every message sent, with date, person, channel, summary, status, and next step. Append only.

The outreach rules in `CLAUDE.md` are strict: show the full draft, send only the exact approved text, keep claims exact ("we overlapped at Acme," not "we worked together"), one concrete hook and one ask, and never navigate a browser tab that holds an unsent draft.

### Interviews

`interviews/<role>-<date>.md` holds a resume interview's transcript, claim cards, and open threads. Each card records what happened, your role with its verb tier, the result (exact, approximate, or not measured), who could confirm it, and how it may be said in public. Confirmed cards go into `Profile.md` with your OK.

---

## The rules that keep claims honest

From `CLAUDE.md`, in short:

1. A claim about your role must trace to `Profile.md`. Otherwise it is drafted, marked, and listed for you to confirm.
2. Use the weakest verb the evidence supports. When unsure, go one tier down.
3. Never upgrade a verb while tailoring.
4. Public product facts stay product facts. "The platform applies consent in the network" is fine; "I designed consent in the network" is not, unless the profile says so.
5. Every new material ends with a numbered claims list, mirrored in `claims.json`, and no PDF is rendered until each claim is decided.
6. Run the linter before sending or committing.
7. Inherited text is not verified text. When a line is challenged, fix it everywhere it appears.

There is also a pass for phrasing that reads as machine-written: "the shape of," contrasts of the form "it's not X, it's Y," rhetorical triplets, and closing lines that restate the posting back at the company.

---

## Command reference

Run scripts from the repository root. Scripts that use Chrome, Docker, or the network need the Claude Code Bash sandbox turned off.

| Command | What it does |
|---|---|
| `python3 -I scripts/due.py [--done id]` | What recurring work is due, from `cadence.json` and the files each task leaves; `--done` records a run that left no file |
| `python3 -I scripts/schedule.py [install\|remove board-sweep]` | Runs the board sweep weekly without Claude (macOS LaunchAgent; prints a crontab line on Linux) |
| `scripts/weekly-sweep.sh` | The unattended sweep: postings, snapshot, hiring signals, watched careers pages, the untracked list, log |
| `python3 -I scripts/sweep-boards.py out.json` | Sweeps the boards listed in the script for your target roles |
| `python3 -I scripts/untracked.py jobs/sweep-latest.json [more.json]` | Every posting found that the tracker does not have yet: what a weekly round reads |
| `python3 -I scripts/careers-watch.py` | Matching titles on the careers pages in `jobs/watchlist.txt` |
| `python3 -I scripts/check-boards.py [--add system:name]` | Where the sweep's dead board names went |
| `python3 -I scripts/contact-companies.py Connections.csv out.json` | Job boards at the companies your LinkedIn connections work at, with the roles there that match yours |
| `python3 -I scripts/workday-search.py tenant:wdN:site ...` | Title search on large employers' Workday career sites (`--query` for another title) |
| `python3 -I scripts/mobius-search.py out.json` | Weekly MobiusEngine pull: your target roles, US, remote, last 7 days (`--days`, `--max-jobs`, `--count-only`) |
| `python3 -I scripts/linkedin-reconcile.py ids.txt` | Which LinkedIn job ids are already in the tracker |
| `python3 -I scripts/hiring-signals.py [--company slug] [--csv out.csv]` | New, reposted, and closed postings per company between the last two sweep snapshots |
| `python3 -I scripts/pay-bands.py [--slice name=regex] [--figure N]` | Posted base bands by level, remote rule, and slice, with quartiles |
| `python3 -I scripts/funnel.py [--since date] [--html out.html]` | Answer rates by source, referral, score, and level; outreach reply rates |
| `python3 -I scripts/gap-study.py [--term name=regex]` | Gaps that recur in your fit analyses, and how often postings ask for them |
| `python3 -I scripts/form-questions.py <url> applications/<pkg>` | Greenhouse form pre-flight |
| `python3 -I scripts/claims-review/server.py [port] [dir]` | The claims review page (default port 8765, `applications/`) |
| `scripts/build-resume.sh in.html out.pdf` | Render a resume; fails unless two pages |
| `scripts/build-letter.sh in.md out.pdf` | Render a letter; fails unless one page |
| `scripts/lint-claims.sh [files]` | Check for corrected phrases; exits 1 on a hit |
| `scripts/lint-style.sh [files]` | Check for phrasing that reads as machine-written; exits 1 on a hit |
| `python3 -I scripts/resume-checks.py <resume.html> [--posting file]` | List what resume scanners flag: missing location, first person, long paragraphs, repeated verbs, bullets without numbers, parser-unfriendly lines, unused posting terms; exits 0 unless `--strict` |
| `python3 -I -m unittest discover -s scripts/tests` | The script tests; no network |
| `python3 -I scripts/style-examples.py [N]` | Your own wording edits, newest first: the reference for tone |

---

## Repository layout

```
README.md                    this file
CLAUDE.md                    the rules Claude follows here
Profile.md                   the single source of truth about you (created during setup)
cadence.json                 the schedule of recurring work (your changes go in cadence.local.json)

setup/                       first-run guide and the git-ignored inputs folder
templates/                   profile, target-roles, resume, letter, seed-jobs, application-profile, and CSV templates
examples/                    six fictional candidates: profiles, packages, target roles, and a tracker

jobs/
  target-roles.json          the titles every search looks for (created during setup)
  Similar-Job-Postings.md    the tracker: status block, full entries, below-threshold tables
  Seed-Jobs.md               seed postings, patterns, and the log of discovery runs (created as you go)
  descriptions/              saved posting text
  snapshots/                 one dated file per sweep, for hiring signals and pay bands
  sweep-latest.json          the last sweep's postings, waiting for the weekly round
  untracked-latest.txt       the ones the tracker does not have yet
  watchlist.txt              careers pages with no board API (format in examples/jobs/watchlist.txt)
  cadence-log.json           runs recorded with due.py --done
  pipeline.csv, outreach.csv optional counts for the funnel (templates in templates/)
  briefs/                    posting briefs for near-miss roles

applications/
  application-profile.json   form-filling data, built from the template during setup
  generic/                   the base resume every tailored resume starts from
  <company-role>/            one package per role

network/                     lead maps and company briefs (private: names real people)
outreach/log.md              every message sent (private)
interviews/                  resume-interview and mock-interview notes (private)

scripts/
  due.py                     what recurring work is due (run at every session start)
  schedule.py                installs the unattended weekly sweep
  weekly-sweep.sh            the unattended sweep
  targets.py                 reads jobs/target-roles.json for every search; the built-in title sets
  sweep-boards.py            board sweep (seven hiring systems)
  untracked.py               postings found that the tracker does not have yet
  careers-watch.py           matching titles on watched careers pages
  check-boards.py            finds boards that have moved to another hiring system
  contact-companies.py       boards at your connections' companies
  workday-search.py          Workday career-site title search
  mobius-search.py           MobiusEngine weekly pull
  treg-sandbox/              Dockerfile for the Treg CLI sandbox
  linkedin-reconcile.py      LinkedIn ids against the tracker
  jobdata.py                 shared parsing for the four insight scripts below
  hiring-signals.py          new, reposted, and closed postings between sweeps
  pay-bands.py               posted pay bands by level, remote rule, and slice
  funnel.py                  your funnel and outreach reply rates, with an HTML report
  gap-study.py               recurring gaps, ranked, for the study list
  form-questions.py          Greenhouse form pre-flight
  claims-review/             the claims review page
  render.py                  the PDF renderer behind the build scripts and the review page
  build-resume.sh            two-page resume render
  build-letter.sh            one-page letter render
  lint-claims.sh             corrected-phrase linter
  lint-style.sh              machine-written-phrasing linter
  resume-checks.py           what resume scanners flag (location, pronouns, parser risks, posting terms)
  style-examples.py          your wording edits, the reference for tone
  tests/                     tests for the scripts, run on the fictional data

.claude/
  settings.json              runs the schedule reminder when a session starts
  launch.json                attaches the desktop browser pane to the review page
  skills/                    linkedin-search, network-leads, resume-interview, ats-apply, workday-apply,
                             interview-coach, company-brief, posting-brief, profile-check

docs/                        method and workflow guides
```

---

## Privacy and safety

**Private by design.** Your copy holds contact details, pay expectations, the companies you are talking to, and the names of real people. Keep it private. `network/`, `outreach/`, and `interviews/` name real people; `setup/inputs/` is git-ignored. MobiusEngine data is licensed for personal use only and stays out of any public repository.

**What Claude will not do here:**
- send a message, accept an invitation, apply, post, or spend an InMail credit without your approval of the final text;
- enter passwords, API keys, or payment details anywhere (you sign in and paste keys yourself);
- answer voluntary disclosures, tick consent boxes, upload files, or press Submit on an application;
- solve a CAPTCHA;
- add anything to `Profile.md` you have not confirmed;
- script a site whose terms forbid it (JobAiro is searched by hand for this reason).

**Third-party tools are contained.** The Treg CLI, which the MobiusEngine feed requires, runs inside a Docker container with no access to your files, telemetry off, and without the skill and MCP server its installer would otherwise add to every coding agent on the machine.

---

## Troubleshooting

| Symptom | Cause and fix |
|---|---|
| PDF render fails or Chrome cannot read the file | Run with the Bash sandbox off. On macOS, `render.py` stages files in a temp folder because privacy settings keep Chrome out of `~/Documents`. |
| "No target roles set" | `jobs/target-roles.json` is missing. Say "set my target roles," or copy the template from `templates/`. |
| The sweep finds little or nothing in your field | The default company lists are mostly software companies. Add your target employers to `scripts/sweep-boards.py`, `jobs/watchlist.txt`, or a Workday search. |
| `ModuleNotFoundError: requests` | Not a problem; current scripts fall back to the standard library. Pull the latest scripts. |
| Render button refused in the review page | A claim is still pending, a rejected claim's text is still in a document, or a resume check is undecided. |
| Resume renders at three pages | Tighten the longest bullets; the build script refuses anything but two. |
| `treg: ... rejected that token (HTTP 503)` | MobiusEngine's API is down, not a bad key. Its error gives the expected recovery time; reconnect afterwards. |
| `treg: command not found` | You are on your Mac, not in the sandbox. Run Treg commands in the container's shell. |
| LinkedIn pages come back empty | Sign in once in the desktop app's browser pane; the skills reuse that session. |
| A Greenhouse form field reverts after filling | The form ignores programmatic input; the skill falls back to typing it. Note the field in the skill file. |
| The same posting keeps being re-scored | It is missing from the below-threshold table. Add the row. |

---

## What running it taught us

- **Keep the below-threshold table.** It looks like clutter, and it is why the second and later sweeps take a fraction of the time of the first.
- **Most of the ceiling on a resume is missing evidence, not phrasing.** A bullet without a result usually has none because nobody wrote the number down. Interview for it rather than polishing words.
- **Answer the claims list seriously, every time.** The errors it catches are small in wording and large in consequence, and most come from your own old resumes, not the model.
- **Name your gaps in the letter.** A gap you name is a conversation; a gap the interviewer finds is a mark against you.
- **Aggregators find roles; employers' pages settle them.** Pay and "remote" fields from aggregators were wrong often enough to matter.
- **A referral changes the odds more than any rewrite.** Map the network for every role worth applying to, and ask early.
- **Record submissions and replies the day they happen.** Three weeks in, you will not remember which letter went where.
- **When a role ends, change the dates and the tense everywhere, and keep the reason out of letters.** Approved reason-for-leaving wording lives in the profile and in every checklist, for forms and interviews only.

---

## Contributing

Improvements to the scripts, skills, templates, or rules are welcome as pull requests. Personal materials never belong here; the fictional example exists so the structure can be shown without anyone's real record. By opening a pull request you agree that the maintainer may license your contribution under the terms below and under separate commercial terms.

---

## License

Required Notice: Copyright 2026 Daniel O'Rorke (https://github.com/Daniel085/Job)

This repository is licensed under the [PolyForm Noncommercial License 1.0.0](LICENSE.md). In plain words:

- **Running your own job search with it is permitted**, including when the job you find pays you. The maintainer grants this in addition to the license's own personal-use terms.
- **Changing it and sharing your changes is permitted** for the same purposes, as long as the license and the notice line above travel with every copy.
- **Commercial use is not covered.** Using it with paying clients (career coaching, outplacement, resume writing), reselling it, or offering it as a hosted service needs a separate license. Open an issue to ask for one.

The license text governs; this summary does not replace it.

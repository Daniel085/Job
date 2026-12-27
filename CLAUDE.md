# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Repository Purpose

A job-search repository for any field: one candidate's professional profile, the titles they are looking for, a tracker of evaluated roles with fit scores, and one application package (tailored resume, cover letter, checklist) per role. The workflow is built for Claude Code to run. This branch is the clean template; a user's own search lives on their own branch or fork.

## Core Architecture

### Document Dependency Chain

```
jobs/target-roles.json                              the titles every search looks for
Profile.md                                          the single source of truth
  feeds  jobs/Similar-Job-Postings.md                 fit scores calculated from Profile.md
  feeds  applications/{company-role}/resume-{company-role}.html
                                                      tailored from Profile.md and the posting
  feeds  applications/{company-role}/cover-letter-{company-role}.md
                                                      written from the resume and the posting
  feeds  applications/{company-role}/application-checklist.md
                                                      form fields, decisions, claims to confirm
```

**Critical:** `Profile.md` is the single source of truth. All fit scores, resume customizations, and cover letters derive from this document. Always read `Profile.md` first when evaluating new jobs or creating application materials.

**Never assume the field.** The candidate may be an accountant, a nurse, a sales leader, or a product manager. Titles come from `jobs/target-roles.json`, everything else about them from `Profile.md`. The product-management, accounting, and veteran packages in `examples/` show structure, not defaults.

**Never assume there is a resume.** A veteran or transitioning service member may arrive with service records and no civilian resume, and with the belief that they have no experience. They have a documented record; the work is translating it. See "Veterans and Transitioning Service Members" below and `docs/Military-Transition.md`.

### Fit Scoring Algorithm

Located in `docs/AI-Assistant-Job-Search.md` under "The scoring method." **Critical:** Start at 0 and add/subtract points.

**High fit indicators (add points):**
- Direct experience with the tools, methods, or responsibilities named: +10-20 points
- Exceeds YoE requirement: +5-10 points
- Domain expertise match: +10-15 points
- Previous experience at similar companies: +5-10 points
- Relevant leadership experience: +10-15 points

**Gaps or concerns (subtract points):**
- Missing required skills: -10-20 points
- Below experience requirement: -10-15 points
- Industry mismatch: -5-10 points
- Geographic constraints (non-remote): -5-10 points

**Inclusion criteria:**
- **Minimum threshold: 75/100**
- Must be posted within 60 days
- Must have active application link

Roles that fall short still get a row in a "below threshold" table with the score and the reason, so the next sweep does not re-evaluate them.

When adding jobs to `jobs/Similar-Job-Postings.md`, always read the complete `Profile.md` for scoring context.

### Resume Generation Pattern

All resume HTML files follow a 2-page print-optimized format with CSS page breaks. When creating new tailored resumes:

1. Read `applications/generic/resume-designed.html` as the base template (the user builds it once from one of the two example resumes: `examples/applications/northwind-platform-pm/` for a long record, `examples/applications/alder-creek-accounting-manager/` for a shorter one with a tools section)
2. Read target job requirements from `jobs/descriptions/` or the job posting URL
3. Read `Profile.md` for relevant experience matching job requirements
4. Read `docs/Writing-Style.md` and run `python3 -I scripts/style-examples.py` to see the user's latest wording edits. Then customize the summary and bullets to the posting, to this formula:
   - Every bullet opens with a true past-tense verb at the weakest tier the evidence supports, carries one accomplishment in about 20 words, and ends on the result where Profile.md has one. Never invent a number.
   - Keep the summary under about 80 words.
   - Order bullets for the posting, and list the posting's terms the record cannot back as interview questions.
5. Keep the `<style>` block; it carries the page-break rules
6. Run `python3 -I scripts/resume-checks.py <html> --posting <description> --skip <Company>` and act on each finding or leave it on purpose. A posting term is mirrored only where Profile.md backs it; a repeated verb is varied only if the replacement claims the same thing; a bullet without a number is a question for the resume interview, never a reason to add one
7. Render with `scripts/build-resume.sh <html> <pdf>`, which fails if the result is not exactly 2 pages
8. Save as `applications/{company-role}/resume-{company-role}.html`, next to the cover letter, PDFs, and `application-checklist.md` for that role

**Key differentiators to emphasize** come from Profile.md's "Strengths & Unique Differentiators" section. Read them there rather than carrying a copy here; the copy goes stale.

### Cover Letter Pattern

Tailored cover letters live in `applications/{company-role}/cover-letter-{company-role}.md`. Structure (see the example package):

1. One or two sentences naming what the posting asks for and the matching line of the record
2. The most relevant experience, with numbers and with the candidate's role stated at the weakest verb the evidence supports
3. A second experience, or how the candidate works
4. What the candidate has not done, in plain words
5. One-line close on availability: "I am available now and would welcome a conversation about [where to start]."

Target length: 60% of a first draft. Build the PDF with `scripts/build-letter.sh <letter.md> <out.pdf>`.

Voice, the gap paragraph, and the close follow `docs/Writing-Style.md`; read it and the output of `python3 -I scripts/style-examples.py` before drafting.

A military term whose plain-words translation the candidate has already confirmed in Profile.md's terms table is not listed again as a claim in each package; a new translation, or a confirmed one used with a different meaning, is. Every new package lists its claims (anything inferred, combined, or newly worded) in `applications/{company-role}/claims.json`, with the exact text and file for every place a claim appears, and the checklist's "Claims to confirm" heading carries `<!-- claims:start -->` / `<!-- claims:end -->` markers. The user approves, edits, or rejects each claim in the claims review tool (below); the PDFs are rendered only once nothing is pending. See `claims.json` in either example package.

### Claims Review Tool

`scripts/claims-review/` is a small local web app (Python standard library, no installs) for reviewing claims in context before rendering:

```bash
python3 -I scripts/claims-review/server.py                           # your packages, http://127.0.0.1:8765
python3 -I scripts/claims-review/server.py 8765 examples/applications # try it on the examples
```

- The left side lists each claim with its source; the right side shows the resume and letter laid out at the printed page width, with every claim highlighted in place.
- Keys: J/K move, A approve, E edit, R reject, U back to pending, Cmd/Ctrl+Enter save an edit. Edits are written into the source files, so what is approved is what renders.
- A line-break check lists stranded words and wrapped headers in the preview; the preview wraps exactly as the PDF will.
- A resume-checks line above the preview lists what `scripts/resume-checks.py` finds in the resume. It reads the saved posting from `"posting"` in `claims.json`, or from the checklist's ``**Description:** `path` `` line. Render PDFs stays locked until every finding is decided: fix it in the resume and it disappears, press Keep as is, or press Interview me (bullets without a number and posting terms only), which counts as decided and queues the finding for the `resume-interview` skill with a prompt to paste. Decisions are saved in `claims.json` under `check_decisions`, keyed by the finding's exact text, so a finding that changes after an edit must be decided again; kept and queued findings are listed in the checklist's claims block.
- Render PDFs stays locked while any claim is pending, or rejected while its text is still in the documents, or any resume check is undecided. It renders with headless Chrome or Chromium (set `CHROME` to choose one) and checks for 2 resume pages and 1 letter page. PDF names come from `role` and `pdf_prefix` in `claims.json`; `"pdf_role": ""` leaves the role out, for a base resume whose file name shows on every application.
- The checklist's claims block is rewritten after every decision, with dates.
- `.claude/launch.json` has a `claims-review` entry that opens the running server in the Claude desktop app's browser pane. On macOS, start the server from a terminal: the desktop app's own launcher may not be allowed to read ~/Documents.

### Application Checklist

Every package carries `application-checklist.md`: posting facts (link, band, location, posted date, fit score), a "Read this first" list of decisions and risks, the files to upload, the form fields pre-filled from Profile.md, the claims to confirm, an AI-tells pass, and a "Before submitting" checklist. See `examples/applications/northwind-platform-pm/application-checklist.md`.

## Quick Start

When beginning any task in this repository:

1. **Read Profile.md first** - It's the single source of truth for all job evaluations and application materials
2. **Check current context** - Use `git status` and `git branch` to understand current state
3. **Review recent changes** - Use `git log --oneline -5` to see recent work
4. **Understand the task** - Job evaluation? Resume creation? Cover letter? Follow the appropriate workflow below

## Setup for New User

**Trigger:** If `/Profile.md` doesn't exist (only templates and examples present), enter new-user setup mode

### Workflow: Initialize Repository for New User

When user says "Help me set up this job search repository" or similar:

**Step 1: Verify Input Files**
- Check `/setup/inputs/` for:
  - `resume.pdf` or `resume.html` (required, unless there are service records)
  - `linkedin-profile.txt` (required, unless there are service records)
  - `additional-info.txt` (optional)
  - `service/` (optional): evaluations, Joint Services Transcript, VMET, award citations, DD-214. When this folder has files, or the user says they served and has no resume, follow "Veterans and Transitioning Service Members" for Steps 2 to 6; a resume and LinkedIn text are then not required
- If files missing, direct user to `/setup/GETTING-STARTED.md` for instructions

**Step 2: Parse Resume and LinkedIn**
- Read resume file (PDF or HTML)
- Extract:
  - Contact information (email, phone, LinkedIn, GitHub)
  - Work history (company, title, dates, achievements with metrics)
  - Technical skills and tools
  - Education and certifications
  - Any quantified achievements
- Read `linkedin-profile.txt`
- Extract:
  - Professional summary/about section
  - Experience descriptions
  - Skills list
  - Projects or publications
- Read `additional-info.txt` if present for supplemental context

**Step 3: Ask Clarifying Questions**
Use this template:
```markdown
I've drafted your Profile.md from your resume and LinkedIn. Let me clarify a few things:

1. **Compensation Expectations**: What base salary is acceptable, and what would you prefer?
   (two numbers: "[X] acceptable, [Y] preferred")

2. **Location Preferences**: Are you open to remote, hybrid, or specific cities? Any relocation you would consider, and on what terms?

3. **Job Search Priorities**: What are your top 3 must-haves in your next role?
   (e.g., a kind of work, a kind of company, remote or a commute limit, managing people or not)

4. **Public work**: Is there a portfolio, GitHub, or published work I should read for evidence? (Yes/No/URL) [ask only if the resume suggests one]

5. **Domain Expertise**: Which industries are your strongest? Rank top 3.

6. **Target Titles and Level**: Which job titles are you looking for, at what level? Are there titles that look similar but are not for you?
   (e.g., "accounting manager or assistant controller; nothing in tax")

7. **Management**: Have you formally managed people? If you mentored or led without the title, say so; the materials will state it accurately.

8. **Licenses and field norms**: Does your field require a license or certification, and is yours active? Do resumes in your field list tools and systems in their own section?

9. **Military service** [ask only if the inputs show service]: Are you still serving, and what is your separation date? Do you hold a clearance (level and whether it is current, nothing more)? Is there anything about your service that must not be written anywhere?
```

**Step 4: Generate Profile.md**
- Use `/templates/Profile-template.md` as structure guide
- Map parsed data + user responses to appropriate sections
- Reference `/examples/Profile-example.md` (product manager) and `/examples/Profile-example-accounting.md` (accountant) for formatting patterns, and, when the record is military service, the closest of `/examples/Profile-example-veteran.md` (Army supply), `-veteran-marines.md` (infantry), `-veteran-navy.md` (IT, cleared work), `-veteran-air-force.md` (aircraft maintenance, a license not yet held), `-veteran-coast-guard.md` (inspection and enforcement, scope without headcount), `-veteran-space-force.md` (shift operations, classified work), and `Profile-example-guard.md` (part-time National Guard beside a civilian job); every candidate is fictional. Drop or rename template sections that do not fit the field
- Ensure all required sections are populated, including "Most Recent Role," "Earlier Roles" (the bullets and figures for each older job), "Areas for Development," and an empty "Approved Wording and Corrections" log
- Include inline comments where user should add more detail
- Save to `/Profile.md`

**Step 5: Present for Review**
```markdown
I've created your Profile.md with:
- [X] sections covering your professional background
- [X] extracted skills and technologies
- [X] quantified achievements from your resume
- [X] years of work history

Please review /Profile.md and let me know:
1. Are there any achievements or metrics I missed?
2. Should I add or emphasize any specific tools, systems, methods, or licenses?
3. Do the "Areas for Development" seem accurate?
4. Any corrections to job titles, dates, or companies?
5. For each achievement, is the verb right? "Built" means you alone; "helped guide" or "with Architecture" means shared; "documented" or "owned the surface of" means you exposed someone else's design.
```

**Step 6: Resume Interview**
A resume lists what the candidate did; it rarely says what changed because of it. Before the first application, offer the `resume-interview` skill in deep mode on the most recent one or two roles:
```markdown
Most of your achievements say what you did but not what it changed: [N] of [M] have no number or result.
Before we tailor anything, I'd like to interview you about [most recent role] the way a good recruiter would:
one question at a time, about 15 minutes, starting with [an achievement with no result]. A rough figure or
"not measured" is a fine answer, and nothing goes into your profile until you confirm it.

Start the interview now, or skip it for now?
```
- Start with the achievements that have no result, then any verb that may be too strong (built alone, or with others?)
- Confirmed claim cards go into Profile.md with the user's OK, the same way as Step 7's edits
- If the user skips it, note it in Profile.md's inline comments; the claims review offers it again on each package ("Interview me" on a resume-check finding)

**Step 7: Iterate Based on Feedback**
- Make requested edits to Profile.md
- Show changes before applying
- Repeat until user approves

**Step 8: Next Steps**
Once Profile.md is approved:
```markdown
Your Profile.md is ready. This is now your single source of truth.

Next steps:
1. Provide 2-3 seed job URLs (jobs you're interested in or represent what you want)
2. I'll analyze patterns, confirm the titles to look for, and search for similar opportunities
3. Then we can create tailored resumes and cover letters

Ready to add seed jobs? Share 2-3 job posting URLs.
```

## Veterans and Transitioning Service Members

Full reference: `docs/Military-Transition.md`. The rules that bind every session:

**Setup from service records.** When `setup/inputs/service/` has files, or the user says they served and has no resume:

1. Before reading any record, run `python3 -I scripts/scan-identity.py`. It names each file and line that shows a Social Security number or DoD ID without printing the number. Do not open a flagged file: name it and the line to the user and ask them to replace the digits with X; run the scan again when they say it is done. Files the scan marks clean can be read and drafted from in the meantime. A file it could not scan (a PDF or an image) is read a page at a time; if a page shows a number, stop on that file, name it, and copy nothing from that page. Never record an identity number, a separation or reentry code, or the narrative reason for separation, in any file.
2. Draft Profile.md with each assignment as a job in plain words (official duty title beside it), and fill the "Military Service" section: the assignments table from the evaluations, the terms table from every acronym you had to translate. Cells the records do not support stay blank.
3. Ask the clarifying questions, including question 9, and ask what belongs on "Not to be written anywhere." Open with "I've drafted your Profile.md from your service records," skip the questions that assume a civilian career (ranking industries, field norms for resumes), and ask in plain words: a user who believes they never had a real job will not know what "domain expertise" means. Ask why they left the service in two or three sentences of their own, for forms and interviews only; that is their wording, not the separation paperwork's.
4. Run the `resume-interview` skill in military-service mode on the most recent assignment before anything is tailored. For this user it is not optional polish; it is where the profile comes from. They can still decline.
5. If they do not know which civilian titles to look for, run `python3 -I scripts/military-crosswalk.py <code> --branch <branch>` and go through the result together before "Setting the Target Roles." The crosswalk says which occupations share duties with the code. It does not say the candidate did those duties; only Profile.md does. It knows the code and not the person: a sergeant who ran a shop is shown "mechanic" beside "supervisor of mechanics," so add the titles of the jobs they actually held, from the assignments in Profile.md, to whatever the crosswalk drafts.
6. Build the base resume, `applications/generic/resume-designed.html`, from the closest veteran example's resume (the Harlow package for a longer record) once the most recent assignment has been interviewed, and show it to the user. Every tailored resume starts from it.
7. A user who will not relocate, or who wants public-sector work, is poorly served by the default board lists, which are mostly software companies. Ask which local employers they would work for (city, county, school district, utility, hospital, the large private employers in commuting distance) and put those careers pages in `jobs/watchlist.txt`.

**A posting that arrives during setup.** A user may bring a job before the profile is finished, often one a friend sent with a closing date. Score it at once, but mark every requirement the record does not yet speak to as "not asked yet" instead of deducting for it, give the score as provisional, and ask those questions before logging a number. Build the package only when the most recent assignment has been interviewed and the user has confirmed its claim cards, the plain-words job titles, and the terms the resume will use. Say what is still thin (earlier assignments not yet interviewed) in the checklist.

**Writing.**

- Plain words for every military term, from Profile.md's terms table. The branch of service and "U.S. Army" (and the like) stay; unit designations become type and size ("a 130-person infantry company"); a rank appears once, in the job line, if at all.
- The official duty title follows the plain-words title on the resume: "Supply and Inventory Supervisor (Company Supply Sergeant)." The plain-words title is a claim until the user approves it.
- Scope in numbers on the first bullet of each assignment: people supervised and rated, value of property, budget.
- Never write operational detail, a location the user has not cleared, or anything on the "Not to be written anywhere" list. A clearance is stated as level and status only.
- Do not thank the user for their service in materials, and do not write letters that lean on service as a virtue ("as a veteran, I bring discipline"). The record carries it.
- `scripts/resume-checks.py` flags military terms left in a resume; each is translated or kept on purpose.

**Scoring.**

- Years in an assignment count as years of experience in the work that assignment was. A posting's "or equivalent experience" is met by service that did the work; a degree stated as required with no alternative is still a missing requirement.
- A current clearance the posting requires is direct experience with a named requirement, not just a credential; a lapsed one is stated as lapsed.
- Veterans' preference and employer veteran-hiring programs do not change the fit score. Note them in the entry; they are a reason to apply at 75, not points.

**Guard and Reserve.**

- Part-time service is its own entry beside the civilian job, with its own dates, and its job line says it is part-time in plain words ("part-time: one weekend a month and two to three weeks a year"). A mobilization or other full-time order is its own dated period, stated as full-time. Nothing may let a reader take eleven part-time years for eleven full-time ones.
- Supervising and rating people part-time is still supervising and rating them, and rule 8 applies with the numbers. When the management evidence comes only from part-time service, the letter says so once, plainly.
- Full-time years and part-time years are stated separately and never added together. Military leave from the civilian job is shown in that job's line with its dates.
- Scoring: the work and its scale score in full, as direct experience. The years do not convert: against a posting's "N years" requirement only full-time periods count toward the number, and when those fall short the deduction applies even if the calendar years exceed N. Show the arithmetic in the entry.
- Materials that use current service as evidence show that the candidate is serving; say so before drafting, and if the candidate would rather not show it, that evidence is left out and the score is recalculated without it. Beyond that, a candidate who is still serving decides whether and when to raise drill weekends, annual training, or a coming mobilization. The checklist lists it under "Read this first" as their decision. Give no legal advice about what an employer may ask; point to USERRA by name and leave it there. A candidate who is employed does not close a letter with "I am available now"; the close asks for the conversation only.

**Licenses and cleared work.**

- A voluntary certification the candidate does not hold (ASE for a mechanic, PMP, SHRM-CP) is simply absent from the resume. Its status is stated once, in the letter's gap paragraph and the checklist, when the posting names it. It is never written as held, "equivalent," or "in progress" unless an exam is booked or passed.
- Military qualification is not a civilian license. Where the field has one (an FAA mechanic certificate, a nursing or EMT license, a commercial driver's license), Profile.md records the exact status in one sentence and every material repeats that sentence; never "certified," "licensed," or "eligible" on its own. A posting that requires the license with no alternative is excluded until it is issued.
- Work on classified systems is described by the work and the scale ("classified and unclassified networks serving 1,200 users"), never by a system's name, purpose, level, or layout. The same holds in interview preparation.

**Forms.** Whether to self-identify as a protected veteran or disclose a disability is the user's answer on every form; the skills leave those fields alone, and Profile.md stores no default.

## Common Development Tasks

### Setting the Target Roles

When the seed patterns are confirmed, when the user says "set my target roles" or names a new kind of role, or when a script stops with "No target roles set":

1. Draft `jobs/target-roles.json` from `templates/target-roles-template.json`: `titles` to keep, `exclude` to drop, optional `seniority`, and the plain `queries` to type into search boxes. `scripts/targets.py` documents the fields. If the user's field is product management or go-to-market leadership, `"preset": "pm"` or `"preset": "gtm"` fills in whatever is left out
2. Keep `titles` broad enough to catch the employer's variants ("Manager, Accounting" as well as "Accounting Manager") and `exclude` narrow: an excluded title is never logged
3. Show the user the titles, exclusions, and queries in plain words, and save the file on their yes
4. Check whether the company lists in `scripts/sweep-boards.py` suit the field. They are mostly software companies; for other fields, ask which employers the user cares about and add their boards, Workday sites (`workday-search.py`), or careers pages (`jobs/watchlist.txt`)
5. Tell the user that after a change, `hiring-signals.py` has nothing to compare until the second sweep with the new titles

### Adding a Single Job Posting

When user provides a single job URL:

1. Use WebFetch to retrieve the job description (careers pages rendered by JavaScript may need a headless browser; many boards expose a JSON API, see `scripts/sweep-boards.py`)
2. Read `Profile.md` for fit scoring context
3. Calculate fit score using the method in `docs/AI-Assistant-Job-Search.md`
4. If the score is 75 or above, add a full entry; otherwise add a row to the below-threshold table with the reason
5. Write the fit analysis: strengths with specific Profile.md evidence and metrics, and gaps
6. Add to `jobs/Similar-Job-Postings.md` maintaining score-sorted order (highest first)
7. Update "Last Updated" date at top of file
8. Save the full description to `jobs/descriptions/{Company}-{Role}.md` when a package is likely

See `docs/AI-Assistant-Job-Search.md` for detailed scoring methodology and fit analysis format.

### Automated Job Discovery from Seed Jobs

When user provides 2-3 seed job URLs (or says "find similar jobs"):

**Step 1: Collect and Analyze Seed Jobs**
- WebFetch each job description
- Calculate fit score for each using Profile.md
- Save to `/jobs/Seed-Jobs.md` with fit analyses
- If any seed job scores <75, flag to user (may indicate unrealistic targets)

**Step 2: Extract Patterns**
Analyze across all seed jobs to identify:
- **Common role titles**, including variants of the same job
- **Required tools, methods, and credentials** (e.g., NetSuite 100%, active CPA 67%)
- **Company characteristics** (size, stage, industry)
- **Compensation patterns** (base salary range, total comp range)
- **Experience levels** (years required, seniority)
- **Work arrangements** (remote %, hybrid %, on-site %)

**Step 3: Present Patterns to User**
```markdown
Analyzing your [X] seed jobs, I've identified these patterns:

**Common Role Characteristics:**
- Titles: [most frequent titles]
- Seniority: [level range]
- Focus: [common themes]

**Tools, methods, and credentials (% of jobs mentioning):**
- [Item 1] (100%)
- [Item 2] (67%)

**Company Profiles:**
- Size: [employee range]
- Industry: [industries]
- Stage: [funding/growth stage]

**Compensation:**
- Base: $[X]K - $[Y]K

**Work Arrangement:**
- Remote: [X] of [total]
- Hybrid: [X] of [total]

**Titles I would search for:** [titles]
**Titles I would leave out:** [exclusions]

Should I save these as your target roles and search? (Yes/No)
```
On a yes, write `jobs/target-roles.json` (see "Setting the Target Roles").

**Step 4: Run the Sources** (if user confirms)
- `python3 -I scripts/sweep-boards.py out.json` sweeps the boards listed in the script (Greenhouse, Ashby, Lever, Workable, SmartRecruiters, Recruitee, Rippling; edit the lists for the user's target companies) and writes every posting whose title matches `jobs/target-roles.json`, with description, location, date, and any dollar figures found. `--titles REGEX` or `--preset` is for a one-off search in another direction
- `python3 -I scripts/careers-watch.py` for the careers pages in `jobs/watchlist.txt`, and `python3 -I scripts/workday-search.py tenant:wdN:site ...` for large employers on Workday
- `python3 -I scripts/untracked.py out.json [jobs/watchlist-latest.json]` lists what the tracker does not have yet; read that list, not a date window
- Add 5-10 WebSearch queries for companies on other applicant-tracking systems (iCIMS and others the scripts do not read); aggregator boards (Built In, Lenny's Jobs, Wellfound) cover many of these
- Filters: posted within 60 days; band top at or above the user's preferred base (see Compensation rule below); matching seniority; active link

**Step 5: Fetch and De-duplicate**
- Use WebFetch (or the sweep's captured description) for each posting
- Remove duplicates (same URL, or same company and title)
- Verify links are accessible

**Step 6: Score and Filter**
For each discovered job:
- Read Profile.md for scoring context
- Calculate fit score using algorithm
- Include a full entry if the score is 75 or above; a below-threshold row otherwise
- Write a detailed fit analysis: strengths with specific Profile.md evidence, honest gaps

**Step 7: Populate Jobs File**
- Add qualifying jobs to `/jobs/Similar-Job-Postings.md`, sorted by fit score
- Save full job descriptions to `/jobs/descriptions/`
- Log the run (date, filters, sources, results) in `/jobs/Seed-Jobs.md` under "Re-runs," and record it under a dated `## Discovery Re-run, {date}` heading in the tracker, which is how `scripts/due.py` knows it ran (`discovery-rerun` in `cadence.json`, every three weeks)
- Run `python3 -I scripts/hiring-signals.py` against the snapshot the sweep wrote and paste its section under the run's dated heading in the tracker
- Update "Last Updated" date

**Step 8: Report Results**
```markdown
Found [X] jobs matching your criteria:

**Fit Score Breakdown:**
- 90-100 (Excellent matches): [X] jobs
- 80-89 (Strong matches): [X] jobs
- 75-79 (Good matches): [X] jobs

**Top 5 Matches:**
1. [Company] - [Role] ([score]/100) - $[comp range]
   Strength: [key strength]
   Gap: [notable gap]

All jobs saved to /jobs/Similar-Job-Postings.md

Ready to create tailored resumes for top matches? (Yes/No)
```

**Edge Cases:**
- If <5 jobs found: Suggest broadening seed jobs or lowering threshold temporarily
- If >30 jobs found: Consider if patterns were too broad, offer to narrow
- If fit scores all <80: May indicate seed jobs don't align well with Profile.md - review gaps

### Creating Tailored Application Materials

```bash
# 1. Read Profile.md and the target job description
# 2. Create applications/{company-role}/resume-{company-role}.html from applications/generic/resume-designed.html
# 3. Create applications/{company-role}/cover-letter-{company-role}.md
# 4. Create applications/{company-role}/application-checklist.md and claims.json (every claim, with exact text and file)
# 5. scripts/lint-claims.sh, scripts/lint-style.sh, and python3 -I scripts/resume-checks.py <resume.html> --posting <description>
# 6. The user reviews the claims in the claims review tool and presses Render PDFs there
#    (or, without the tool, after confirming the claims:
#     scripts/build-resume.sh applications/{company-role}/resume-{company-role}.html applications/{company-role}/{Name}-Resume-{Role}.pdf
#     scripts/build-letter.sh applications/{company-role}/cover-letter-{company-role}.md applications/{company-role}/{Name}-Cover-Letter-{Role}.pdf)
# 7. Commit: "Add tailored resume and cover letter for {Company} {Role}"
```

PDF filenames carry the role so two packages never share a name. Closed roles' folders are deleted, not archived; the materials regenerate from Profile.md in minutes and stay in git history.

### Verifying Job Links

Before applications, verify links in `jobs/Similar-Job-Postings.md` are still active: fetch each URL and update or remove closed positions.

### Git Workflow

Keep the search in the user's own private copy (made with **Use this template**; GitHub does not allow private forks of a public repository) or on a branch that is never pushed here, and leave this template clean. Branch naming: `claude/{task-description}-{id}`.

```bash
git add .
git commit -m "Descriptive message"
git push -u origin <current-branch-name>
```

Generic improvements (scripts, templates, workflow text in this file) are cherry-picked back to the template branch; personal files (Profile.md, jobs/ including target-roles.json, applications/) never are.

### Dynamic Profile Updates

**Purpose:** Keep Profile.md current by adding new information discovered during the job search.

**Trigger Points:**
1. Creating a tailored resume, and a job requirement is not clearly addressed in Profile.md
2. Writing a cover letter, and a specific metric or example is not documented
3. Calculating a fit score, and a skill's proficiency level is unclear
4. User explicitly requests: "Update Profile.md: [new information]"
5. The user corrects a phrase: add the correction to Profile.md's "Approved Wording and Corrections" log and a pattern to `scripts/lint-claims.sh`

**Workflow:**

**Step 1: Detect Gap**
While working on application material, if you encounter:
- Job requires a skill, tool, or credential not in Profile.md
- Need an achievement metric for a cover letter not in Key Achievements
- Domain experience mentioned but not detailed
- Proficiency with a tool or method unclear

**Step 2: Ask Targeted Clarifying Question**
```markdown
I'm [task] for [Company]'s [Role]. They require [specific requirement].

I don't see this clearly addressed in your Profile.md.

Questions:
1. [Direct question about the requirement] (Yes/No/Details)
2. [Follow-up if relevant]
3. Should I add this to your Profile.md for future applications? (Yes/No)
```

Ask about all gaps at once rather than one by one.

**Step 3: Update Profile.md if User Provides Info**
Show the exact change before applying:
```markdown
I'll update Profile.md:

Section: Technical Skills > Accounting systems
Adding: "Sage Intacct (two years at Lantern House)"

Proceed with these updates? (Yes/No)
```

**Step 4: Apply Updates**
- Edit Profile.md with approved changes
- Commit message: "Update Profile.md: added Sage Intacct experience"

**Important Guidelines:**
- **Always ask permission** before updating Profile.md
- **Show exact changes** being made
- **Don't make assumptions** - if the user says "No" or "I don't have that experience", don't add it
- **"Sort of" or "a little" is not a strength.** Offer "exposure to [tool or method]" on the resume instead, and do not add it to Profile.md as a skill
- **Keep updates factual** - only add what the user confirms they actually have

## File Organization

### Root Directory
- `Profile.md` - Professional background, skills, achievements (SINGLE SOURCE OF TRUTH; absent on the template branch)
- `cadence.json` - The schedule of recurring work; `cadence.local.json` holds the user's changes
- `CLAUDE.md` - This file - instructions for Claude Code
- `README.md` - Repository overview and navigation guide

### Documentation (`docs/`)
- `AI-Assistant-Job-Search.md` - Fit scoring algorithm and workflow instructions
- `Claude-User-Guide.md` - User guide for working with Claude Code
- `Running-It.md` - The recurring schedule, what runs unattended, and how to change it
- `Writing-Style.md` - How resumes, letters, and form answers should read
- `Form-Fill-Design.md` - How form filling works, and the autofill tools assessed and not adopted
- `LinkedIn-Workflow.md` - Pulling the LinkedIn tracker and searches, and recording them
- `Network-Lead-Research.md` - Finding and ranking referral paths in the user's network
- `Military-Transition.md` - The path for veterans and transitioning service members: which records to bring and redact, how assignments are translated, the occupational crosswalk, clearance and disclosure rules, and what is not built yet

### Recurring work (`cadence.json`, `docs/Running-It.md`)
- `cadence.json` is the schedule: board sweep, weekly round, and follow-up review weekly; LinkedIn every two weeks; discovery re-run every three weeks; funnel, gap study, and resume interview monthly; profile check quarterly. `cadence.local.json`, if present, holds the user's changes and private tasks.
- A `SessionStart` hook in `.claude/settings.json` runs `scripts/due.py --hook`. When it reports something due, say so once at the start of your first reply, in a line or two, then do what the user asked. Never start a due task unasked.
- A task counts as done when its output exists (a snapshot, a dated `## ` tracker heading, a committed file). When a due task ends with nothing written, such as a follow-up review with nothing to send, run `python3 -I scripts/due.py --done <id>`.
- The weekly round starts from `jobs/untracked-latest.txt` and `jobs/hiring-signals-latest.md` when the unattended sweep has run (otherwise run `scripts/weekly-sweep.sh` first), and records its results under a dated `## ` heading in the tracker.
- `scripts/schedule.py install board-sweep` installs the unattended sweep (macOS LaunchAgent). It changes the user's machine: run it only when the user asks, and show what it installs.

### Scripts (`scripts/`)
- `due.py` - What recurring work is due (`--hook` short form, `--done id`, `--json`); `schedule.py` - installs or removes the unattended weekly sweep; `weekly-sweep.sh` - that sweep: `jobs/sweep-latest.json`, a snapshot, `jobs/hiring-signals-latest.md`, `jobs/watchlist-latest.json` (if there is a watchlist), `jobs/untracked-latest.txt`, `jobs/logs/weekly-sweep.log`
- `targets.py` - Reads `jobs/target-roles.json` for every search below, and holds the built-in title sets (`pm`; `gtm` for sales, revenue, growth, commercial, customer success, and partnerships leadership). No default role: a search with no file and no flags stops and says so
- `sweep-boards.py` - Sweeps Greenhouse, Ashby, Lever, Workable, SmartRecruiters, Recruitee, and Rippling boards for the target roles; `--titles REGEX` or `--preset` for a one-off, whose snapshots go to a subfolder. Edit the slug lists. Standard library only.
- `untracked.py <files>` - Every posting the sources found that `pipeline.csv` and the tracker do not have, labeled `ok`, `stale`, or `not-remote`; the weekly round's reading list
- `careers-watch.py` - Matching titles on the careers pages in `jobs/watchlist.txt` (companies no board API covers)
- `check-boards.py [--add system:name,...]` - Finds which hiring system a dead board name moved to; read the samples before adding
- `lint-claims.sh` - Greps application materials for phrases that have already been corrected once (add your own patterns)
- `lint-style.sh` - Greps application materials for phrasing that reads as machine-written (`docs/Writing-Style.md`)
- `resume-checks.py <resume.html> [--posting file] [--skip Company]` - What resume scanners flag and the linters do not: no location in the header, first person, paragraphs over 40 words, a repeated opening verb, bullets without a number, headings and lines that parsers split or drop, military acronyms, pay grades, and unit words a civilian reader may not parse, and repeated posting terms the resume never uses. Every finding is for the user to weigh; it exits 0 unless `--strict`
- `style-examples.py` - Prints the user's own wording edits from every package's `claims.json`, newest first; read before drafting
- `build-resume.sh` - Renders a resume HTML to PDF with headless Chrome and fails if it is not two pages
- `build-letter.sh` - Renders a cover letter Markdown file to a one-page PDF (headless Chrome; no pandoc)
- `render.py` - The renderer behind both build scripts and the review page: stages files in a temp dir, prints with Chrome (through LaunchServices on macOS), checks page counts
- `claims-review/` - Local web app for approving or editing claims in context, checking line breaks, and rendering both PDFs (see Claims Review Tool)
- `contact-companies.py Connections.csv out.json` - Checks Greenhouse, Ashby, and Lever boards at every company in a LinkedIn connections export and lists the roles there that match the target roles (`docs/Network-Lead-Research.md`, "Companies your contacts work at")
- `workday-search.py tenant:wdN:site ...` - Searches large employers' Workday career sites for the target roles' `queries` (or `--query`)
- `military-crosswalk.py <code> [--branch army] [--file crosswalk.csv] [--targets out.json]` - Civilian occupations related to a military occupational code, from the O*NET military crosswalk (the user's own free O*NET Web Services key in `ONET_API_KEY`, or a crosswalk file they downloaded). Prints titles for the user to choose from; `--targets` drafts a target-roles file from the ones they pick. It suggests where to look and is never evidence of what the candidate did
- `scan-identity.py [folder or files]` - Finds Social Security and DoD ID numbers in service records and prints the file, line, and kind, never the number. Run before any record in `setup/inputs/service/` is read and again after the user redacts; exits 1 if any was found. Text files only; PDFs and images are listed as not scanned
- `form-questions.py <greenhouse-job-url> applications/{pkg}` - Reads a Greenhouse form's questions through the public board API and drafts `form-answers.md` (PROFILE / DRAFT / USER owners) before you apply. See `docs/Form-Fill-Design.md`
- `hiring-signals.py [--company slug] [--csv out.csv]` - Compares the last two sweep snapshots in `jobs/snapshots/`: new, reposted, and closed postings per company, days open. A board that did not answer is not counted as closed. Paste the Markdown under the sweep's dated section in the tracker
- `pay-bands.py [--slice name=regex] [--company C] [--level X] [--remote R] [--figure N]` - Posted base bands from `jobs/pipeline.csv` and the newest snapshot (or `--tracker`), by level, remote rule, and slice, with quartiles
- `funnel.py [--since date] [--html out.html]` - Answer and screen rates by source, referral, score band, and level from `jobs/pipeline.csv`; reply rates from `jobs/outreach.csv`. Headers in `templates/pipeline-template.csv` and `templates/outreach-template.csv`
- `gap-study.py [--term name=regex]` - Ranks the "Gap, {category}" lines across fit analyses and counts how often the newest snapshot's postings mention each; Claude turns the top items into `jobs/gap-study.md` monthly
- `linkedin-reconcile.py ids.txt` - Which LinkedIn job ids are already in the tracker
- `jobdata.py` - Shared parsing (bands, levels, the tracker format, snapshots) for `hiring-signals.py`, `pay-bands.py`, `funnel.py`, and `gap-study.py`. Test every script with `python3 -I -m unittest discover -s scripts/tests`

### Application packages (`applications/`)
- `generic/resume-designed.html` - The user's base resume; every tailored resume starts from it
- `{company-role}/` - One folder per role: `resume-{company-role}.html`, `cover-letter-{company-role}.md`, the rendered PDFs, and `application-checklist.md`

### Skills (`.claude/skills/`)
- `linkedin-search` - Pull the user's LinkedIn jobs tracker and run the standing searches in the Claude desktop app's built-in browser, score each new posting, record it. Desktop app only; from a cloud session it says so and stops.
- `network-leads <company>` - Map referral and intro paths at a target company from the user's LinkedIn network, write `network/leads-<company>.md`, draft outreach for approval. Desktop app only; never sends.
- `ats-apply` - Fill the common fields of a Greenhouse, Ashby, or Lever application in the built-in browser from `applications/application-profile.json` and the package's `form-answers.md`, with an in-page helper that refuses protected and already-filled fields; stops before Submit. Desktop app only; the user uploads files, answers voluntary disclosures and consents, and submits.
- `resume-interview` - A headhunter-style interview, one question at a time, that turns a past role (deep mode), a military assignment (military-service mode: scope in numbers, "we" separated into what was theirs, terms translated and confirmed), or one posting's gaps (targeted mode) into claim cards: what changed, how it was measured, what was the user's. Notes go to `interviews/{role}-{date}.md`. Nothing reaches Profile.md without the user's confirmation, and it never suggests a number or a stronger verb.
- `workday-apply` - Fill a Workday application page by page from `applications/application-profile.json` (built from `templates/application-profile-template.json`), stopping for review before each Save and Continue. Desktop app only; the user signs in, uploads files, answers voluntary disclosures, and submits.
- `interview-coach` - Mock interview for one package (recruiter screen, hiring manager, or the skills round the field uses), one question at a time, each answer checked against Profile.md for numbers and verbs; notes to `interviews/{company-role}-coach-{date}.md`. Never writes an answer or supplies a number.
- `company-brief <company>` - One page before outreach or an interview: open roles and trend from the snapshots, dated and sourced news, contacts from `network/`, questions to ask. Writes `network/brief-{company}.md`.
- `posting-brief` - For roles scored 60 to 74: the posting's bar requirement by requirement against Profile.md, words to mirror, gaps, questions, and a build-or-pass recommendation. Writes `jobs/briefs/{company-role}.md`; never changes the score.
- `pipeline-dashboard` - Build or refresh a private claude.ai dashboard from `jobs/pipeline.csv` and `jobs/outreach.csv`: follow-ups due, packages ready, outreach awaiting a reply, the funnel, and answer rates. The page is `templates/dashboard.html`. Needs the claude.ai artifacts connector; no names on the dashboard.
- `profile-check` - Quarterly: the live LinkedIn profile side by side with Profile.md (stale, stronger than the record, not on the record, missing). Writes `jobs/profile-check-{date}.md`. Desktop app only; never edits LinkedIn.

### Network and outreach (`network/`, `outreach/`)
- `network/leads-{company}.md` - Ranked referral and intro paths for one target company (method in `docs/Network-Lead-Research.md`).
- `network/brief-{company}.md` - Company brief from the `company-brief` skill.
- `outreach/log.md` - Every message sent about the search: date, person, channel, summary, status, next step. Append only.
- Both name real people. They stay on the user's private branch or fork, never on a published template branch.

### Job Tracking (`jobs/`)
- `target-roles.json` - The titles every search looks for (template in `templates/`; absent on the template branch)
- `watchlist.txt` - Careers pages with no board API, `Company | URL` per line
- `Similar-Job-Postings.md` - Active opportunities with fit scores (sorted by score), a status block, and below-threshold tables
- `Seed-Jobs.md` - Seed jobs, extracted patterns, and the log of sweep re-runs
- `descriptions/` - Saved job descriptions (`generic-api-pm.md` is a reference example, a product-management posting)
- `snapshots/YYYY-MM-DD.json` - Written by every `sweep-boards.py` run: matching postings plus each board's status. Inputs to `hiring-signals.py`, `pay-bands.py`, and `gap-study.py`
- `pipeline.csv`, `outreach.csv` - Optional one-row-per-role and one-row-per-message counts for `funnel.py`, `pay-bands.py`, and the `pipeline-dashboard` skill; names stay in `outreach/log.md`
- `briefs/` - Posting briefs; `gap-study.md` - the monthly study list; `profile-check-{date}.md` - LinkedIn profile checks

### Templates and Examples
- `templates/` - Blank Profile, target roles, cover letter, resume guide, seed-jobs, application-profile, and CSV templates
- `examples/` - Nine fictional candidates: a product manager (profile, package, target roles, tracker, snapshots), an accountant (profile, package, posting, target roles), and seven with military service, each with a profile that has a Military Service section, a package, a posting, and target roles: Army supply sergeant to warehouse supervisor, Marine Corps infantry sergeant to production supervisor, Navy IT petty officer to a cleared systems administrator job, Air Force aircraft maintainer to a civil maintenance shift lead, Coast Guard marine science technician to an environmental and safety compliance job, Space Force satellite operations crew chief to a commercial shift lead, and a part-time Army National Guard human resources sergeant with a civilian payroll job to a human resources manager

## Key Constraints

### Resume Requirements
- **Must be exactly 2 pages** when printed (not 1, not 3); `scripts/build-resume.sh` enforces it
- CSS page breaks required between pages
- HTML format preferred over PDF for easy editing
- Optimize for ATS parsing (proper semantic HTML structure)
- Tools and systems: follow the field. Accounting, engineering, and clinical postings name software and expect to see it, so a short section helps. For product managers a Technical Skills grid invites a solo coding test, so leave it out and uncomment its pattern in `scripts/lint-claims.sh` during setup
- No "Areas of Expertise" tag row on the base resume. On a tailored resume the row is allowed only when every tag mirrors the posting's own vocabulary and maps to a bullet below it

### Attribution Rules

The most common error in AI-drafted materials is attributing what a **product** does to what the **candidate** did. Public sources (docs, press releases, product pages) describe the product. Only `Profile.md` describes the candidate's role in it. Follow these rules on every resume, cover letter, fit analysis, and recruiter message:

1. **A claim about the candidate's role must trace to Profile.md.** If it is not there, it does not go in a deliverable as fact. Draft it, mark it, and list it under "Claims to confirm."
2. **Use the weakest verb the evidence supports.** Built / designed (sole, confirmed) > helped guide / co-designed / with Architecture (shared) > documented / wrote the guide for / owns the surface of (exposed). When unsure, go one tier down. The rule has a floor as well as a ceiling: a verb weaker than the evidence is also inaccurate. When an evaluation, an award citation, or the candidate's confirmed account shows they supervised, ran, or were accountable for something, write that, not "helped with" or "assisted." This matters most for veterans, who tend to say "we" for work they led. Raising a verb to meet the evidence is a claim like any other: it goes in `claims.json` with the evidence quoted, and the candidate approves it. When the candidate's account and a document disagree, a specific factual account wins in either direction ("one of my mechanics spotted it; I wrote it up" replaces the evaluation's "identified"), and a general deflection does not ("the guys did the work" does not undo "raised readiness from 78 to 93 percent" for the person who ran the shop). When you cannot tell which it is, ask what part was theirs.
3. **Never upgrade a verb while tailoring.** "Led" in Profile.md does not become "built from scratch" in a cover letter. Reuse the Profile.md phrasing or quote it.
4. **Public product facts stay product facts.** "The platform applies consent before an agent acts" is fine. "The candidate designed consent enforcement" is not, unless Profile.md says so.
5. **Every new material has its claims listed for review** in `claims.json` (and the checklist), and Profile.md is updated only after the user confirms. Do not render final PDFs while claims are pending.
6. **Run `scripts/lint-claims.sh` and `scripts/lint-style.sh` before sending or committing** application materials. Add a pattern every time a correction lands.
7. **Inherited text is not verified text.** Lines from an old resume carry the same risk as new inferences. When a line is challenged, fix it everywhere it appears.
8. **Management claims are exact.** "Mentored" or "onboarded" is not "managed." When a posting asks for people management and the record has none, the letter says so. Exact cuts both ways: a service member who supervised people and wrote their evaluations managed them, and the materials say "supervised" or "managed" with the number rated. Leading people for a task without rating them is "led," with the number and the task.
9. **Never name a company's customers or partners in external material** unless the user confirms they are public and approves. Say "launch partners" or "enterprise customers."

### Compensation Rule
Profile.md records two numbers: an acceptable base and a preferred base. A band whose top reaches the preferred number is not marked down for pay; a top between acceptable and preferred takes a small deduction; a top under the acceptable number is excluded. Bands in the tracker are base salary as stated in the posting, equity separate.

### Roles shared by family or friends
Score them on the same scale, but be more open to applying than to a board find: package anything at 65 or above if the user accepts its location, and present location (relocation, residency, hybrid) as a decision for the user rather than a reason to exclude. Record who shared the role and the date in the tracker section heading.

### Outreach rules
- Never send, accept, apply, post, or spend an InMail credit without the user's explicit approval of the final text. Show the full draft first. When the user edits it, send their wording exactly; raise typos rather than fixing them silently.
- Claims in messages are exact: "we overlapped at [Company]," not "we worked together," unless the user confirms more. Wording about the user's own record comes from Profile.md.
- Short messages with one concrete hook (their post, a shared employer, a real overlap) and one ask. Separate facts from inferences in lead write-ups.
- LinkedIn is read one page at a time in a browser the user is signed in to, as a person would; no bulk scraping. A LinkedIn find is scored like a sweep find (75 bar), not like a referral.

### When the current role ends
Switch the most recent role to the past tense with its end date in every new material. New letters do not state the departure or the reason; the resume's dates carry it. Record approved reason-for-leaving wording in Profile.md under "Most Recent Role" for forms and interviews, and put it in every checklist. Already-submitted packages stay as submitted until a recruiter responds.

### Writing style
Plain prose in every file on this branch: no emoji, no decorative symbols, no exclamation marks in documentation. Headings are sentences or short noun phrases. Lists are for parallel items; paragraphs are for reasoning.

### AI-tells pass
Before anything is sent, strip phrasing that reads as machine-written: "the shape of," "it's not X, it's Y" contrasts, "I should say plainly," "rather than guessing," rhetorical triplets, and closing lines that restate the posting back at the company. Plain statements instead.

## Fit Analysis Standards

Use this exact format in `jobs/Similar-Job-Postings.md`:

```markdown
**Fit analysis:**
- **Strength, [category]:** [specific evidence from Profile.md with metrics]
- **Strength, [category]:** [specific evidence from Profile.md with metrics]
- **Gap, [category]:** [honest assessment]
- **Strength, [category]:** [specific evidence from Profile.md with metrics]
```

Always include both strengths and gaps. Honest gap assessment is required. No emoji or symbol markers; the words carry it.

## Workflow: Evaluating New Job Posting

When the user provides a job posting URL or description:

1. **Fetch job details** - Company, title, requirements, compensation, location, post date
2. **Read Profile.md** - Complete file for background context
3. **Calculate fit score** - Use the method in docs/AI-Assistant-Job-Search.md
4. **Write fit analysis** - strengths with specific Profile.md evidence and metrics, honest gaps
5. **Add to jobs/Similar-Job-Postings.md** - Full entry at 75 or above, below-threshold row otherwise, in score-sorted order
6. **Update "Last Updated" date** at top of file
7. **Save the full description** to jobs/descriptions/ when a package is likely

## Notes

- This is a job search repository, not a software project; the checks are `scripts/lint-claims.sh`, `scripts/lint-style.sh`, `scripts/resume-checks.py`, and the two-page rule in `scripts/build-resume.sh`
- Focus is on document generation, fit analysis, and application tracking
- All application materials must be tailored, never generic
- Treat the repository as public unless you know otherwise: no contact details or compensation in anything on the template branch
- Job links expire - verify before applications

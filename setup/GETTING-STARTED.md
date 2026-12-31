# Getting started

This walks through the first hour: inputs, profile, base resume, seed jobs, first sweep, first package. Each step has the exact prompt to use. Nothing here needs to be typed exactly; Claude understands the intent.

## Before you begin

Have these ready:

- Your current resume as a PDF or HTML file.
- The text of your LinkedIn profile, copied into a plain text file: the About section, every experience description, skills, education, certifications, and any projects or publications.
- Two or three job postings that represent what you want, in any field. Postings you would apply to today are better than aspirational ones.
- If you served in the military: you can start from your service records instead of a resume. See "If you are leaving or have left the military" below.
- Claude Code installed.
- Google Chrome, for rendering PDFs. Python 3 is already on macOS and most Linux systems; nothing else needs installing.

Make your own private copy of the repository: on GitHub, open `Daniel085/Job`, click **Use this template**, choose **Create a new repository**, and set it to **Private**. Your profile, tracker, and applications live in that copy.

### If you have never used git

You do not need to type any git commands.

1. Install the Claude desktop app and sign in. Open its **Code** tab.
2. Make the private copy as above.
3. In the Code tab, start a session and say: "Clone my repository [your copy's GitHub URL] into my Documents folder and open it." Claude will ask permission for each step.
4. From then on, Claude commits your work as it goes. When it asks whether to push, say yes; that backs your search up to your private copy on GitHub.

If you prefer clicking to typing, GitHub Desktop can clone the repository too; then open that folder in the Code tab.

## Step 1: Place your inputs (five minutes)

Put the files in `setup/inputs/`:

```
setup/inputs/resume.pdf          (or resume.html)
setup/inputs/linkedin-profile.txt
setup/inputs/additional-info.txt (optional)
```

The folder is git-ignored. Nothing you put there is committed.

`additional-info.txt` is for anything not on the resume or LinkedIn: achievements with numbers you never wrote down, technologies you know but did not list, a departure you want to describe in your own words, or constraints such as "will not relocate." If your resume is a scanned PDF that will not parse, paste its text here.

### If you are leaving or have left the military

A resume and a LinkedIn profile are not required. Put your evaluations, Joint Services Transcript, VMET, award citations, and DD-214 in `setup/inputs/service/` after blacking out your Social Security number and DoD ID (the full list, and what else to redact, is in `setup/inputs/README.md`). Then say:

> Help me set up this job search repository. I served in the [branch] as a [occupation, code]. My records are in setup/inputs/service/.

Claude drafts the profile from the records, then interviews you one assignment at a time in plain language: how many people, how much equipment, what budget, what changed. Your evaluations already hold the evidence; the interview turns it into words a civilian hiring manager reads the way your rater meant them. If you do not know which civilian jobs fit, say so, and Claude will look your occupation up in the O*NET military crosswalk and show you titles to choose from. `docs/Military-Transition.md` explains the whole path, and there are finished example profiles for an Army supply sergeant, a Marine Corps infantry sergeant, a Navy IT petty officer, and an Air Force aircraft maintainer (`examples/Profile-example-veteran*.md`).

## Step 2: Generate your profile (thirty to forty minutes, with the interview)

Open Claude Code in the repository and say:

> Help me set up this job search repository. I've placed my resume and LinkedIn profile in setup/inputs/.

Claude reads the files and asks you about these things:

1. Pay: an acceptable base and a preferred base. These two numbers drive the filters. A posting whose band reaches the preferred number is not marked down; one between the two takes a small deduction; one under the acceptable number is dropped.
2. Location: remote, hybrid, specific cities, and whether any relocation is possible and on what terms.
3. Your three must-haves.
4. Whether to read your GitHub.
5. Your strongest domains, ranked.
6. The job titles and level you are targeting, and any titles that look similar but are not for you.
7. Whether you have formally managed people. Mentoring and leading without the title are worth recording, and the materials will describe them accurately rather than as management.

It then writes `Profile.md` and shows you a summary. The titles go into a second file, `jobs/target-roles.json`, once your seed postings have confirmed them (Step 4). Read the whole file. The sections that matter most:

- Key Achievements. Every number here will be reused in resumes and letters. If a number is wrong or soft, fix it now.
- Areas for Development. Honest gaps make the scoring useful. A profile with no gaps produces scores that mean nothing.
- Most Recent Role. If you are between roles, this is where approved wording for the departure goes. It is used on forms and in interviews, never in a letter.
- Earlier Roles. Two to four lines per older job, with the numbers. Resume bullets for those jobs come only from here.
- Strengths and Unique Differentiators. This is what the letters lead with.

Ask for changes in plain language:

> Add this achievement under Ledgerline: cut time to first successful API call from two days to under an hour.
> The Brightmail title was Senior Product Manager, not Lead.
> Change the preferred base to $230K.

Claude shows each change before applying it. Repeat until the profile is right. It is the only source Claude will use when writing about you, so time spent here is repaid on every package.

Then Claude offers a short interview (about fifteen minutes) on your most recent one or two roles. A resume says what you did; it rarely says what changed because of it, and that is what employers read for. Claude asks one question at a time, the way a good recruiter would: what the situation was, what you did yourself, what changed, and how you knew. A rough figure or "not measured" is a fine answer. Claude never suggests a number, and nothing goes into the profile until you confirm it. You can skip it; the claims review offers it again on each package, as an "Interview me" button next to any resume finding only you can answer, such as a bullet with no number.

## Step 3: Build your base resume (ten minutes)

Say:

> Create my base resume from Profile.md using the example resume's layout.

Claude copies the layout from one of the two example resumes, replaces every line of content with yours, keeps the stylesheet that controls the two-page print layout, and saves the result as `applications/generic/resume-designed.html`. The product-management example (`examples/applications/northwind-platform-pm/`) suits a long record; the accounting one (`examples/applications/alder-creek-accounting-manager/`) uses larger type and has a short tools section. If Chrome is installed, Claude renders the file and confirms two pages; if the content runs long or short, it will propose cuts or additions.

Whether to list tools and systems depends on your field. Accounting, engineering, and clinical postings usually expect it; product-management resumes do better without it. The reasoning is in `templates/resume-template-guide.md`.

## Step 4: Give it seed jobs (five to ten minutes)

> Here are three jobs I'd want: [URL] [URL] [URL]

Claude fetches each posting, scores it against your profile, saves the set to `jobs/Seed-Jobs.md`, and shows you the pattern across them: common titles and level, the technologies most of them name, company size and stage, pay bands, and remote or hybrid. If a seed scores under 75 it will say so; that usually means the seed is a stretch, which is worth knowing before a search is built on it.

Confirm the pattern, or adjust it:

> Yes, search on that.
> Add assistant controller, and leave out anything in tax or audit.

On your yes, Claude saves the titles to `jobs/target-roles.json`. Every search reads that file, including the weekly one that runs without you, so there is one place to change when your search changes.

## Step 5: The first sweep (ten to fifteen minutes)

On your confirmation Claude runs the discovery pass. `scripts/sweep-boards.py` pulls every posting that matches your target titles from the company boards listed in the script; web search and aggregator boards cover companies on other systems. Postings older than sixty days, under your pay floor, or at the wrong level are filtered before scoring. What survives is scored, and the results go into `jobs/Similar-Job-Postings.md`: a status block at the top, a full entry with a fit analysis for each role at or above 75, and a table of the roles that fell short with the reason for each.

The company lists that come with the script are mostly software companies. If your field is elsewhere, tell Claude which employers you care about ("add the hospital systems in Ohio") and it adds their boards, searches their Workday sites, or puts their careers pages on a watchlist.

Expect the first sweep to be the noisiest. Edit the company lists toward your target employers, and the second run will be tighter. The run is logged with its date and filters, and the session-start reminder tells you when the next one is due (every three weeks by default).

Claude reports what it found and asks which roles to package.

## Step 6: The first package (fifteen minutes plus your review)

> Build the [Company] [Role] package.

Claude first shares the job description, says how your record lines up with it, and asks what you would add: experience it did not list, what to lead with, why this company. Answer in a sentence or two, or say "go ahead." Your answer shapes everything that follows.

Then Claude writes four files into `applications/<company-role>/`: a resume tailored from your base, a one-page cover letter, an application checklist with the form fields filled in from your profile, and `claims.json`, the list of everything inferred, combined, or newly worded, with the exact text and where it appears.

Review the claims on the review page. Ask Claude to start it ("open the claims review"), or run it yourself:

```
python3 -I scripts/claims-review/server.py        # then open http://127.0.0.1:8765
```

In the desktop app it opens in the browser pane. Each claim is highlighted in the resume and letter as they will print. Press A to approve, E to edit (your edit is written into the document), R to reject. Fix anything the line-break check flags, and decide each item in the resume checks: fix it, or press Keep as is. If your resume shows no location, you can type one there, or take it from your profile, and press Set as. When nothing is pending, press Render PDFs; both files are built and their page counts checked. You can try the page first on the bundled examples: `python3 -I scripts/claims-review/server.py 8765 examples/applications`.

If you would rather answer in chat, reply by number ("1 and 2 yes. 3: that number was for the whole platform, not my product; say 'the platform's' not 'my'. 4 cut") and Claude applies it the same way. Corrections also go into your profile and the phrase linter. Open the checklist, follow it, and submit. Then tell Claude:

> [Company] is in.

The tracker moves the role to "submitted, awaiting response" with the date.

## After the first hour

You do not need a calendar for the recurring work. Each Claude session starts by saying what is due (the weekly round, follow-ups, a monthly gap study), and `python3 -I scripts/schedule.py install board-sweep` makes the Monday board sweep run on its own. `docs/Running-It.md` explains the schedule and how to change it.

Most of the ongoing work is four requests: "add this job," "run the sweep again," "build the package," and "it's in." Between them, tell Claude when something changes: a new pay floor, a city you would now consider, a role that ended, a recruiter's answer. Each of those updates the rules or the tracker, and the next package reflects it.

## If something goes wrong

**Claude cannot read a posting.** Many careers pages return an empty shell to a plain fetch. Claude will try the board's JSON endpoint or a headless browser; if both fail, paste the posting text into the chat.

**The resume will not fit two pages.** Claude will propose what to cut or add. The usual fixes are fewer bullets on older roles, or a short projects section when the second page is thin.

**A score looks wrong.** The cause is almost always the profile: a missing skill, an achievement without a number, or a gap that is not written down. Fix the profile and ask for a re-score.

**A push fails.** Claude will tell you rather than report success. The commits are safe locally. The usual cause is a GitHub credential that needs reconnecting.

**You want to change direction.** Give new seed jobs and say so. Claude updates `jobs/target-roles.json`; the old tracker entries stay, dated, and the new titles drive the next sweep. The first sweep after a change has no earlier one to compare with, so hiring signals resume the week after.

## Where to read more

- `docs/Running-It.md`: what runs on its own, what is due when, and what always waits for you.
- `docs/Claude-User-Guide.md`: the requests that drive each piece of work, and how to answer the claims list.
- `docs/AI-Assistant-Job-Search.md`: the scoring method with a worked example.
- `CLAUDE.md`: every rule Claude follows here, including the attribution rules.
- `examples/`: two fictional candidates, a product manager and an accountant, with profiles, packages, and a tracker.

---
name: pipeline-dashboard
description: Build or refresh the candidate's pipeline dashboard, a private claude.ai dashboard artifact drawn from jobs/pipeline.csv and jobs/outreach.csv: follow-ups due, packages ready to submit, outreach awaiting a reply, applications per week, the funnel, and answer rates by source, referral, and fit score. Use when the user says "build my dashboard," "make a pipeline dashboard," "update the dashboard," or "refresh the dashboard." Needs the claude.ai artifacts connector with its dashboard type; without it, say so and offer scripts/funnel.py --html instead. Never puts a person's name on the dashboard.
---

# Pipeline dashboard

A page the candidate opens a few times a week. It answers three questions in order: what needs doing now, how the week is going, and what is getting answers. The page itself is `templates/dashboard.html`; this skill stores it in a dashboard artifact and attaches the two CSVs it reads.

The page is not a file to open in a browser. It runs only inside a claude.ai dashboard artifact, which supplies the data, the charts' library, and the look.

## Before building

1. **The data.** `jobs/pipeline.csv` and `jobs/outreach.csv` must exist with the headers in `templates/pipeline-template.csv` and `templates/outreach-template.csv`. If they do not, build them from the tracker and `outreach/log.md` first, or stop and say what is missing. The page reads these columns: from pipeline `id, company, role, score, stage, applied_date, outcome_date, source, referral, package, next_step`; from outreach `id, sent_date, contact_type, company, purpose, replied, next_step`.
2. **No names.** Read both files before uploading. `outreach.csv` describes contacts by type (referral, recruiter, network), never by name; `purpose` and `next_step` must not name a person either. Fix the CSV, not the dashboard. Everyone who can open the dashboard can read the whole of both files, so tell the user that, and that the dashboard starts private to them.
3. **The tools.** Ask the artifacts connector what to start from for a dashboard, and read the dashboard type's own instructions. Where they differ from this skill, they win: they describe the current version of the type.

## Build

1. Create one dashboard artifact from the dashboard type, titled "Job search pipeline".
2. Upload `jobs/pipeline.csv` and `jobs/outreach.csv` to it as files. Each upload returns an address.
3. Write these documents to the dashboard's store in one batch:
   - `dash/meta`: the title and the language.
   - `datasets/roles`: a file source for the pipeline upload (`name` pipeline.csv, `format` csv), titled "Roles evaluated", with a one-sentence description, the time of the upload and where it came from, a note that it is uploaded again from `jobs/pipeline.csv` when a stage changes, and a stale limit of 168 hours.
   - `datasets/outreach`: the same for the outreach upload, titled "Outreach messages".
   - `files/index.html`: the text of `templates/dashboard.html`, unchanged.

   The dataset ids must be exactly `roles` and `outreach`; the page reads them by those names.
4. Read the dashboard's own check of the page. It runs only while someone has the dashboard open, so if there is no report, say that it has not been checked rather than that it works.
5. Record the dashboard's address in the repository's `CLAUDE.md` under Job Tracking, so a later session can find it.

## Refresh

When a stage changes or outreach is logged: update the CSV, upload it again, and point the dataset at the new address with the new time. Leave the old upload in place; earlier versions of the dashboard read it. Tell the user which printed figures moved, old value and new.

## Changing the page

Change `templates/dashboard.html` and store it again, so the repository and the dashboard stay the same. The page is written so that each part has one writer: words known in advance are in the HTML, and scripts fill only the elements marked `data-draw`. Every number comes from a dataset or a declared calculation, so the dashboard can show where it came from; do not add a number worked out on the side.

Rules the page already follows, to keep when changing it: the follow-up limit is 14 days; outreach older than 30 days is collapsed; with more than 5 sources, those with fewer than 3 applications are shown together; the weekly chart shows 12 weeks at most; the screens and interviews table appears only when a role has reached that stage.

## What this skill does not do

It does not share the dashboard, change who can see it, or send anything. It does not edit the tracker or the CSVs beyond what the user asked.

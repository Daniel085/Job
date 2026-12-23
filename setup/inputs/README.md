# Setup Inputs Directory

Place your input files here to begin setup.

## Required Files

A resume and LinkedIn text are the usual starting point. If you served in the military and have neither, skip to item 4: your service records are enough.

### 1. Resume File
**Filename:** `resume.pdf` or `resume.html`

**What to include:**
- Work history with dates
- Skills and technologies
- Education
- Achievements (especially with metrics)

**Formats accepted:**
- PDF (preferred)
- HTML
- If you have trouble with PDF parsing, convert to HTML or use additional-info.txt

### 2. LinkedIn Profile Text
**Filename:** `linkedin-profile.txt`

**How to create:**
1. Go to your LinkedIn profile
2. Copy ALL text from your profile including:
   - About/Summary section
   - All work experience descriptions
   - Skills list
   - Education
   - Certifications
   - Projects or publications (if any)
3. Paste into a plain text file
4. Save as `linkedin-profile.txt`

**Example structure:**
```
About
[Your summary text]

Experience

[Job title]
Company Name · Full-time
Jan 2022 - Present · 3 yrs
[Description]

[Earlier job title]
Previous Company · Full-time
Mar 2019 - Dec 2021 · 2 yrs 10 mos
[Description]

Skills
Financial Reporting · Month-End Close · NetSuite · Excel · ...

Education
University Name
Bachelor of Science - BS, [field]
2015 - 2019
```

### 3. Additional Information (Optional)
**Filename:** `additional-info.txt`

**When to use this:**
- Your resume is hard to parse (scanned PDF, complex formatting)
- You have context not on resume or LinkedIn
- You want to provide specific guidance to Claude

**What to include:**
- Titles you want and do not want: "Accounting manager or assistant controller; nothing in tax"
- Compensation expectations: "$95K acceptable, $108K preferred"
- Location preferences: "Remote only" or "Hybrid within 40 minutes of Columbus"
- Job priorities: "Must-have: a company that makes physical goods, and at least one direct report"
- Tools, licenses, or methods not on the resume: "Active CPA; two years of Sage Intacct"
- Achievements with specific metrics: "Cut the month-end close from eleven days to six"
- Anything clarifying or additional

### 4. Service Records (if you served in the military)
**Folder:** `setup/inputs/service/`

You do not need a resume or a LinkedIn profile to start. If you are leaving or have left the armed forces, your service records hold more evidence than most civilian resumes: who you supervised, what you were accountable for, and what a rater wrote about the result. Put whichever of these you have in `setup/inputs/service/`, as PDFs or text:

| Document | What it gives the profile |
|----------|---------------------------|
| Performance evaluations (NCOER, OER, FITREP, EVAL, CHIEFEVAL, EPB, OPB, Coast Guard EER) | Duty title, dates, number of people supervised, value of equipment, and the rater's statements of results. These are the best evidence you have |
| Joint Services Transcript (JST), or the CCAF transcript for the Air Force and Space Force | Training completed and the college credit recommended for it |
| Verification of Military Experience and Training (VMET, DD Form 2586) | Occupations held, with civilian-language descriptions |
| Award citations and narratives | What was done, in what period, at what scale |
| Training and school certificates, licenses, credentials earned through COOL | Certifications a civilian employer recognizes |
| DD Form 214 | Dates of service, final rank, occupational codes, character of service |

**Before you put a file there, black out what the search does not need:**

- Your Social Security number and DoD ID number, on every page. The DD-214, older evaluations, and orders carry them.
- Your date of birth and home of record.
- On the DD-214: the separation code, reentry code, and narrative reason for separation. No employer needs them, and Claude will not ask for them.
- Anything classified or marked for controlled distribution does not go in this folder at all, redacted or not.

Claude reads these files only to draft your Profile.md. It first runs `python3 -I scripts/scan-identity.py`, which lists any file and line that shows a Social Security number or DoD ID without printing the number; you can run it yourself to check your redactions. A flagged file is not opened until you have replaced the digits with X. A PDF or image cannot be scanned this way: Claude reads it a page at a time and, if a page shows a number, stops on that file, tells you which, and copies nothing from that page.

If you have none of these to hand, say so. Claude will build the profile by interviewing you, and you can add the documents later. To request your records: milConnect (DD-214, VMET), the JST website, or the National Archives for older service.

In `additional-info.txt`, add what the records do not say:

- Your occupational code and branch: "Army, 92Y" or "Navy, LS" or "Air Force, 2T2X1"
- Your security clearance, if any: the level and whether it is current. Nothing about what it was used for
- Whether you are still serving, your separation date, and when your terminal leave starts
- The kind of civilian work you want, or "I do not know yet"; either is a fine place to start

---

## Example Directory Structure

When ready for setup, your `/setup/inputs/` directory should look like:

```
setup/inputs/resume.pdf
setup/inputs/linkedin-profile.txt
setup/inputs/additional-info.txt  (optional)
setup/inputs/service/             (optional: evaluations, JST, VMET, award citations, DD-214, redacted)
```

---

## Next Step

Once your files are in place, tell Claude:

```
"Help me set up this job search repository. I've placed my resume and
LinkedIn profile in /setup/inputs/"
```

Claude will read these files and generate your Profile.md.

---

## Privacy Note

These files are only used locally by Claude to generate your Profile.md. They are NOT committed to git (see `.gitignore`). Redact identity numbers from service records before placing them here (see item 4). Once Profile.md is generated, you can delete these input files if desired.

---

**See `/setup/GETTING-STARTED.md` for complete setup instructions.**

# Leaving the military: the path through this repository

This document is for veterans and service members in transition, and for the people helping them. It describes what the repository does differently when the record is military service, why, and what is not built yet. `CLAUDE.md` carries the binding rules in short form; this is the long form.

## The problem this solves

Many people leaving the armed forces believe they have no experience. They have years of it, and it is better documented than most civilian careers: an evaluation every year that states what they were responsible for, how many people and how much equipment, and what a rater thought of the result. What they lack is the translation. The evaluations are written in terms a civilian hiring manager cannot read, and the habits of service work against a resume: saying "we" for work one person led, calling a hard result "just doing my job," and stating scope by unit name where a civilian needs a number.

The rest of this repository guards against claiming too much. Here the more common error is claiming too little, and it is treated as the same error: words that do not match the evidence. The attribution rule is the weakest verb the evidence supports and no weaker. If an evaluation says someone was responsible for a company's property, the resume does not say they "helped with supply."

## What to bring

A resume and a LinkedIn profile are not required. Service records go in `setup/inputs/service/`, which is never committed. Before Claude reads them, `python3 -I scripts/scan-identity.py` lists any file and line that shows a Social Security number or DoD ID, without printing the number, so it can be blacked out first. `setup/inputs/README.md` lists them; in order of usefulness:

1. Performance evaluations. They are the evidence for nearly everything.
2. Award citations and narratives.
3. The Joint Services Transcript (or the Community College of the Air Force transcript) and the VMET (DD Form 2586).
4. Training certificates, licenses, and credentials.
5. The DD-214, for dates, rank, and occupational codes.

Redact before placing: Social Security number and DoD ID on every page, date of birth, and on the DD-214 the separation code, reentry code, and narrative reason for separation. Nothing classified or under controlled distribution goes in the folder. If Claude sees an identity number in a file it stops and says which file.

With no documents at all, the profile is built from the interview, and the evidence column says "candidate" with the date until documents arrive.

## How the profile is built

1. **Draft from the records.** Each assignment becomes a job in plain words with the official duty title beside it. The "Military Service" section of the profile holds the record in the military's terms: branch, dates, rank, occupation, clearance level and status, and a table of assignments with the people supervised and rated, the property accountable for, and the budget. A cell the records do not support stays blank.
2. **Interview, one assignment at a time.** The `resume-interview` skill has a military-service mode. It asks what a hiring manager would ask, in civilian words: how many people worked for you and for how many did you write the evaluation; what was the property worth and how many items; what did the last inspection find. Every "we" gets one follow-up: what part was yours. A weak verb is checked against the evaluation as carefully as a strong one.
3. **Translate, then confirm.** Every acronym and term goes into the profile's terms table with its plain equivalent. A translation Claude proposes is a draft until the candidate approves it, because a wrong one is a false claim: a battalion is not a "department," and an inspection by a higher headquarters is not an external audit.
4. **Record what must never be written.** The profile has a "Not to be written anywhere" list for operational detail, locations, and anything else the candidate has been told not to discuss. Claude treats it as a hard stop.

There are seven finished profiles, all fictional, each with a full application package beside it:

| Profile | Record | The problem it works through |
|---------|--------|------------------------------|
| `examples/Profile-example-veteran.md` | Army supply sergeant, eight years | A close civilian twin (warehouse and inventory work); translating terms and getting "supervised" and "rated" exact |
| `examples/Profile-example-veteran-marines.md` | Marine Corps infantry sergeant, five years | No civilian twin. The target comes from what the assignments were: supervising 12 people and scheduling training for 175 |
| `examples/Profile-example-veteran-navy.md` | Navy IT petty officer first class, nearly nine years | A job that requires a clearance and a certification; describing work on classified networks without describing the networks |
| `examples/Profile-example-veteran-air-force.md` | Air Force aircraft maintenance technical sergeant, ten years | The work transfers and the civilian license does not; the license status is stated exactly, everywhere |
| `examples/Profile-example-veteran-coast-guard.md` | Coast Guard marine science technician first class, nine years | A small service where scope is not headcount: inspections, findings corrected, cases investigated. The candidate enforced the rules and is applying to the side that has to meet them |
| `examples/Profile-example-veteran-space-force.md` | Space Force technical sergeant, satellite operations, eight years | A service most readers do not know, explained in one clause; a transfer between services written as one record; shift operations in numbers with nothing classified named |
| `examples/Profile-example-guard.md` | Army National Guard sergeant first class, part-time and still serving, with a civilian payroll job | Two records at once. The management evidence is part-time service and is labelled so; the years are never added together |

## Supervising, leading, and rating

Management claims are exact in both directions.

- Supervised people day to day and wrote their evaluations or counselings: "supervised" or "managed," with the number, and the number formally rated stated separately if it differs.
- Led people for a task (a working party, an inventory team, a convoy) without being their supervisor: "led," with the number and the task.
- Trained people: "trained," with the number.

The Army example shows all three for one person: three supervised, one of them rated, ten led for inventories, fourteen trained. Each service draws the lines differently (who writes an evaluation, who only recommends marks, who drafts and who signs), and each example profile says exactly which the candidate did.

Rank is never translated into a civilian title by formula. The plain-words title comes from what the assignment was.

## Finding which civilian jobs fit

"What am I even qualified for?" has a starting answer in public data. The O*NET military crosswalk maps each service's occupational codes to civilian occupations that share duties.

```bash
export ONET_API_KEY=your-key          # free: register at https://services.onetcenter.org/
python3 -I scripts/military-crosswalk.py 92Y --branch army
python3 -I scripts/military-crosswalk.py 92Y --branch army --pick 2,5 --targets jobs/target-roles-draft.json
```

The first command prints related occupations, closest first, with how each matched. The service also lists every occupation in the code's broad group whether or not it shares duties (over 150 for an Army supply specialist); those are counted, not printed, unless you pass `--all`. The candidate chooses; `--pick` then fetches the job titles employers use for each chosen occupation and `--targets` writes a draft target-roles file. Without a key, `--file` reads the CSV inside the military crosswalk download from https://www.onetcenter.org/crosswalks.html (unzip it and pass `milx....csv`), and the same search is at https://www.mynextmove.org/vets/ in a browser. The file lists one to four occupations for a code and nothing else: no ranking by shared duties and no posted job titles, so the web service is the better source when there is a key. An Air Force code written with X for the skill level (2A5X1) matches every level in the file.

Three cautions:

- The crosswalk says where to look. It is never evidence that the candidate did those duties; only the profile is.
- It maps the occupation, not the person. A supply sergeant who spent three years running a budget, or an infantry squad leader who ran a training program, has assignments the code does not describe. Go through the profile's assignments as well and add titles for the work actually done.
- Occupation titles are not posted titles. Read a dozen real postings before saving `jobs/target-roles.json`, and check the company lists in `scripts/sweep-boards.py`, which are mostly software companies.

Seed postings still matter. Two or three postings the candidate would apply to today confirm the titles better than any table.

## Writing the materials

- Plain words for every military term, from the profile's terms table. "U.S. Army" stays. A unit is a type and a size ("a 140-person infantry unit"). A rank appears at most once.
- The official duty title follows the plain-words title on the resume, once: "Supply and Inventory Supervisor (Company Supply Sergeant)."
- Scope in numbers early in each assignment: people, dollars, items.
- The posting's own word is used where the record backs it ("cycle counts" for a cyclic inventory), and each such use is a claim the candidate confirms.
- The letter states what would be new in plain words: no civilian employer yet, a larger team, a commercial system. It does not lean on service as a virtue, and nothing thanks the candidate for serving.
- `scripts/resume-checks.py` lists military acronyms, pay grades, and unit words left in a resume. Each is translated or kept on purpose.
- Last check before sending: read the resume aloud to someone who has never served. Any word they stop on goes in the terms table.

## Licenses

Being qualified in the service is not the same as holding the civilian license, and the difference is the first thing a civilian employer checks. Aircraft mechanics need the FAA certificate, medics and corpsmen need a state or national certification to do clinical work, and drivers need a commercial license. For each one the profile holds a single sentence with the exact status (what has been authorized, what has been passed, what is left, and the planned date), and every resume, letter, and form answer repeats it word for word. A posting that requires the license with no alternative is excluded until it is issued; one that says "or obtained within N months" is a real target with a deduction. The Air Force example works through this.

## Clearance, disclosure, and documents

- A clearance is written as level and status only: "Secret, current." Nothing about what it was used for. A lapsed clearance is written as lapsed. After separation, "current" and "active" are not the same thing to a security office; the candidate confirms the status before a letter uses the posting's word.
- Work on classified systems is described by the work and its scale, never by a system's name, purpose, classification, or layout, and counts are not split by network. In an interview the answer is that the systems cannot be described and the work can. The Navy example's checklist has the wording.
- Whether to self-identify as a protected veteran, and whether to disclose a disability, are the candidate's answers on each form. Both are voluntary. The profile stores no default and the form-filling skills leave those fields alone.
- Disability ratings, medical history, and the reason for separation are never asked about and never recorded.
- A DD-214 is not uploaded with an application. If an employer asks after an offer, send the copy without the separation code.

## Scoring

The method in `docs/AI-Assistant-Job-Search.md` applies, with these readings:

- Years in an assignment are years of experience in the work that assignment was.
- "Or equivalent experience" is met by service that did the work. A degree required with no alternative is a missing requirement.
- A current clearance that the posting requires counts as direct experience with a named requirement.
- Veterans' preference and veteran-hiring programs are noted and never scored.
- "No civilian employer" is not a deduction. Missing commercial software, an industry, or profit-and-loss responsibility are, where the posting asks for them.

Each veteran example's checklist shows a score reached this way; `examples/applications/corvane-systems-administrator/` shows a required clearance scored as a named requirement.

## Still serving

If the separation date is ahead: record it and the terminal leave date in the profile, write the current assignment in the present tense, and say in letters when the candidate is available rather than "available now." Applications are usually worth starting about 90 days before availability; earlier than that, build the profile and the target roles and wait.

## Guard and Reserve

A National Guard or Reserve member usually has two records at once: a civilian job, and part-time service that may carry more responsibility than the job does. A payroll administrator who has never managed anyone at work may supervise six people and write their evaluations one weekend a month.

- The profile leads with the civilian job as "Most Recent Role" and carries the service in "Military Service," marked part-time and, where true, still serving.
- The resume shows both as separate entries with their own dates. The service entry says it is part-time in plain words in its job line, and a mobilization is shown as its own full-time period. A reader must not be able to take eleven part-time years for eleven full-time ones.
- Supervising and rating people part-time is still supervising and rating them, and the materials say so with the numbers. When a posting asks for management experience and the only evidence is part-time service, the letter says that once, plainly, and does not apologize for it.
- Full-time and part-time years are stated separately and never added together. Military leave from the civilian job is shown in that job's line.
- In scoring, the work and its scale count in full. The years do not convert: only full-time periods count toward a posting's "N years," and the entry shows the arithmetic.
- Using current service as evidence shows the reader that the candidate is serving. That is said before drafting; a candidate who would rather not show it leaves the evidence out and the score is recalculated.
- A candidate who is still serving has drill weekends, annual training, and possibly a mobilization ahead. Whether and when to raise that is theirs to decide, and the checklist lists it as a decision. USERRA is the federal law on civilian jobs and military service; this repository names it and gives no legal advice.

`examples/Profile-example-guard.md` and its package show the pattern.

## What is not built yet

- **Federal jobs.** No USAJOBS search, no federal resume pattern, and no handling of veterans' preference documents. Federal applications follow different rules from the two-page private-sector resume here, and those rules have changed recently; they need to be read from OPM's current guidance before anything is built.
- **Cleared-job boards and SkillBridge.** Not swept. Employer careers pages with veteran programs can be added to `jobs/watchlist.txt` by hand.
- **Credential mapping.** The services' COOL sites map occupations to civilian certifications and say what the service will pay for. Not read by any script.
- **A veteran's review.** The seven examples were written from general knowledge of each service. Details such as course lengths, who signs which evaluation, and typical promotion timing have not yet been checked by people who served in each.
- **Reserve components other than the Army National Guard**, and full-time Guard and Reserve jobs (Active Guard Reserve, dual-status technicians), have no example.
- **Military spouses**, whose search has its own shape (gaps from moves, remote work, licensing across states). No example and no rules yet.

## Attribution

The crosswalk script uses O*NET data. This site incorporates information from [O*NET Web Services](https://services.onetcenter.org/) by the U.S. Department of Labor, Employment and Training Administration (USDOL/ETA). The script prints that credit with every result from the web service. This repository includes information from O*NET Web Services and the O*NET Resource Center by the U.S. Department of Labor, Employment and Training Administration (USDOL/ETA), used under the CC BY 4.0 license. O*NET is a trademark of USDOL/ETA. USDOL/ETA has not approved, endorsed, or tested this repository's use of it.

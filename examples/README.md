# Examples Directory

Everything in this directory describes nine fictional candidates: **Jordan Avery**, a product manager, **Riley Marsh**, an accountant, six veterans, one from each of six services, and **Emerson Pike**, who serves part-time in the Army National Guard beside a civilian job. Jordan's set is complete, tracker and sweep data included; Riley's shows how the same pieces look in another field; the veterans' show them for people whose whole record is military service. The companies, products, metrics, links, and people are invented so the examples can show structure and tone without publishing anyone's real record. Do not copy the content; copy the shape.

## What's Here

### Profile-example.md
A complete Profile.md for Jordan:
- All sections from `/templates/Profile-template.md`, filled in
- Quantified achievements with the number and the source
- An honest "Areas for Development" section
- A "Most Recent Role" block with approved reason-for-leaving wording (used on forms and in interviews, never in a letter)
- An "Earlier Roles" block that backs every bullet and figure the example resume uses for the older jobs
- An "Approved Wording and Corrections" log: phrases that were corrected once and must not come back

### Profile-example-accounting.md
The same document for Riley: a licensed profession, one direct report described exactly, tools listed with how well each is known, and gaps that matter in accounting (standard costing, public-company reporting).

### Profile-example-veteran.md
The same document for Casey: eight years in the Army and no civilian employer. Each assignment is written as a job in plain words with the official duty title beside it. A "Military Service" section keeps the record in the military's own terms: an assignments table (people supervised and rated, property, budget, evidence), a table of terms with their plain equivalents, and a list of what must never be written. The corrections log shows a verb raised to meet the evaluation ("helped with supply" became "ran supply and property accountability") next to verbs lowered ("managed $18.4M" became "maintained accountability for"). `docs/Military-Transition.md` explains the path.

### The other veteran profiles, and the Guard profile
Each has the same structure as Casey's and was chosen for a different problem.

| File | Candidate | What it shows |
|------|-----------|---------------|
| `Profile-example-veteran-marines.md` | Devon Reyes, Marine Corps infantry sergeant, five years | The hardest translation: no civilian twin for the occupation. The record still supports a first-line supervisor job through supervising 12 people, scheduling training for 175, and safety. Target roles come from the assignments, not the occupational code |
| `Profile-example-veteran-navy.md` | Morgan Ellis, Navy IT petty officer first class, nearly nine years | A posting that requires a clearance and Security+: the clearance scores as a named requirement. How to write and talk about work on classified networks while describing none of them |
| `Profile-example-veteran-air-force.md` | Taylor Okafor, Air Force aircraft maintenance technical sergeant, ten years | The work transfers and the license does not: the FAA Airframe and Powerplant certificate is not yet held, its status is stated in the same words everywhere, and a posting that requires it with no alternative is excluded |
| `Profile-example-veteran-coast-guard.md` | Rowan Pierce, Coast Guard marine science technician first class, nine years | Scope without headcount: 212 inspections, 388 deficiencies, 187 pollution cases, three people supervised. The candidate enforced the rules as a federal inspector and applies to a company that has to meet them; the letter says what that leaves undone |
| `Profile-example-veteran-space-force.md` | Quinn Halvorsen, Space Force technical sergeant, satellite operations, eight years | A service most readers do not know, explained in one clause. A transfer from the Air Force written as one record. Shift work in numbers (crew, consoles, contacts, anomalies) with no system, orbit, or site named |
| `Profile-example-guard.md` | Emerson Pike, Army National Guard sergeant first class, part-time and still serving; payroll and benefits administrator by day | Two concurrent records. The civilian job has no direct reports; the Guard job supervises six and rates two, part-time, and one mobilization was full-time. The years are stated separately and never added |

### applications/northwind-platform-pm/
One complete application package, the unit this repository works in:
- `resume-northwind-platform-pm.html`: a two-page print-optimized resume. The CSS is the base template; copy this file to `applications/generic/resume-designed.html` and replace the content with yours. No Technical Skills grid and no tag row; the experience bullets carry the evidence.
- `cover-letter-northwind-platform-pm.md`: four short paragraphs (what the posting asks for and the matching record, a second experience, how the candidate works, what they have not done) and a one-line close on availability.
- `application-checklist.md`: the posting facts, the form fields pre-filled, the decisions to make before submitting, and the claims to confirm.
- `claims.json`: every inferred or newly worded claim, with the exact text and file of each place it appears. The claims review page reads it.

### applications/alder-creek-accounting-manager/
The same four files for Riley, applying to the posting in `jobs/descriptions/Alder-Creek-Foods-Accounting-Manager.md`. What differs: larger type for a shorter record, a short "Systems and Tools" section because accounting postings name the software, and a checklist that shows how the score was reached.

### applications/harlow-warehouse-supervisor/
The same four files for Casey, applying to the posting in `jobs/descriptions/Harlow-Building-Products-Warehouse-Operations-Supervisor.md`. What differs: no military term is left untranslated, every translation is a claim to confirm (the job title, "cycle counts," "Army property audits"), one claim records a verb raised to match the evaluation, the letter names four things that would be new, and the checklist leaves the veteran and disability self-identification fields to the candidate.

### applications/tarrow-production-supervisor/, corvane-systems-administrator/, saltmarsh-maintenance-shift-lead/, osprey-narrows-ehs-specialist/, wrenfield-satellite-operations-shift-lead/, and kestrow-hr-manager/
The packages for Devon, Morgan, Taylor, Rowan, Quinn, and Emerson, each against a posting in `jobs/descriptions/`. Read the letters' fourth paragraphs side by side: each names everything that would be new, in plain words.

### jobs/target-roles.json, jobs/target-roles-accounting.json, jobs/target-roles-veteran*.json, and jobs/target-roles-guard.json
The file that tells every search which titles to look for, once for each candidate. Jordan's starts from the built-in `pm` set; Riley's writes the titles out; Casey's started from `scripts/military-crosswalk.py` and was edited down, and the other veterans have one each. In your copy there is one file, `jobs/target-roles.json`.

### jobs/watchlist.txt
The format for careers pages that no board API covers.

### jobs/Similar-Job-Postings.md
Jordan's tracker: a status block at the top, one entry per role at or above the 75 bar with a strengths-and-gaps fit analysis, and a table of below-threshold roles with the reason, so a posting is never re-evaluated by accident.

### jobs/snapshots/, jobs/pipeline.csv, jobs/outreach.csv
Inputs for the insight scripts, consistent with the example tracker: two sweep snapshots three weeks apart (one posting reposted, one closed, one board that did not answer), ten roles in the pipeline at every stage, and six outreach messages (counts only; names stay in `outreach/log.md`). Try them:

```bash
python3 -I scripts/hiring-signals.py --dir examples/jobs/snapshots
python3 -I scripts/pay-bands.py --pipeline examples/jobs/pipeline.csv --snapshot-dir examples/jobs/snapshots --figure 220000
python3 -I scripts/funnel.py --pipeline examples/jobs/pipeline.csv --outreach examples/jobs/outreach.csv
python3 -I scripts/gap-study.py --tracker examples/jobs/Similar-Job-Postings.md --snapshot-dir examples/jobs/snapshots
```

## How to Use These Examples

1. **Setting up your Profile.md?** Read the example closer to your field next to `/templates/Profile-template.md`.
2. **Creating your base resume?** Copy the example resume that suits your record to `/applications/generic/resume-designed.html`, replace every line of content, keep the `<style>` block, and run `scripts/build-resume.sh` to confirm two pages.
3. **Writing a cover letter?** Match the examples' length and their endings. List the claims in `claims.json`, not in the letter.
4. **Building your tracker?** Keep the status block current and keep the below-threshold table; it saves the most time over a long search.

## What Makes These Good Examples

- Every claim about the candidate's role traces to Profile.md, and the verb is the weakest one the evidence supports ("owned the developer-facing surface," not "designed the platform"; "helped the NetSuite consultant design," not "implemented NetSuite").
- A verb is also never weaker than the evidence: where an evaluation names the candidate as responsible, the materials say so ("ran supply and inventory control," not "helped with supply").
- Gaps are stated in the letter in plain words, before an interviewer finds them.
- The letter does not restate the posting back at the company, and it closes on availability rather than enthusiasm.
- The checklist makes the form a ten-minute task.

When you are ready to create your own materials, return to `/setup/GETTING-STARTED.md`.

---
name: resume-interview
description: Interview the candidate the way a good headhunter would, one question at a time, to turn a past role into confirmed evidence (what changed, how it was measured, what was theirs) and fold it into Profile.md. Use when the user says "interview me about X," "let's do the resume interview," "dig into my time at X," or before tailoring when a posting's requirements have no evidence in Profile.md. Two modes: deep (one role, end to end) and targeted (the gaps one posting exposes), plus a military-service variant of deep mode for veterans and transitioning service members ("interview me about my time in the Army," "I don't think I have any experience"). Never invents a number, a verb, or a scope; nothing reaches Profile.md without the candidate's confirmation.
---

# Resume interview

Built November 2026. The ceiling on the resumes is missing evidence, not phrasing: many bullets have no result because Profile.md has none. This skill gets the evidence from the one person who has it, in a way that keeps the attribution rules in CLAUDE.md intact.

## Before the first question

1. Read Profile.md in full, and the CLAUDE.md attribution rules and terminology standards.
2. Pick the mode.
   - **Deep:** one role, end to end. Do this when a role's bullets lack results or a correction is pending (pending claims in a package often point here).
   - **Targeted:** one posting. List its requirements, mark each as backed, thin, or absent in Profile.md, and interview only on thin and absent ones. Five to eight questions.
   - **Queued from the claims review:** a resume-check finding sent with "Interview me" is saved in the package's `claims.json` under `check_decisions` with `"decision": "interview"` and a prompt, and listed in its checklist. Start from those (targeted mode on that package): for a "numbers" finding, read the resume's bullets that contain no digit and take the ones the posting cares about first; for "posting-terms," ask whether the record backs each term. The finding stays decided; what the candidate confirms reaches later packages through Profile.md.
   - **New user:** right after Profile.md is first drafted (setup Step 6 in CLAUDE.md), deep mode on the most recent one or two roles, starting with the achievements that have no result.
   - **Military service:** deep mode, one assignment at a time, newest first, for a candidate whose record is service in the armed forces. Follow "Military service" below as well as "How to ask." Use it at setup when the inputs are service records, and whenever Profile.md has a "Military Service" section whose assignments table has blank cells.
3. Open the notes file `interviews/{role-or-company}-{YYYY-MM-DD}.md` (private, like `network/`). If one exists for the role, resume from its "Open threads" list instead of starting over.
4. Write down, before asking anything, what Profile.md already says about the role and what it explicitly rules out ("Not on the record" lines). Never re-ask a settled point unless the posting needs more detail on it.

## How to ask

- **One question per message.** Short. No preamble, no compliments, no restating the answer back at length.
- **Broad, then narrow.** Open with the role itself ("Walk me through what you owned at X and who you reported to"), then drill down on each thing named.
- **The drill-down ladder,** one rung per question, for each accomplishment:
  1. What was the situation or problem, and why did it matter then?
  2. What did you do, yourself? What did the team, the product, or someone else do?
  3. What changed because of it?
  4. How did you know? What number, date, or before-and-after would your manager cite?
  5. Who could confirm it? Is it public, internal, or confidential?
- **Numbers.** Ask for the number, then accept a range or an order of magnitude and label it ("roughly 20, the candidate's estimate"). Never offer a number for them to agree to, and never round up. "Not measured" is a valid answer; record it.
- **Verbs.** Ask what they did in plain words ("did you write it, review it, or own the decision?") and record the tier: built or designed (sole), helped guide or co-led (shared), documented or presented (exposed). Never suggest a stronger verb.
- **Scope.** Separate product facts from the candidate's role every time ("Is that something the product did, or something you decided?").
- **Confidential and unreleased work.** Ask what can be said in public, and record the approved public phrasing (for example, "designed the call control API (not yet public)").
- **Follow the energy.** If an answer opens something better than the planned next question, follow it and add the planned question to Open threads.
- **Stop points.** About every eight questions, or when a topic closes, show the claim cards gathered so far and ask whether to continue, pause, or confirm.

## Military service

The usual risk in this repository is a verb that claims too much. With a service member it is more often the reverse: "we" for work they led, "helped with" for a section they ran, "just did my job" for an inspection result a civilian manager would put first. Both errors are wrong for the same reason: the words do not match the evidence. The attribution rule is the weakest verb the evidence supports, and no weaker.

Before the first question, also:

1. Run `python3 -I scripts/scan-identity.py` before opening anything in `setup/inputs/service/`. Do not open a file it flags: name the file and line and ask the candidate to replace the digits with X, then scan again. Read the files it marks clean, and Profile.md's "Military Service" section. A file it could not scan is read a page at a time, stopping on that file if a page shows a number. Copy no identity number, separation code, or reentry code anywhere.
2. From each evaluation, list the duty title, the dates, the stated scope (people, equipment value, budget), and each rater statement of a result. These are evidence already on the record; the interview confirms and translates them, it does not re-derive them.
3. Read Profile.md's "Not to be written anywhere" list. If it is empty, the first question of the interview is what belongs on it.

How the asking changes:

- **Ask what a civilian hiring manager would ask, in civilian words.** "How many people worked for you, and for how many did you write the evaluation?" "What was the property you signed for worth, and how many line items?" "What did you spend in a year, and who approved it?" "What did the last inspection find?" Use the candidate's term back to them once so they know you followed, then ask for the plain version: "What would you call a CSDP inspection to someone who has never been in?"
- **"We" gets one follow-up, every time.** "Who is 'we' there? What part was yours: did you decide it, do it, or supervise the people doing it?" Record the answer as the tier. Do not assume either way.
- **Check the weak verb as carefully as the strong one.** When the candidate says "helped" or "assisted" and the evaluation names them as the responsible person, read the evaluation's line back and ask which is accurate. If they supervised and rated people, the record says "supervised" or "managed," with the number rated; CLAUDE.md's rule that management claims are exact cuts both ways. The candidate decides the wording; never talk them up past the document. A specific factual account from the candidate beats the document in either direction ("a mechanic on my team found it; I wrote it up"); a general deflection ("the guys did the work") does not undo a result the evaluation credits to the person who ran the section. Ask what part was theirs until you can tell which you are hearing.
- **Scale, always in numbers a civilian can picture.** People, dollars, items, sites, vehicles, miles, shifts, hours. A unit is described by type and size ("a 130-person infantry company"), not by designation.
- **Rank is not the claim.** Do not translate a rank into a civilian title by formula ("E-7 equals operations manager"). The plain-words title comes from what the assignment was, confirmed by the candidate.
- **Translate, then confirm the translation.** Each acronym or term gets a row in Profile.md's "Terms and their plain equivalents" table, in the candidate's own plain words where they have them. A translation you propose is a draft until they say yes; a wrong one ("battalion" as "department") is a false claim like any other.
- **Training and schools.** For each course on the JST: what it taught that a civilian employer would recognize, how long it ran, and whether it led to a credential that is current. Credit recommendations are recorded as "recommended credit," not as a degree.
- **Never ask about, and never record:** combat actions or casualties, anything classified or operational, medical conditions, disability ratings, or the reason for separation. If the candidate raises one as the context of an accomplishment, record only the accomplishment and ask what may be said in public. If they want a deployment on the resume, it is dates, the publicly stated region, and the job done there.
- **Clearance.** Level and whether it is current, nothing else.
- **"I don't know what I'd do as a civilian."** Do not answer it in the interview. Finish the assignment, then offer `python3 -I scripts/military-crosswalk.py` on their occupational code and go through the titles together (docs/Military-Transition.md).

Claim cards for a military assignment add three lines:

```markdown
- **In the military's words:** the duty title or evaluation line this comes from, quoted
- **Plain words:** the civilian wording, and who proposed it (candidate / Claude, confirmed {date})
- **Scope:** people supervised / people rated / property value and line items / budget, each exact, approximate, or not known
```

When folding into Profile.md, each assignment becomes a job under "Most Recent Role" or "Earlier Roles" in plain words, a row in the assignments table, and rows in the terms table.

## Claim cards

Each piece of evidence becomes a card in the notes file:

```markdown
### C3. Push and SMS channel launch
- **What:** one sentence, in the candidate's words where possible
- **Role:** built / helped guide / documented (quote the answer that set the tier)
- **Result:** exact / approximate (their estimate) / not measured, with the figure
- **Evidence:** who could confirm; public, internal, or confidential; links
- **Public wording:** how it may be said externally, if it differs
- **Status:** draft / confirmed / rejected
```

"Not on the record" answers get a card too, with status `confirmed` and the line to add to Profile.md's ruled-out notes. They prevent the same overreach later.

## Folding into Profile.md

- Show the exact Profile.md edits (section, old line, new line) and wait for a yes, per the Dynamic Profile Updates workflow in CLAUDE.md.
- Write confirmed cards into the role's section with the date and "(candidate, {date})" as the source, the way existing approved wording is recorded.
- If the interview changes a claim in a live package (pending claims in `applications/*/claims.json`), say which claims it settles or changes. Do not edit the package's claims yourself; the candidate decides them in the claims review tool.
- Commit with a message that names the role and the Profile.md sections changed.

## Notes file layout

```markdown
# Interview: {role}, {date}
Mode: deep | targeted ({posting})
## Already on the record
## Ruled out (from Profile.md)
## Transcript (questions and answers, verbatim or close)
## Claim cards
## Open threads
```

The notes name real people and confidential details. They stay in this private repository and are never copied to the public template.

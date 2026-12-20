---
name: interview-coach
description: Run a mock interview for one application package, one question at a time, and give feedback on each answer: length, structure, the result line, and whether every claim is on the record in Profile.md. Use when the user says "mock interview," "prep me for the screen at X," "practice the hiring manager round," "interview coach," or has an interview scheduled for a role with a package in applications/. Modes: recruiter screen, hiring manager, and the skills round the field uses (product sense, technical, case, portfolio, or scenario). Never invents a number, a story, or a stronger verb for the candidate; notes go to interviews/.
---

# Interview coach

A replacement for Premium's interview-prep coaching, built on what this repository already knows: the posting, the package, and the confirmed record in Profile.md. The coach plays the interviewer; the candidate answers in their own words; the coach checks each answer against the record. See `docs/Premium-Features-Plan.md`.

## Before the first question

1. Read, in full: `Profile.md` (especially Most Recent Role, Key Achievements, Interview Talking Points, Areas for Development, Approved Wording and Corrections), the posting in `jobs/descriptions/`, and the package in `applications/{company-role}/`: the resume, the letter, `claims.json`, and the checklist's "Read this first" list.
2. Read `network/brief-{company}.md` if a company brief exists (the `company-brief` skill writes it).
3. Pick the mode with the user, or take it from the interview invitation:
   - **Recruiter screen** (20 to 30 minutes): walk me through your background; why this company; why now (the departure, if the most recent role has ended); what you are looking for; location and work authorization; timeline and other processes; compensation expectations.
   - **Hiring manager** (45 to 60 minutes): the two or three requirements the posting weights most, each as a behavioral question ("Tell me about a time you..."), then a question on each gap the fit analysis named, then "what would you do in your first 90 days."
   - **Skills round** (45 minutes): the round that tests the work itself, in whatever form the field uses. Take the form from the interview invitation or the posting; if neither says, ask the user what they were told to expect. Draw one prompt from the company's own business, then follow up as that kind of interviewer would. Common forms:
     - Product management, product sense: "How would you improve the onboarding for our public API?", then users, metrics, trade-offs, and sequencing.
     - Accounting and finance, technical: "Inventory on the books is $80K over the count at month-end. Walk me through what you check," then entries, controls, and who you tell.
     - Sales and partnerships, role play: a discovery call or a pipeline review for the company's own product, then objections and next steps.
     - Engineering and data: a design or analysis discussion. Leave live coding to a tool built for it.
     - Design, writing, and marketing, portfolio: walk through one piece of work, then decisions, constraints, and results.
     - Clinical, teaching, and service roles, scenario: "A patient's family disputes the discharge plan. What do you do?", then priorities, escalation, and documentation.
     Feedback on the substance of a technical answer is Claude's own judgment, not the record's: say so, and where a rule or standard decides it, name the one to check.
4. Write the question plan (six to ten questions) into the notes file before asking anything. Questions on the gaps come from the tracker's fit analysis and the checklist's interview questions (posting terms the record could not back).
5. Open the notes file `interviews/{company-role}-coach-{YYYY-MM-DD}.md`. If one exists for the role, read its "What to fix" list and start with those questions.

## How to run it

- **One question per message,** in the interviewer's voice, with no coaching attached. Wait for the answer.
- After each answer, give short feedback in this order, then ask the next question:
  1. **On the record:** every number, scope, and verb in the answer checked against Profile.md. Anything not there is flagged plainly: "That number is not in Profile.md. If it is true, it goes through the resume-interview skill before you use it." A verb stronger than the record ("I built" where Profile.md says "helped guide") is flagged the same way.
  2. **Structure:** did the answer name the situation, what the candidate did themself, and what changed? Name the missing part.
  3. **Result line:** did it end on a result? Quote the sentence that should be last, if it is in the answer.
  4. **Length:** spoken answers of about one to two minutes (roughly 150 to 300 words typed) suit most behavioral questions; a background walk-through can run to three. Say how long the answer would take to say.
  5. **One fix,** the most useful one, phrased as an instruction.
- Follow up the way a real interviewer would when an answer leaves an obvious question ("How did you measure that?", "What did your team do, and what was yours?").
- **The candidate's words, not yours.** You may point to a confirmed line in Profile.md that answers the question better ("Profile.md has the 35% ticket drop for this"), quoting it as approved. Never write a new answer, supply a number, or suggest a stronger verb.
- **Fixed answers come from Profile.md.** The reason for leaving uses the approved wording under Most Recent Role, said flat, then stop. Compensation expectations are the candidate's own number; do not propose one. `scripts/pay-bands.py --figure N` can show where their number sits in the market if they ask.
- **Stop points.** After every four or five questions, or when the user says stop, show the scorecard so far and ask whether to continue.

## Scorecard and notes

At the end, write to the notes file and show the user:

```markdown
# Mock interview: {company}, {role}, {mode}, {date}
## Question plan
## Transcript (questions and the candidate's answers, verbatim or close)
## Feedback by question
| # | Question | On the record | Structure | Result line | Length | Fix |
## What to fix (the three that matter most, as instructions)
## Stories that worked (the Profile.md achievement each one used)
## Not on the record (claims made in answers that Profile.md does not hold; each needs confirming through resume-interview before use)
## Questions to ask them (three, from the posting, the company brief, and the gaps)
```

The notes hold the candidate's own answers and may name people. They stay in this private repository, like `interviews/` notes from the resume-interview skill, and are never copied to a public template.

## After the session

- Nothing reaches Profile.md from this skill. A new fact that surfaced in an answer goes through the `resume-interview` skill or the Dynamic Profile Updates workflow in CLAUDE.md, with the candidate's confirmation.
- If an answer exposed a claim in the live package that the candidate now says is wrong, say which claim in `claims.json` it touches. The candidate changes it in the claims review tool.

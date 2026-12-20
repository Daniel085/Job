# Writing style for resumes, cover letters, and form answers

These rules came from a real search: they are what the candidate kept changing when reviewing Claude's drafts. They sit on top of the attribution rules in CLAUDE.md: those decide what may be said, these decide how it reads. Follow them for every resume, cover letter, recruiter message, and form answer.

Before drafting, run `python3 -I scripts/style-examples.py` and read your latest edits from the claims review. Your "now" text is the reference for tone; Claude should match it. Before sending, run `scripts/lint-style.sh` alongside `scripts/lint-claims.sh`. Add your own rules to this file as you edit.

## Sentences

1. **Write what you would say out loud to a hiring manager.** If a sentence needs a second read, split it or rewrite it.
2. **One idea a sentence.** Two clauses hanging off one verb ("learn what X ..., and where Y ...") is a rewrite. For example, "My first step would be to learn what customers are trying to get done that today's products do not reach, and where they struggle to get there" became "I would start with customers: what they are trying to build that the company can't help with yet, and what slows them down."
3. **Name the concrete action, person, or thing,** not an abstraction of it.
4. **Say why a step mattered.** "The gaps went back to the engineers who owned the API so we could improve the spec for both human and machine readers," not "as questions to answer."
5. **Cut detail the reader does not need for the point.** Product specs that belong to the platform (latency, uptime, feature lists) do not describe your work.
6. **Use terms of art correctly.** Discovery is the whole practice of deciding what to build; Jobs-to-be-Done is one lens inside it; Outcome-Driven Innovation is a JTBD-based method. If unsure what a method name means, describe the activity instead.
7. Contractions are fine in letters, messages, and form answers.

## Human, not padded

- **A true, specific detail beats a polished abstraction:** a prototype "built over a weekend," a domain gap softened by "I took accounting as an undergraduate." Use only details you have given.
- **A stated preference is allowed when true:** "the work I enjoy most is 0-to-1."
- **Plain words.** No "passionate," "thrilled," "excited to," "leverage," "unlock," "at the intersection of," "in today's world."
- **AI tells:** no "the shape of," no "it's not X, it's Y" contrasts, no "I should say plainly," no "rather than guessing," no rhetorical triplets, no closing line that restates the posting.

## Credit and scope

- **Name the partners.** "Worked with Product Marketing and Sales on messaging, battle cards, and tracking, helping capture $2M." "Helping" or "helped" when the result was shared.
- **Say what happened, including what did not.** "Recommended an acquisition to speed market entry; it was not completed because the company was itself acquired."
- **Anchor time to a clear start:** "within a year of starting," "beta in under three months and GA in under nine."
- **Label estimates:** "an estimated $100K." Never compare figures that have no shared baseline.
- **Notation:** $2M, $10M (M, never MM).

## Cover letters

- **Gap paragraph:** name what would be new in one plain sentence, then the nearest true experience. No apology.
- **Close:** one sentence on what you would do first, with customers or users as the subject, then the availability line ("I am available now and would welcome a conversation about ..."). Never restate the posting.

## Resumes

- Bullet formula: a true past-tense verb at the weakest supported tier, one accomplishment, about 20 words, ending on the result where the profile has one. Never invent a number.
- **Use the posting's own words where the record backs them.** Some applicant-tracking systems (Workday, iCIMS, Phenom's AI match) rank applicants partly on whether the posting's terms appear. While tailoring, list the posting's key terms; where Profile.md supports one, use the posting's exact word ("authorization" for an OAuth access model you documented, "variance analysis" for the variance notes you write each month). A term the record cannot back stays out and goes on the checklist as an interview question. New wording is a claim, as always. No keyword lists.
- **Keep the template's parse fixes:** bullets as `li::before` content, the name in normal case shown in small caps, education one line each for school, degree, and details (see `templates/resume-template-guide.md`).
- **No location in the resume header.** Location goes in the application form fields only, from `applications/application-profile.json`. The header carries name, email, phone, and links.
- **No bullet whose last line holds only one or two words.** The claims review's "Line breaks" panel flags them; trim a word or two.
- Summary under about 80 words, in sentences that flow into each other rather than a list of facts joined by periods.

## When you ask for a rephrase

Claude offers two or three versions that differ in approach, not just word order, recommends one and says why in a sentence. The claim stays pending until you pick, and your pick goes into the claim history, where `style-examples.py` will show it next time.

## Adding rules

When you edit wording or reject a phrasing, add the lesson here with the date. A phrase that must never return goes into `scripts/lint-style.sh` (style) or `scripts/lint-claims.sh` (a factual correction).

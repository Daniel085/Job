---
name: profile-check
description: Compare the candidate's live LinkedIn profile with Profile.md and the base resume, and list every line that is stale, unsupported, stronger than the record, or missing, with proposed text side by side. Use when the user says "check my LinkedIn profile," "profile check," "is my LinkedIn up to date," quarterly, or after a role ends or Profile.md changes a lot. Requires a browser the user is signed in to (the Claude desktop app's built-in browser). Never edits LinkedIn; the user makes or approves every change.
---

# Profile check

A replacement for Premium's profile writing help, with one difference: every proposed line traces to Profile.md, so the public profile never claims more than the record. See `docs/Premium-Features-Plan.md`.

## Preconditions

1. Browser tools are present (`mcp__Claude_Browser__*` or `mcp__remote-devices__Claude_Browser__*`). If not, say this needs the Claude desktop app and stop.
2. Read `Profile.md` in full (especially Most Recent Role, Approved Wording and Corrections, and any notes on public-profile rules), `applications/generic/resume-designed.html`, and `docs/Writing-Style.md`.
3. Read the last check, `jobs/profile-check-*.md`, if one exists, and start from its open items.

## Read the live profile

Read it as a person would, one page at a time, in a tab of the signed-in browser (`docs/LinkedIn-Workflow.md`): the top card (name, headline, location, open-to-work settings), About, each Experience entry (open "see more"), Skills, Featured, Education, and certifications. Copy the text exactly; do not paraphrase while reading.

## Compare

For each section and each line, mark one of:

- **Matches:** says what Profile.md says, at the same verb tier.
- **Stale:** a date, title, or status that has changed (a role that has ended still shown as current; an old headline).
- **Stronger than the record:** a verb or scope above what Profile.md supports ("built" where the record says "helped guide").
- **Not on the record:** a claim Profile.md does not hold. It may be true; ask, and route it through the `resume-interview` skill before it counts.
- **Missing:** a confirmed achievement in Profile.md that the profile leaves out and the target roles would want.
- **Public-profile rule:** anything Profile.md says should not be public (unreleased work, customer names, internal figures).

## Write

`jobs/profile-check-{YYYY-MM-DD}.md`:

```markdown
# LinkedIn profile check, {date}
## Summary (counts by mark; the three changes that matter most)
## Side by side
| Section | LinkedIn now | Profile.md says | Mark | Proposed text |
## Questions for the candidate (claims to confirm before anything changes)
## Open items (carried to the next check)
```

Proposed text uses the weakest verb the evidence supports and the candidate's own approved wording where it exists (CLAUDE.md, Attribution Rules; `docs/Writing-Style.md`). Headline and About drafts stay within LinkedIn's limits (220 characters for the headline, 2,600 for About).

## Rules

- Never edit the LinkedIn profile, even with approval. Show the side-by-side and the proposed text; the candidate makes every change themself.
- A correction the candidate makes during the check goes into Profile.md's "Approved Wording and Corrections" log, with their confirmation, per the Dynamic Profile Updates workflow in CLAUDE.md.
- The check file quotes the candidate's profile and may name employers and people. It stays in the private repository.
- Run it quarterly, after a role ends, and after a large Profile.md change.

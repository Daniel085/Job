# Alder Creek Foods, Accounting Manager: application checklist

*Fictional example, for a candidate outside product management. The candidate is in `examples/Profile-example-accounting.md`.*

**Apply at:** https://jobs.example.com/alder-creek/accounting-manager (company careers page)
**Description:** `examples/jobs/descriptions/Alder-Creek-Foods-Accounting-Manager.md`
**Salary on posting:** $98,000 - $118,000 base, annual bonus
**Location on posting:** Columbus, Ohio; hybrid, three days on site
**Posted:** January 5, 2026 (checked open January 13)
**Fit score:** 77/100
**Prepared:** January 13, 2026. **Submitted:** not yet

## How the score was reached

| Item | Change | Running total |
|---|---|---|
| Owning and shortening a month-end close: eleven days to six | +20 | 20 |
| Seven years required, nine on the record | +7 | 27 |
| Company that holds inventory: distribution, plus manufacturers as an auditor | +12 | 39 |
| Active CPA (required) | +5 | 44 |
| Audit preparation and controls over payables: both on the record, with numbers | +15 | 59 |
| Excel and NetSuite | +10 | 69 |
| "Experience supervising accounting staff": one direct report since January 2023 where the job has three, so the bottom of the range | +10 | 79 |
| Similar company: goods moving through warehouses | +5 | 84 |
| Standard costing (preferred, not required): audited, never maintained | -7 | 77 |

Band top of $118K clears the preferred $108K, and Columbus hybrid is on the accepted list, so neither changes the score.

## Read this first

1. **The two gaps are in the letter.** A team of three, and standard costing. Do not let an interviewer assume either one.
2. **Still employed.** Ask that Tannery Row not be contacted before an offer. If asked why you are looking, use the wording in the profile ("Most Recent Role") and stop.
3. **Skills section.** This resume has a short "Systems and Tools" section because accounting postings name the software. The product-management example leaves it out on purpose; go by what your field expects.
4. **Question to ask them:** why the close takes ten days now, and what has been tried.

## Files to upload

| Field | File |
|-------|------|
| Resume | `examples/applications/alder-creek-accounting-manager/Riley-Marsh-Resume-Alder-Creek.pdf` (2 pages, letter) |
| Cover letter | `examples/applications/alder-creek-accounting-manager/Riley-Marsh-Cover-Letter-Alder-Creek.pdf` |

## Fields, pre-filled from the profile

| Field | Answer |
|-------|--------|
| Name | Riley Marsh |
| Email | riley.marsh@example.com |
| Phone | 555-010-0142 |
| Location | Columbus, Ohio, United States |
| LinkedIn | https://linkedin.com/in/riley-marsh-example |
| Most recent company / title | Tannery Row Supply, Senior Accountant (May 2021 - Present) |
| CPA license | Ohio, active (2018) |
| May we contact your current employer | No, not before an offer |
| How did you hear | Company careers page |
| Desired salary, if asked | $108K preferred; ask about the bonus first |

## Claims to confirm

Review these in the claims review tool (`scripts/claims-review/`) before rendering PDFs; the tool rewrites the block below.

<!-- claims:start -->

*Maintained by the claims review tool (`scripts/claims-review/`); edit claims there, not here.*

1. **PENDING:** Reconciles inventory every week with the warehouse managers. "every week with the warehouse managers" (resume-alder-creek-accounting-manager.html)
   Source: Profile.md has the weekly reconciliations but does not say who they are done with; confirm the managers take part.
2. **PENDING:** The close was shortened with the same staff. "with the same staff, using a written close calendar" (resume-alder-creek-accounting-manager.html); "from eleven business days to six, with the same staff" (cover-letter-alder-creek-accounting-manager.md)
   Source: Profile.md says "without adding people"; confirm nobody was added or lent to the close during the fourteen months.
3. **PENDING:** Inventory was where most of the close time went. "Most of the time came from inventory" (cover-letter-alder-creek-accounting-manager.md)
   Source: The profile lists three changes and does not rank them. Confirm inventory was the largest.
4. **PENDING:** "A clerk I helped hire". "an accounts payable clerk I helped hire" (cover-letter-alder-creek-accounting-manager.md)
   Source: Profile.md: hired with the Controller. "Helped" is the weaker verb; confirm it is right.

<!-- claims:end -->

## Before submitting

- [ ] Decide the four claims and the resume checks in the claims review tool, then press Render PDFs there.
- [ ] Run `scripts/lint-claims.sh` and `scripts/lint-style.sh`.
- [ ] Read the resume PDF end to end.
- [ ] Open the posting link first; if it is gone, stop.

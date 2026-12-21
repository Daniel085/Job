# Corvane Federal Services, Systems Administrator: application checklist

*Fictional example, for a Navy veteran whose work was on classified networks and whose posting requires a clearance. The candidate is in `examples/Profile-example-veteran-navy.md`; the path is in `docs/Military-Transition.md`.*

**Apply at:** https://jobs.example.com/corvane/systems-administrator (company careers page)
**Description:** `examples/jobs/descriptions/Corvane-Federal-Services-Systems-Administrator.md`
**Salary on posting:** $88,000 - $108,000 base
**Location on posting:** Norfolk, Virginia; on site at the customer's facility, day shift, on-call rotation
**Posted:** January 12, 2026 (checked open January 16)
**Fit score:** 79/100
**Prepared:** January 16, 2026. **Submitted:** not yet

## How the score was reached

| Item | Change | Running total |
|---|---|---|
| Active Top Secret clearance, required to start: Top Secret, current. A clearance the posting requires scores as direct experience with a named requirement | +15 | 15 |
| Windows Server and Active Directory administration: accounts, Group Policy, file and print services for 1,200 users | +17 | 32 |
| Patching, DISA STIGs, and scan remediation: ran the patch cycle (81 percent on time to 97), applied STIGs, remediated ACAS findings | +15 | 47 |
| Service desk tickets and coaching technicians: ran a service desk of about 5,400 tickets a year; median time to close from 3.2 days to 1.4 | +8 | 55 |
| Four years administering required "or equivalent military experience": four at the shore command, plus a year and a half of server duties on the ship under a senior administrator | +5 | 60 |
| Domain: the customer is a Navy command on classified and unclassified networks, which is the whole record | +13 | 73 |
| Leading a shift or small team (preferred): supervised eight technicians for two years and nine months | +10 | 83 |
| Matching seniority: a working administrator, one level under the supervisor job just held | +6 | 89 |
| Security+ CE, required on day one: held, current through March 2027 | +5 | 94 |
| Working PowerShell (required): reads and changes scripts and has written short ones; nothing over about 50 lines | -10 | 84 |
| AWS GovCloud or Azure Government (preferred): a personal AWS account for study, no production use | -3 | 81 |
| ServiceNow and a bachelor's degree (both preferred): a government-built ticket tool; 30 credits toward an associate degree | -2 | 79 |

The years in each Navy assignment count as years of experience in the work that assignment was: the four years on the ship count as IT support, and only the server duties from June 2020 count toward the administrator requirement. The clearance is scored once, as a named requirement the record meets, and not again as a credential; Security+ is the credential. The high school diploma meets the degree requirement. The band top of $108K clears the preferred $100K, and Norfolk on site is on the accepted list, so neither changes the score. Corvane takes part in SkillBridge and says it encourages veterans to apply: noted here, and not scored.

## Read this first

1. **Five things would be new, and all five are in the letter:** a civilian employer and contract work, ServiceNow, PowerShell beyond short scripts, production cloud, and a degree. PowerShell is the one the posting requires. Do not let an interviewer find one that the letter skipped.
2. **When an interviewer asks about the classified work,** say: "They were classified and unclassified Navy networks, and I can't describe them. I can tell you the work." Then give the work and the numbers: Windows Server and Active Directory, monthly patching, STIGs, scan remediation, a service desk for 1,200 users. An interviewer at a cleared contractor expects that answer, and a candidate who describes a system would worry them. Do not confirm a network name, a ship, a command, or a deployment location, even when the interviewer says it first, and even when the interview is in a secure room. The full list is in the profile under "Not to be written anywhere."
3. **Clearance: level and status only.** The resume says "Top Secret security clearance, current." The posting says "active" and the letter uses that word; claim 7 asks you to confirm it with your former command's security office, because you separated in November 2025. If the form asks for an investigation date, further access, or a polygraph, those are yours to answer on the form. They do not go in the resume, the letter, or a message.
4. **Numbers are totals across all networks.** "About 45 servers and 700 workstations" is never split by network, and no inspection score or finding is written. If an interviewer asks for the split, the answer in point 2 applies.
5. **Every Navy term has been put in plain words, with four kept on purpose.** "Leading Petty Officer, IT Division" is the official duty title, once, beside the plain title. "Shore command" and "deployments" stay because Corvane's customer is the Navy. "Senior Sailor of the Quarter" and the medal are named as awarded, each with what it was for. DISA STIGs, ACAS, and DoD 8140 are the posting's own words. `scripts/resume-checks.py` lists no military terms. If an interviewer who served asks, use the Navy's terms; both are true.
6. **If asked why you left the Navy,** use the wording in the profile ("Most Recent Role") and stop.
7. **Question to ask them:** which services move to the cloud first, and who on the team does that work today.

## Files to upload

| Field | File |
|-------|------|
| Resume | `examples/applications/corvane-systems-administrator/Morgan-Ellis-Resume-Corvane.pdf` (2 pages, letter) |
| Cover letter | `examples/applications/corvane-systems-administrator/Morgan-Ellis-Cover-Letter-Corvane.pdf` |

Do not upload a DD-214 unless an offer is made and human resources asks for it, and then send the copy that omits the separation code (the "Member-1" copy, or a redacted Member-4). Do not upload evaluations, award citations, or anything else from the command.

## Fields, pre-filled from the profile

| Field | Answer |
|-------|--------|
| Name | Morgan Ellis |
| Email | morgan.ellis@example.com |
| Phone | 555-010-0183 |
| Location | Virginia Beach, Virginia, United States |
| LinkedIn | https://linkedin.com/in/morgan-ellis-example |
| Most recent employer / title | U.S. Navy, IT Operations Supervisor (Leading Petty Officer, IT Division), February 2023 - November 2025 |
| Supervisor's name and phone, if required | Ask the former division officer before listing them |
| Highest education | High school diploma; 30 college credits |
| Certifications | CompTIA Security+ CE, current through March 2027 |
| Security clearance | Top Secret, current. Nothing further in free text |
| Investigation date, further access, polygraph, if asked | Yours to answer on the form. Not stored here beyond the profile's "last investigation 2022" |
| Citizenship, if asked | Yours to answer on the form; the profile does not store it |
| Have you served in the U.S. military | Yes: U.S. Navy, January 2017 - November 2025, honorable |
| Protected veteran self-identification | Yours to answer on the form; voluntary. Left blank here |
| Disability self-identification | Yours to answer on the form; voluntary. Left blank here |
| On-call availability | Yes |
| How did you hear | Company careers page |
| Desired salary, if asked | $100K preferred |

## Claims to confirm

Review these in the claims review tool (`scripts/claims-review/`) before rendering PDFs; the tool rewrites the block below.

<!-- claims:start -->

*Maintained by the claims review tool (`scripts/claims-review/`); edit claims there, not here.*

1. **PENDING:** Plain-words job title: "IT Operations Supervisor". "IT Operations Supervisor (Leading Petty Officer, IT Division)" (resume-corvane-systems-administrator.html)
   Source: A translation of the official title, Leading Petty Officer, IT Division, proposed by Claude and listed in Profile.md's assignments table. The official title stays beside it. Confirm this is what you would call the job to a civilian manager; "IT Manager" would be too strong, because the division officer and the chief were above you.
2. **PENDING:** "Ran daily operations" of the division: raised from "we ran the help desk". "ran daily operations of an eight-person IT division" (resume-corvane-systems-administrator.html); "Ran daily operations of the IT division at a shore command of 1,200 people" (resume-corvane-systems-administrator.html); "I ran daily operations of the eight-person IT division" (cover-letter-corvane-systems-administrator.md)
   Source: Your own notes said "we ran the help desk" and "helped run the IT shop." The 2024 evaluation says "As Leading Petty Officer, directs daily operations of an 8-Sailor division supporting 1,200 users," so the weaker wording understates the record. The verb was raised to meet the evaluation. It stops at daily operations: the division officer and the chief set priorities and answered for the networks. Confirm.
3. **PENDING:** "Led the division's preparation" for the cyber readiness inspection: raised from "helped get ready". "Led the IT division's preparation for the command's 2023 cyber readiness inspection" (resume-corvane-systems-administrator.html); "I also led the division's preparation for the command's 2023 cyber readiness inspection" (cover-letter-corvane-systems-administrator.md)
   Source: Your notes said "helped get the division ready for the cyber inspection." The 2023 evaluation says "Led division preparation for the command cyber readiness inspection." The verb was raised to meet it. "The command's cyber readiness inspection" is the plain form of Command Cyber Readiness Inspection from Profile.md's terms table, and "the command passed" keeps the result with the command. No score or finding is written. Confirm the verb and the translation.
4. **PENDING:** "Maintained user accounts and patched": lowered from "administered the ship's networks". "Maintained user accounts and patched workstations and servers on classified and unclassified networks serving 300 users" (resume-corvane-systems-administrator.html); "Worked under the division's two senior administrators" (resume-corvane-systems-administrator.html)
   Source: An earlier draft said "administered the ship's networks." Profile.md says the division's chief and a senior petty officer were the administrators and you worked under them, with server duties only from June 2020. The verb was lowered to what the record supports. Confirm it is not now too weak for the last year and a half aboard, which the next bullet covers.
5. **PENDING:** The posting's words "DISA STIGs" and "ACAS scan findings". "Applied DISA STIGs to servers and workstations and remediated ACAS scan findings each week" (resume-corvane-systems-administrator.html); "I applied STIGs and remediated ACAS scan findings each week" (cover-letter-corvane-systems-administrator.md)
   Source: The posting says "Apply DISA STIGs and remediate ACAS scan findings." Profile.md has you applying the security configuration standards and remediating the weekly vulnerability scan findings, and its terms table gives both names. You read scan results; you did not administer the scanner, and the resume does not say you did. Confirm both names may be written and that "each week" is right.
6. **PENDING:** "A two-tier service desk" beside the posting's "tier 2 and tier 3". "Ran a two-tier service desk for 1,200 users" (resume-corvane-systems-administrator.html); "split it into two tiers" (cover-letter-corvane-systems-administrator.md)
   Source: The posting asks for tier 2 and tier 3 ticket work. Profile.md says you split the queue into two tiers; it does not say your tiers match the posting's. The resume says "two-tier" and no more. Confirm the wording, and be ready to say in an interview which of your tickets were tier 2 or tier 3 as Corvane counts them.
7. **PENDING:** The clearance stated as "current" and, in the letter, as "active". "Holds a current Top Secret clearance and CompTIA Security+ CE" (resume-corvane-systems-administrator.html); "Top Secret security clearance, current" (resume-corvane-systems-administrator.html); "an active Top Secret clearance and Security+ CE" (cover-letter-corvane-systems-administrator.md)
   Source: Profile.md records "Top Secret, current." The posting's word is "active," and the letter answers it with "I hold both." You separated in November 2025, so confirm with your former command's security office how the clearance stands today and which word is accurate before this goes out. Level and status only: nothing about access, and nothing about what it was used for.

<!-- claims:end -->

## Before submitting

- [ ] Decide the seven claims and the resume checks in the claims review tool, then press Render PDFs there.
- [ ] Run `scripts/lint-claims.sh` and `scripts/lint-style.sh`.
- [ ] Run `python3 -I scripts/resume-checks.py` on the resume and confirm it lists no military terms, or only ones kept on purpose.
- [ ] Read the resume and the letter once against the profile's "Not to be written anywhere" list. Any line you are unsure of is cut.
- [ ] Confirm the clearance status and the Security+ expiry date are still as written.
- [ ] Read the resume PDF end to end, aloud, to someone who has never served. Any word they stop on goes in the profile's terms table.
- [ ] Open the posting link first; if it is gone, stop.

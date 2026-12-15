# Jordan Avery - Professional Profile

*Fictional example. Every company, product, metric, and person in this file is invented to show what a complete Profile.md looks like. Build yours from `/templates/Profile-template.md` using your own record.*

*Last Updated: January 2026*

---

## Contact Information

- **Name:** Jordan Avery
- **Email:** jordan.avery@example.com
- **Phone:** 555-010-0199
- **LinkedIn:** linkedin.com/in/jordan-avery-example
- **GitHub:** github.com/jordan-avery-example
- **Location:** Portland, Oregon (remote)

---

## Professional Summary

Product manager with eleven years in B2B software, eight on developer-facing API products. Most recently owned the public API and developer portal for Ledgerline, a payments-reconciliation platform used by 2,400 finance teams, taking it from a partner-only integration to a self-serve platform with 900 active API customers. Earlier led the webhooks and events product at Brightmail (email API) through a migration that cut delivery-failure tickets 35%. Works hands-on: prototypes with AI coding tools before writing a PRD, prefers small experiments to big launches, reads API proposals closely, and keeps Architecture in the loop on standards.

---

## Most Recent Role

**Ledgerline, Staff Product Manager, Developer Platform** (March 2023 - December 2025, remote)

Owned the public REST API, webhooks, SDKs in four languages, and developer.ledgerline.example. The reconciliation engine and its data model were designed before Jordan joined; Jordan's work was the surface developers use to reach it.

- Built the developer portal (reference docs and code samples generated from the OpenAPI definition by AI agents and reviewed by the team; Jordan designed the review process, not the API's resource model). The system produces a gap report that names where the definition is ambiguous instead of guessing
- Co-wrote the API design standards with Architecture (RFC 9457 error format, cursor pagination, idempotency keys, deprecation policy); reviewed every API proposal across four engineering teams
- Led the move from partner-only access to self-serve signup: 900 active API customers within fourteen months, 31% of new revenue in 2025 from self-serve
- Prototyped the Ledgerline MCP server so AI agents could query reconciliation state; the prototype became the basis for the 2026 roadmap item

**Reason for leaving (forms and interviews only, never in a letter):** Ledgerline merged its platform and core product teams in December 2025 and the developer-platform PM role was consolidated. The portal and the v2 API shipped before that.

---

## Earlier Roles

What each earlier role's resume bullets draw on. A figure that is not here does not go on a resume.

**Brightmail, Senior Product Manager, Events and Webhooks** (January 2020 - February 2023, Portland, hybrid)

- Owned webhooks, event streams, and the event-replay feature for a transactional email API serving 18,000 sending domains
- Retired a legacy polling endpoint used by 1,100 customers over nine months with no forced cutoff; delivery-failure support tickets fell 35% after the migration
- Shipped signed webhook payloads and event replay
- Ran quarterly customer councils with twelve integrators; the findings became the 2022 events roadmap

**Civic Transit Labs, Product Manager** (June 2017 - December 2019, Seattle)

- Launched an open transit-data API for three regional agencies; 140 registered developers and four production apps in the first year
- Wrote the technical appendices of the data-sharing agreements with agency counsel; set the API's rate-limit and attribution policies
- Built the first developer newsletter and office-hours program; attendance averaged 25 developers a month

**Harborview Software, Associate Product Manager, then Product Manager** (August 2014 - May 2017, Seattle)

- Owned internal reporting tools used by 300 employees, then the customer-facing reporting API
- Reduced report-generation time from hours to minutes by moving to scheduled exports
- Wrote the company's first API changelog and deprecation-notice process

---

## Core Areas of Expertise

### API Product Management
- Public REST APIs, webhooks and events, SDKs, versioning and deprecation
- Developer portals and documentation systems
- API design standards and review (with Architecture)

### Developer Experience and Go-to-Market
- Self-serve onboarding and time-to-first-call
- Partner and reseller developer programs
- Pricing for usage-based API products (one launch; see Areas for Development)

### Domain Expertise
- B2B payments and reconciliation (Ledgerline, three years)
- Transactional email and deliverability (Brightmail, three years)
- Public-sector transit data (Civic Transit Labs, two years)

### Leadership and Collaboration
- Individual contributor throughout; has never formally managed people
- Onboarded and mentored two PMs at Ledgerline; wrote the team's PRD and API-review templates, which the platform group still uses
- Leads cross-functional launches (engineering, support, marketing, legal)

---

## Key Achievements and Metrics

### Scale and Growth
- 900 active API customers within fourteen months of self-serve launch (from 60 partner integrations)
- Developer portal: 40,000 monthly readers; time-to-first-successful-call cut from two days to under an hour

### Revenue and Business Impact
- 31% of Ledgerline's 2025 new revenue arrived through self-serve API signup
- Brightmail webhook migration cut delivery-failure support tickets 35% and retired a legacy polling endpoint used by 1,100 customers

### Innovation
- Ledgerline MCP server prototype (2025), built with AI coding tools in two weeks, demonstrated to the executive team and adopted into the roadmap
- Brightmail "event replay" feature, now the top-cited reason in win reports against the nearest competitor

### Recognition
- Ledgerline Platform Award, 2024
- Brightmail Customer Impact Award, 2021

---

## Technical Skills

### APIs and Integration
- REST, OpenAPI 3.x, webhooks, OAuth 2.0 client credentials, idempotency and retry design
- Postman, Stoplight, Redocly, Readme

### Tools and Platforms
- Linear, Jira, Amplitude, Metabase, Segment
- Claude Code and Cursor for prototyping, used daily; Python and TypeScript for small tools (reads production code, does not ship it)

---

## GitHub Portfolio

- `ledgerline-mcp-prototype` (fork of the public repo): the MCP server prototype described above
- `webhook-replay-demo` (2022): a small Node service showing event replay with signed payloads, used in Brightmail customer councils to explain the design before it shipped
- `reconciliation-notebooks` (2024): Jupyter analysis of 60 partner-integration interviews that set the self-serve launch's eligibility rules

---

## Experience Timeline

| Dates | Company | Title | Focus |
|-------|---------|-------|-------|
| Mar 2023 - Dec 2025 | Ledgerline (remote) | Staff Product Manager, Developer Platform | Public API, portal, SDKs, self-serve |
| Jan 2020 - Feb 2023 | Brightmail (Portland, hybrid) | Senior Product Manager, Events and Webhooks | Webhooks, event replay, legacy migration |
| Jun 2017 - Dec 2019 | Civic Transit Labs (Seattle) | Product Manager | Open transit data API for three regional agencies |
| Aug 2014 - May 2017 | Harborview Software (Seattle) | Associate Product Manager, then Product Manager | Internal tooling, then reporting APIs |

---

## Education and Certifications

### Education
- B.A. Economics, University of Oregon, 2014

### Certifications
- Certified Scrum Product Owner (CSPO), Scrum Alliance

### Writing
- Articles on API deprecation without a cliff and on agent-generated documentation with human review (2024-2025)

---

## Strengths and Unique Differentiators

### Core Strengths
- Has built a developer portal and a self-serve API business end to end
- Payments domain plus deliverability domain: two regulated-adjacent API markets
- Hands-on with AI tooling; demonstrates rather than describes

### Competitive Advantages
- Took one API product from partner-only to self-serve (rare at Staff level)
- Writes API standards with Architecture and can review a proposal line by line

---

## Areas for Development

### People management
Never formally managed PMs. Say so when a posting asks for it; the mentoring record is real but is not management.

### Usage-based pricing
One pricing launch at Ledgerline, designed with Finance. Not a pricing specialist.

### Consumer products
No B2C experience. Postings that center consumer growth loops are a stretch.

---

## Compensation Expectations

### Target Range
- Base: $190K acceptable, $220K preferred (revised January 2026, no current employer)
- A band whose top reaches $220K is not marked down; a top between $190K and $220K takes a small deduction; a top under $190K is excluded

### Considerations
- All bands in the tracker are base salary as stated in the posting; equity separate

---

## Location Preferences

- Current: Portland, Oregon
- Open to: remote (US); Seattle hybrid without relocation; Bay Area only with a relocation premium
- Experience with remote: Ledgerline (fully remote, three years)

---

## Job Search Priorities

### Must-Haves
- Developer-facing product (API, SDK, portal, platform)
- Remote or Portland/Seattle hybrid
- Staff or Principal level, or Senior with a stated path

### High Priority
- B2B SaaS with real revenue (no seed-stage)
- A team that prototypes

### Nice-to-Haves
- Payments or fintech
- Agent or MCP surface on the roadmap

---

## Interview Talking Points

1. **Partner-only to self-serve:** the eligibility rules, the signup flow, and what broke in month three (rate limits). Numbers: 60 to 900 customers, 31% of new revenue.
2. **Docs generated by agents, reviewed by people:** why the review step matters more than the generation step; the gap report the system produces.
3. **Webhook migration at Brightmail:** retiring an endpoint used by 1,100 customers without a cliff; the 35% ticket drop.
4. **How I work with Architecture:** I propose, critique, and review APIs; I do not design the data model alone.
5. **People management, honestly:** mentored two PMs, never managed; here is what I would want from a first management role.

---

## Approved Wording and Corrections

Keep a running list of phrases you have corrected, with the date, so no future draft reintroduces them. Add each to `scripts/lint-claims.sh`.

- "Designed the reconciliation data model" is wrong; it predates Jordan. Say "owned the developer-facing surface" (corrected November 2025).
- "Managed a team of two PMs" is wrong; say "onboarded and mentored two PMs" (corrected November 2025).
- "Wrote the docs" is wrong; the docs were generated by AI agents and reviewed. Say "built the portal" or "published" (corrected December 2025).

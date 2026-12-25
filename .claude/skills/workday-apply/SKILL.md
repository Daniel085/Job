---
name: workday-apply
description: Fill a Workday job application (myworkdayjobs.com) page by page in the built-in browser from applications/application-profile.json, stopping for the user's review before every Save and Continue. Use when the user says "drive the Workday application," "fill out Workday," or shares a myworkdayjobs.com apply link for a role with a package in applications/. Desktop app only. Never signs in, uploads files, answers voluntary disclosures, accepts consents, or submits.
---

# Workday application

Built from a real Workday application, November 2026. Workday tenants share the same front end, so field ids and traps carry over; question pages differ by company.

## Before starting

1. Read `applications/application-profile.json` and the package's `application-checklist.md`. If the package has pending claims, stop: render first. If `applications/application-profile.json` does not exist, build it from `templates/application-profile-template.json`, `Profile.md`, and the user's LinkedIn experience page (month dates come from LinkedIn), and have the user confirm it before any form.
2. Check the profile against the resume about to be uploaded (titles, dates, company names). Raise any mismatch before the form, not after.
3. Open the posting in its own tab with `preview_start` and keep the tab id. Decline non-essential cookies.
4. Click **Apply**, then **Apply Manually**. Never "Autofill with Resume": the parser scrambles fields and is slower to fix than typing.
5. Account creation or sign-in is the user's (passwords and the Terms checkbox). Ask, wait for "signed in."

## Hard rules

- **Stop before every Save and Continue.** List what was entered in a table and wait for the user's go. They may also click it themselves; check the step indicator before acting.
- **Never click by guessed DOM position.** A `querySelector('button')` near a section header hit **Delete** and removed a work entry. Find buttons with `find` (by label) and click by `ref`; for work entries use the "Add" / "Add Another" ref under Work Experience specifically.
- The user does: sign-in, street address, resume and letter upload (the pane has no file-upload tool), voluntary disclosures (ethnicity, gender, veteran, disability), consent checkboxes, the final Submit.
- Desired salary: leave blank when optional.
- **Settle the whole work history before the first save,** contracts and short roles included. Reopening My Experience later can drop saved jobs (see "Reopening My Experience").
- **Never hand over Submit until `__check()` returns no problems on the Review page.** The page before it can look right while the saved copy is missing jobs.
- Never type into a tab that may hold the user's unsaved input without checking the field first.

## Typing into Workday fields

React inputs need real keystrokes. The proven pattern: focus with `javascript_tool`, then `computer` `type`.

Install helpers once per page load:

```js
window.__last = () => { const t=[...document.querySelectorAll('[id^=workExperience-][id$="--jobTitle"]')].pop(); window.__wp=t.id.replace('--jobTitle',''); return window.__wp; };
window.__f = k => { const e=document.getElementById(window.__wp+'--'+k); e.focus(); return k; };
window.__v = () => ['jobTitle','companyName','location','startDate-dateSectionMonth-input','startDate-dateSectionYear-input','endDate-dateSectionMonth-input','endDate-dateSectionYear-input'].map(k=>document.getElementById(window.__wp+'--'+k).value).join(' | ') + ' | desc lines: ' + document.getElementById(window.__wp+'--roleDescription').value.split('\n').length;
```

Per work entry (one `browser_batch`, at most 25 actions): click the Work Experience Add ref, wait 1s, `__last()`, then for each field `__f('<field>')` + `type`. Field suffixes: `jobTitle`, `companyName`, `location`, `startDate-dateSectionMonth-input`, `startDate-dateSectionYear-input`, `endDate-dateSectionMonth-input`, `endDate-dateSectionYear-input`, `roleDescription`. End the batch with `__v()` and compare against the profile.

### Check the work history

Install this block too. Set `__want` from `work_history` in the profile, in form order, with any wording the user approved for this form:

```js
// workday-check:start
window.__want = []; // [{title, company, location, start: 'MM/YYYY', end: 'MM/YYYY' or '' if current, description}]
window.__norm = s => (s || '').replace(/\s+/g, ' ').trim();
window.__read = () => [...document.querySelectorAll('[id^=workExperience-][id$="--jobTitle"]')].map(t => {
  const id = t.id.replace('--jobTitle', '');
  const v = k => { const e = document.getElementById(id + '--' + k); return e ? e.value : ''; };
  const date = k => { const m = v(k + '-dateSectionMonth-input'), y = v(k + '-dateSectionYear-input'); return m || y ? m.padStart(2, '0') + '/' + y : ''; };
  return { id, title: v('jobTitle'), company: v('companyName'), location: v('location'), start: date('startDate'), end: date('endDate'), description: v('roleDescription') };
});
// Run on arriving at My Experience again, before any edit; then __untouched() before handing over the save.
window.__loaded = () => { window.__snap = Object.fromEntries(__read().map(j => [j.id, JSON.stringify(j)])); return Object.keys(window.__snap).length + ' saved entries'; };
window.__untouched = () => window.__snap ? __read().filter(j => window.__snap[j.id] === JSON.stringify(j)).map(j => j.title + ', ' + j.company) : 'Run __loaded() on arrival first';
// Works on My Experience and on Review.
window.__check = () => {
  if (!window.__want.length) return { ok: false, problems: ['__want is empty: set it from the profile'] };
  const onForm = __read(), problems = [];
  let found = onForm.length;
  const differs = (i, what) => problems.push(`Job ${i + 1} (${window.__want[i].company}): ${what} differs`);
  if (onForm.length) {
    window.__want.forEach((w, i) => { const j = onForm[i]; if (!j) return problems.push(`Job ${i + 1} (${w.company}): missing`);
      for (const k of ['title', 'company', 'location', 'start', 'end', 'description']) if (__norm(j[k]) !== __norm(w[k])) differs(i, k); });
  } else {
    const text = document.querySelector('main').innerText.split(/\nEducation\n/)[0];
    const parts = text.split(/Work Experience \d+\n/).slice(1).map(__norm);
    found = parts.length;
    window.__want.forEach((w, i) => { const p = parts[i]; if (!p) return problems.push(`Job ${i + 1} (${w.company}): missing`);
      if (!p.startsWith(`Job Title ${__norm(w.title)} Company ${__norm(w.company)} `)) differs(i, 'title or company');
      if (w.location && !p.includes(` Location ${__norm(w.location)} `)) differs(i, 'location');
      if (!p.includes(w.end ? `From ${w.start} To ${w.end}` : `From ${w.start}`)) differs(i, 'dates');
      if (w.description && !p.endsWith(`Role Description ${__norm(w.description)}`)) differs(i, 'description'); });
  }
  if (found !== window.__want.length) problems.push(`Expected ${window.__want.length} jobs, found ${found}`);
  return { ok: !problems.length, found, problems };
};
// workday-check:end
```

- Before each save of My Experience: `__check()`.
- On Review: `__check()` again. The Review labels were read on one tenant; if every job "differs," read the page before concluding that anything was lost.
- The helpers are gone after a page reload; install them again.

### Reopening My Experience

Seen on one tenant (December 2026): after going back to add a job, each save kept only the entries added or edited since the last save and silently dropped the others. It happened twice. The cause is inferred from what Review showed, and other tenants may differ.

1. Tell the user why the page has to be reopened. Leave the current page only after it is saved: Back with unsaved changes opens "Discard Application?" Close that dialog with its X; never click Discard.
2. On arrival, run `__loaded()` before editing anything.
3. Make the change. Then give every other saved entry a real, harmless edit (a location of "Remote" to "Remote (US)"), or delete it and add it again. Show the user any wording that changes, and update `__want` to match.
4. Edit a saved entry with real keystrokes: select the text, Backspace, check the field is empty, then `type`. Text set by script showed on the page and was not saved.
5. Run `__untouched()`: it must return an empty list. Then run `__check()`.
6. After the user saves through to Review, run `__check()` there before they submit.

### Traps

- **"Back to Job Posting" is not Back.** A script that looked for a button matching /back/ clicked it and discarded the unsaved page. Match the form's own button by its exact label, "Back."
- **Unsaved pages are lost** if the pane closes or the tab leaves the form. Save and Continue is the only checkpoint.

- **Dates:** type month and year into their separate inputs ("04", then "2025"). Typing "042025" into the month box garbles both. A year with no month becomes 2012; every entry needs a month (the profile has them).
- **Clearing a textarea:** `cmd+a` does not select the textarea's text; the retype doubles it. Clear with `e.focus(); e.select()` in `javascript_tool`, then press Backspace, then check `value.length === 0`.
- **Illegal characters** in descriptions: `< > [ ] " { } \`. Strip them before typing (the profile is already clean). The error shows only after Save and Continue.
- **Dropdowns** (`button` with "Select One"): click by ref, wait 1s, then click the option with `[...document.querySelectorAll('[role=option]')].find(o=>o.textContent.trim()==='Yes').click()`. Some open only on a coordinate click; take a screenshot if the option list is empty.
- **Conditional questions:** answering one can insert another (one tenant added a sponsorship question after "authorized: Yes"). Re-read the page after each answer instead of reusing refs.
- **Multiselect prompts** ("How did you hear", Field of Study): click, then drill into categories (Career Websites > Corporate Website). Search lists can lack the value (a degree's exact field may be missing); leave optional ones blank and say so.
- **Entry order** is the order added. Add work history newest first. Deleting one entry and adding it again puts it last; to change the order, delete and add again everything from that point on.

## Page by page

1. **My Information:** how-heard, former employee, name, state, phone type and number from the profile. Address is the user's.
2. **My Experience:** work history (all entries in the profile, newest first), education, websites. Skills and Languages optional; leave blank unless asked. The user uploads the resume (and letter if the field takes two files).
3. **Application Questions:** standard answers from the profile; anything company-specific or unusual goes to the user with a recommendation.
4. **Voluntary Disclosures:** the user's.
5. **Review:** run `__check()`, then read every section back against the profile and the package, attached files included; report differences; the user submits only when nothing is missing.

## After submission

Record it the same day: the package checklist (`**Submitted:**`) and the tracker status block in `jobs/Similar-Job-Postings.md` (count and dated line), then commit.

"""The work-history check in the workday-apply skill, run in Node against a stand-in page."""
import json
import re
import shutil
import subprocess
import unittest
from pathlib import Path

SKILL = Path(__file__).resolve().parents[2] / ".claude/skills/workday-apply/SKILL.md"
NODE = shutil.which("node")

JOBS = [
    {"title": "Controller", "company": "Example Corp", "location": "Remote",
     "start": "04/2022", "end": "", "description": "- Closed the books\n- Ran the audit"},
    {"title": "Accountant", "company": "Sample LLC", "location": "Boise, ID",
     "start": "01/2019", "end": "03/2022", "description": "- Built reports"},
]

STAND_IN = r"""
globalThis.window = globalThis;
let fields = {}, review = '';
const form = jobs => { fields = {}; jobs.forEach((j, i) => {
  const id = 'workExperience-' + (j.id || i + 1), [sm, sy] = j.start.split('/'), [em, ey] = (j.end || '/').split('/');
  const set = (k, v) => { fields[id + '--' + k] = { id: id + '--' + k, value: v }; };
  set('jobTitle', j.title); set('companyName', j.company); set('location', j.location); set('roleDescription', j.description);
  set('startDate-dateSectionMonth-input', String(+sm)); set('startDate-dateSectionYear-input', sy);
  set('endDate-dateSectionMonth-input', em && String(+em)); set('endDate-dateSectionYear-input', ey);
}); };
const onReview = jobs => { fields = {}; review = 'My Experience\nWork Experience\n' + jobs.map((j, i) =>
  `Work Experience ${i + 1}\nJob Title\n${j.title}\nCompany\n${j.company}\nLocation\n${j.location}\nI currently work here\n${j.end ? 'No' : 'Yes'}\nFrom\n${j.start}\n${j.end ? 'To\n' + j.end + '\n' : ''}Role Description\n${j.description}\n`).join('') + '\nEducation\nEducation 1\n'; };
globalThis.document = {
  querySelectorAll: () => Object.values(fields).filter(f => f.id.endsWith('--jobTitle')),
  getElementById: id => fields[id] || null,
  querySelector: () => ({ innerText: review }),
};
"""


@unittest.skipUnless(NODE, "Node is not installed")
class WorkdayCheck(unittest.TestCase):
    def run_js(self, body):
        helper = re.search(r"// workday-check:start\n(.*?)// workday-check:end", SKILL.read_text(), re.S).group(1)
        code = f"{STAND_IN}\n{helper}\nconst jobs = {json.dumps(JOBS)};\n{body}"
        out = subprocess.run([NODE, "-e", code], capture_output=True, text=True, timeout=30)
        self.assertEqual(out.returncode, 0, out.stderr)
        return json.loads(out.stdout)

    def test_complete_history_passes_on_both_pages(self):
        out = self.run_js("__want = jobs; form(jobs); const a = __check(); onReview(jobs);"
                          "console.log(JSON.stringify([a, __check()]))")
        for result in out:
            self.assertEqual(result, {"ok": True, "found": 2, "problems": []})

    def test_job_dropped_by_the_save_is_reported(self):
        for kept in ("jobs.slice(0, 1)", "jobs.slice(1)", "[]"):
            out = self.run_js(f"__want = jobs; onReview({kept}); console.log(JSON.stringify(__check()))")
            self.assertFalse(out["ok"], kept)
            self.assertTrue(any("Expected 2 jobs" in p for p in out["problems"]), kept)

    def test_extra_and_changed_entries_are_reported(self):
        out = self.run_js("__want = jobs.slice(0, 1); onReview(jobs); const extra = __check();"
                          "__want = jobs; onReview([jobs[0], {...jobs[1], start: '01/2012', description: 'x'}]);"
                          "console.log(JSON.stringify([extra, __check()]))")
        self.assertEqual(out[0]["problems"], ["Expected 1 jobs, found 2"])
        self.assertEqual(out[1]["problems"], ["Job 2 (Sample LLC): dates differs", "Job 2 (Sample LLC): description differs"])

    def test_empty_expectation_never_passes(self):
        self.assertFalse(self.run_js("onReview([]); console.log(JSON.stringify(__check()))")["ok"])

    def test_untouched_lists_saved_entries_left_alone(self):
        out = self.run_js("form(jobs); const before = __untouched(); __loaded();"
                          "form([{...jobs[0], location: 'Remote (US)'}, jobs[1], {...jobs[1], id: 9, company: 'New Co'}]);"
                          "console.log(JSON.stringify([before, __untouched()]))")
        self.assertIn("__loaded()", out[0])
        self.assertEqual(out[1], ["Accountant, Sample LLC"])


if __name__ == "__main__":
    unittest.main()

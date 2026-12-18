"""Render waits for the resume checks: each finding is fixed in the resume, kept as is, or sent to the resume interview (claims review server)."""
import importlib.util
import json
import os
import shutil
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
SERVER = os.path.join(HERE, "..", "claims-review", "server.py")

RESUME = """<html><body><h1>Pat Example</h1><p class="summary">Product manager.</p>
<h2>Experience</h2><ul><li>Built the developer portal I ran for the API team</li></ul></body></html>"""


def load_server():
    spec = importlib.util.spec_from_file_location("claims_server", SERVER)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


class CheckGate(unittest.TestCase):
    def setUp(self):
        self.srv = load_server()
        self.tmp = tempfile.mkdtemp()
        self.srv.APPS = self.tmp
        self.pkg = "acme-pm"
        d = os.path.join(self.tmp, self.pkg)
        os.makedirs(d)
        with open(os.path.join(d, "resume-acme-pm.html"), "w") as f:
            f.write(RESUME)
        with open(os.path.join(d, "claims.json"), "w") as f:
            json.dump({"role": "Acme", "claims": []}, f)

    def tearDown(self):
        shutil.rmtree(self.tmp)

    def findings(self):
        return self.srv.resume_checks(self.pkg, self.srv.load(self.pkg))["findings"]

    def test_render_refused_while_a_finding_is_undecided(self):
        self.assertTrue(self.findings(), "the sample resume should produce findings")
        with self.assertRaises(ValueError) as e:
            self.srv.render(self.pkg)
        self.assertIn("resume checks", str(e.exception))

    def test_keep_marks_finding_and_reopen_clears_it(self):
        f = self.findings()[0]
        self.srv.decide_check(self.pkg, f["key"], {"action": "keep"})
        kept = {x["key"]: x["kept"] for x in self.findings()}
        self.assertTrue(kept[f["key"]])
        self.srv.decide_check(self.pkg, f["key"], {"action": "reopen"})
        kept = {x["key"]: x["kept"] for x in self.findings()}
        self.assertIsNone(kept[f["key"]])

    def test_changed_finding_must_be_decided_again(self):
        for f in self.findings():
            self.srv.decide_check(self.pkg, f["key"], {"action": "keep"})
        self.assertTrue(all(x["kept"] for x in self.findings()))
        p = os.path.join(self.tmp, self.pkg, "resume-acme-pm.html")
        with open(p) as fh:
            s = fh.read()
        with open(p, "w") as fh:
            fh.write(s.replace("I ran", "my team and I ran"))
        self.assertTrue(any(not x["kept"] for x in self.findings()))

    def test_interview_decides_a_numbers_finding(self):
        f = next(x for x in self.findings() if x["check"] == "numbers")
        self.assertTrue(f["interview"])
        self.assertIn("applications/acme-pm", f["interview_prompt"])
        self.srv.decide_check(self.pkg, f["key"], {"action": "interview"})
        got = next(x for x in self.findings() if x["key"] == f["key"])
        self.assertTrue(got["kept"])
        self.assertEqual(got["decision"], "interview")
        saved = self.srv.load(self.pkg)["check_decisions"][f["key"]]
        self.assertEqual(saved["decision"], "interview")
        self.assertIn("resume-interview", saved["prompt"])

    def test_interview_refused_for_a_finding_it_cannot_answer(self):
        f = next(x for x in self.findings() if x["check"] == "first-person")
        self.assertFalse(f["interview"])
        with self.assertRaises(ValueError):
            self.srv.decide_check(self.pkg, f["key"], {"action": "interview"})

    def test_checklist_lists_findings_sent_to_the_interview(self):
        p = os.path.join(self.tmp, self.pkg, "application-checklist.md")
        with open(p, "w") as fh:
            fh.write("# Checklist\n\n<!-- claims:start -->\n<!-- claims:end -->\n")
        f = next(x for x in self.findings() if x["check"] == "numbers")
        data = self.srv.decide_check(self.pkg, f["key"], {"action": "interview"})
        self.srv.sync_checklist(self.pkg, data)
        with open(p) as fh:
            s = fh.read()
        self.assertIn("sent to the resume interview", s)
        self.assertNotIn("kept as is", s)

    def test_unknown_finding_cannot_be_kept(self):
        with self.assertRaises(ValueError):
            self.srv.decide_check(self.pkg, "000000000000", {"action": "keep"})


if __name__ == "__main__":
    unittest.main()

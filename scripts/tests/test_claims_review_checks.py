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



class SetLocation(CheckGate):
    """The location finding can be settled from the page: typed, or recalled from the profile."""

    def setUp(self):
        super().setUp()
        self.srv.PROFILE = os.path.join(self.tmp, "Profile.md")
        self.path = os.path.join(self.tmp, self.pkg, "resume-acme-pm.html")
        self.src = RESUME.replace("<h1>Pat Example</h1>", """<header><h1>Pat Example</h1>
    <div class="contact-info">
      555-010-0199 <span>|</span>
      <a href="mailto:pat@example.com">pat@example.com</a>
    </div></header>""")
        with open(self.path, "w") as f:
            f.write(self.src)

    def resume(self):
        with open(self.path) as f:
            return f.read()

    def has_location_finding(self):
        return any(f["check"] == "location" for f in self.findings())

    def checks(self):
        return self.srv.resume_checks(self.pkg, self.srv.load(self.pkg))

    def test_set_change_and_remove(self):
        self.assertTrue(self.has_location_finding())
        self.srv.set_location(self.pkg, {"text": "  Portland,  Oregon "})
        self.assertFalse(self.has_location_finding())
        self.assertIn("Portland, Oregon <span>|</span>\n      555-010-0199", self.resume())
        self.assertEqual(self.checks()["location"]["set"], "Portland, Oregon")
        self.srv.set_location(self.pkg, {"text": "Remote, US"})
        self.assertNotIn("Portland", self.resume())
        self.assertIn("Remote, US", self.resume())
        self.srv.set_location(self.pkg, {"text": ""})
        self.assertEqual(self.resume(), self.src)
        self.assertTrue(self.has_location_finding())
        self.assertNotIn("header_location", self.srv.load(self.pkg))

    def test_text_that_is_not_a_location_changes_nothing(self):
        for bad in ("somewhere nice", "pat@example.com", "<b>Portland</b>, Oregon"):
            with self.assertRaises(ValueError):
                self.srv.set_location(self.pkg, {"text": bad})
        self.assertEqual(self.resume(), self.src)

    def test_a_location_written_by_hand_is_left_alone(self):
        by_hand = self.src.replace("555-010-0199", "Salem, Oregon <span>|</span> 555-010-0199")
        with open(self.path, "w") as f:
            f.write(by_hand)
        for text in ("Portland, Oregon", ""):
            with self.assertRaises(ValueError):
                self.srv.set_location(self.pkg, {"text": text})
        self.assertEqual(self.resume(), by_hand)

    def test_setting_a_location_clears_an_earlier_keep(self):
        f = next(x for x in self.findings() if x["check"] == "location")
        self.srv.decide_check(self.pkg, f["key"], {"action": "keep"})
        self.srv.set_location(self.pkg, {"text": "Toronto, Ontario, Canada"})
        self.assertEqual(self.srv.load(self.pkg)["check_decisions"], {})

    def test_profile_location(self):
        self.assertIsNone(self.srv.profile_location())
        with open(self.srv.PROFILE, "w") as f:
            f.write("## Contact\n- **Location:** Portland, Oregon (remote)\n")
        self.assertEqual(self.srv.profile_location(), "Portland, Oregon")
        form = os.path.join(self.tmp, "application-profile.json")
        with open(form, "w") as f:
            json.dump({"contact": {"state": "Oregon"}}, f)
        self.assertEqual(self.srv.profile_location(), "Portland, Oregon")
        with open(form, "w") as f:
            json.dump({"contact": {"location": "Salem, Oregon, United States"}}, f)
        self.assertEqual(self.srv.profile_location(), "Salem, Oregon")
        with open(self.srv.PROFILE, "w") as f:
            f.write("- **Location:** [City, State]\n")
        os.remove(form)
        self.assertIsNone(self.srv.profile_location())


if __name__ == "__main__":
    unittest.main()

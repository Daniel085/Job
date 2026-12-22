"""Tests for scripts/resume-checks.py, against small inline resumes and the fictional example package.

  python3 -I -m unittest discover -s scripts/tests
"""
import importlib.util
import json
import os
import subprocess
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
SCRIPTS = os.path.dirname(HERE)
ROOT = os.path.dirname(SCRIPTS)
SCRIPT = os.path.join(SCRIPTS, "resume-checks.py")
EXAMPLE = os.path.join(ROOT, "examples", "applications", "northwind-platform-pm", "resume-northwind-platform-pm.html")

spec = importlib.util.spec_from_file_location("resume_checks", SCRIPT)
rc = importlib.util.module_from_spec(spec)
spec.loader.exec_module(rc)

CLEAN = """<html><head><style>p{color:red}</style><title>I am a title</title></head><body>
<header><h1>Pat Lee</h1>
<div class="contact-info">555-010-0100 <span>|</span> <a href="mailto:pat@example.com">pat@example.com</a>
<span>|</span> Portland, OR</div></header>
<section><h2>Professional Summary</h2><p class="summary">Product manager with ten years on API products.</p></section>
<section class="experience"><h2>Professional Experience</h2>
<div class="job"><div class="job-header"><span class="job-title">Product Manager</span></div>
<ul><li>Shipped the v2 API to 40 partners</li><li>Cut support tickets 30%</li></ul></div></section>
<section><h2>Education</h2><div class="edu-details">B.A. Economics, 2014</div></section>
</body></html>"""


def names(found):
    return [f["check"] for f in found]


def one(found, check):
    return [f for f in found if f["check"] == check][0]


class Checks(unittest.TestCase):
    def test_clean_resume_has_no_findings(self):
        self.assertEqual(rc.run(CLEAN), [])

    def test_location(self):
        self.assertIn("location", names(rc.run(CLEAN.replace("<span>|</span> Portland, OR", ""))))
        for loc in ("Remote, US", "Boise Metropolitan Area", "Berlin, Germany"):
            self.assertNotIn("location", names(rc.run(CLEAN.replace("Portland, OR", loc))), loc)

    def test_a_sentence_in_the_header_is_not_a_location(self):
        src = CLEAN.replace("Portland, OR", "Work sample: dev.example.com, the portal Pat built for Acme")
        found = rc.run(src)
        self.assertIn("location", names(found))
        self.assertIn("Header line", one(found, "structure")["items"][0])

    def test_first_person(self):
        src = CLEAN.replace("Shipped the v2 API to 40 partners", "Shipped the v2 API faster than my last one; I led it")
        f = one(rc.run(src), "first-person")
        self.assertIn("2 places", f["message"])
        self.assertEqual(len(f["items"]), 1)  # one line per block, however many pronouns it holds

    def test_first_person_ignores_us_and_initials(self):
        src = CLEAN.replace("Shipped the v2 API to 40 partners", "Shipped the v2 API to 40 US partners, phase II")
        self.assertNotIn("first-person", names(rc.run(src)))

    def test_long_paragraph(self):
        src = CLEAN.replace("Product manager with ten years on API products.", "word " * 41)
        f = one(rc.run(src), "paragraphs")
        self.assertIn("Summary, 41 words", f["items"][0])
        self.assertNotIn("paragraphs", names(rc.run(CLEAN.replace("Product manager with ten years on API products.",
                                                                  "word " * 40))))

    def test_repeated_verb(self):
        src = CLEAN.replace("<li>Cut support tickets 30%</li>",
                            "<li>Built one 1</li><li>Built two 2</li><li>Built three 3</li>")
        self.assertEqual(one(rc.run(src), "verbs")["items"], ["Built, 3 bullets"])

    def test_bullets_without_a_number(self):
        src = CLEAN.replace("Cut support tickets 30%", "Cut support tickets")
        self.assertIn("1 of 2 bullets", one(rc.run(src), "numbers")["message"])

    def test_structure(self):
        src = (CLEAN.replace("<h2>Education</h2>", "<h2>Certifications, Patents &amp; Writing</h2>")
               .replace(">Product Manager<", ">Analyst, then Product Manager<"))
        items = one(rc.run(src), "structure")["items"]
        self.assertEqual(len(items), 2)
        self.assertIn("joins several sections", items[0])
        self.assertIn("two titles", items[1])

    def test_posting_terms(self):
        posting = ("We're hiring. You'll work with coding agents. Coding agents matter. Coding agents test SDKs.\n"
                   "- Deep on auth. Auth flows. Auth design.\n- APIs, APIs, and more APIs for partners.")
        f = one(rc.run(CLEAN, posting), "posting-terms")
        self.assertEqual(f["items"][:2], ["auth (posting 3)", "coding agent (posting 3)"])
        text = " ".join(f["items"])
        self.assertNotIn("api", text)       # the resume says API; plurals match
        self.assertNotIn("we", text)        # contractions are not terms
        self.assertNotIn("agent (", text.replace("coding agent (", ""))  # a word inside a missing phrase is not repeated

    def test_skip_words(self):
        posting = "Acme builds. Acme ships. Acme grows."
        self.assertIn("acme (posting 3)", one(rc.run(CLEAN, posting), "posting-terms")["items"])
        self.assertEqual(rc.run(CLEAN, posting, ["Acme"]), [])


class CommandLine(unittest.TestCase):
    def run_cli(self, *args):
        return subprocess.run([sys.executable, "-I", SCRIPT, *args], capture_output=True, text=True, cwd=ROOT)

    def test_example_resume(self):
        r = self.run_cli(EXAMPLE, "--json")
        self.assertEqual(r.returncode, 0, r.stderr)
        found = json.loads(r.stdout)
        self.assertIn("structure", names(found))
        self.assertTrue(all(set(f) == {"check", "message", "items"} for f in found))

    def test_strict_and_usage(self):
        self.assertEqual(self.run_cli(EXAMPLE, "--strict").returncode, 1)
        self.assertEqual(self.run_cli().returncode, 2)



class MilitaryTerms(unittest.TestCase):
    def found(self, bullet):
        src = CLEAN.replace("<li>Cut support tickets 30%</li>", "<li>%s</li>" % bullet)
        return [f for f in rc.run(src) if f["check"] == "military-terms"]

    def test_a_civilian_resume_has_no_finding(self):
        self.assertEqual(self.found("Cut support tickets 30%"), [])
        with open(EXAMPLE, encoding="utf-8") as f:
            self.assertEqual([x for x in rc.run(f.read()) if x["check"] == "military-terms"], [])

    def test_terms_civilians_use_for_other_things_are_left_alone(self):
        for ok in ("Earned the MOS Excel certification", "Wrote the SOP for the Denver, CO site",
                   "Ran SPC charts; shipped FOB origin", "Moved logs to S3 for the CPO"):
            self.assertEqual(self.found(ok), [], ok)

    def test_every_branch_has_terms_it_knows(self):
        for bullet, term in (("Promoted to Sgt after the JEPES cycle", "Sgt"), ("Served as IT1 and LPO", "IT1"),
                             ("Drafted evaluations for the division officer", "division officer"),
                             ("Upgraded to 7-level as a TSgt", "7-level"), ("Supervised three SrA", "SrA")):
            items = " ".join(self.found(bullet)[0]["items"])
            self.assertIn(term + ",", items, bullet)
        for ok in ("Launched EC2 fleets for three squads", "Ran the IT division; project now underway",
                   "Passed the Level 3 audit at Travis AFB"):
            self.assertEqual(self.found(ok), [], ok)

    def test_coast_guard_space_force_and_guard_terms(self):
        f = self.found("MST1 in charge; logged cases in MISLE; ARNG readiness, IPPS-A actions; "
                       "combat mission ready crew; drilled as an M-day soldier")
        self.assertEqual(len(f), 1)
        for term in ("MST1", "MISLE", "ARNG", "IPPS-A", "combat mission ready", "M-day"):
            self.assertIn(term.lower(), " ".join(f[0]["items"]).lower(), term)
        # Words civilians use for the same things stay.
        self.assertEqual(self.found("Mobilized a project team; led weekend drills; guardian of the release schedule"), [])

    def test_the_veteran_examples_are_clean(self):
        import glob
        pattern = os.path.join(ROOT, "examples", "applications", "*", "resume-*.html")
        resumes = glob.glob(pattern)
        self.assertEqual(len(resumes), 9)
        for path in resumes:
            with open(path, encoding="utf-8") as f:
                self.assertEqual([x for x in rc.run(f.read()) if x["check"] == "military-terms"], [], path)

    def test_acronyms_grades_and_unit_words_are_listed_with_counts(self):
        f = self.found("Served as NCOIC of the S-4 shop for an infantry battalion as an E-6 (MOS 92Y); NCOIC again in 2024")
        self.assertEqual(len(f), 1)
        items = f[0]["items"]
        self.assertIn("NCOIC, 2 places", items)
        self.assertIn("E-6, 1 place", items)
        self.assertIn("S-4, 1 place", items)
        self.assertIn("battalion, 1 place", items)
        self.assertIn("MOS 92Y, 1 place", items)
        self.assertTrue(f[0]["message"].startswith("5 military terms"))


if __name__ == "__main__":
    unittest.main()

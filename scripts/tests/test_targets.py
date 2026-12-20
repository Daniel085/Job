"""Tests for target roles (scripts/targets.py) and the searches that read them, no network.

  python3 -I -m unittest discover -s scripts/tests
"""
import argparse
import glob
import importlib.util
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
SCRIPTS = os.path.dirname(HERE)
ROOT = os.path.dirname(SCRIPTS)
sys.path.insert(0, SCRIPTS)
import targets  # noqa: E402


def load(name):
    spec = importlib.util.spec_from_file_location(name.replace("-", "_"), os.path.join(SCRIPTS, name + ".py"))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def flags(**kw):
    return argparse.Namespace(**dict({"preset": None, "titles": None, "exclude": None, "query": None}, **kw))


class Base(unittest.TestCase):
    def setUp(self):
        self.root = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.root)

    def save(self, spec):
        os.makedirs(os.path.join(self.root, "jobs"), exist_ok=True)
        with open(os.path.join(self.root, "jobs", "target-roles.json"), "w") as f:
            f.write(spec if isinstance(spec, str) else json.dumps(spec))


class Choosing(Base):
    def test_no_file_stops_and_says_how_to_fix_it(self):
        with self.assertRaisesRegex(targets.TargetError, "No target roles set"):
            targets.choose(root=self.root)

    def test_file(self):
        self.save({"titles": ["senior accountant", "accounting manager"], "exclude": ["intern"],
                   "seniority": "senior|manager", "queries": ["senior accountant"]})
        t = targets.choose(root=self.root)
        self.assertTrue(t.matches("Senior Accountant, Revenue"))
        self.assertTrue(t.matches("Accounting Manager"))
        self.assertFalse(t.matches("Accounting Manager Intern"))
        self.assertFalse(t.matches("Senior Product Manager"))
        self.assertEqual(t.queries, ["senior accountant"])

    def test_preset_in_file_with_one_field_changed(self):
        self.save({"preset": "pm", "queries": ["head of product"]})
        t = targets.choose(root=self.root)
        self.assertTrue(t.matches("Senior Product Manager, API"))
        self.assertFalse(t.matches("Product Marketing Manager"))
        self.assertEqual(t.queries, ["head of product"])

    def test_titles_flag_ignores_saved_exclusions(self):
        self.save({"titles": "accountant", "exclude": "sales"})
        self.assertTrue(targets.choose(titles="sales manager", root=self.root).matches("Regional Sales Manager"))

    def test_empty_exclude_drops_nothing(self):
        self.save({"titles": "accountant", "exclude": ""})
        self.assertTrue(targets.choose(root=self.root).matches("Accountant"))
        self.assertTrue(targets.choose(exclude="", root=self.root).matches("Accountant"))

    def test_bad_files(self):
        for spec, message in (("{", "not valid JSON"), ("[]", "one JSON object"), ({}, "titles"), ({"titles": ""}, "titles"),
                              ({"titles": "("}, "regular expression"), ({"preset": "nurse"}, "unknown preset"),
                              ({"titles": "x", "queries": "x"}, "queries")):
            self.save(spec)
            with self.assertRaisesRegex(targets.TargetError, message):
                targets.choose(root=self.root)

    def test_template_and_examples_load(self):
        files = [os.path.join(ROOT, "templates", "target-roles-template.json")]
        files += glob.glob(os.path.join(ROOT, "examples", "jobs", "target-roles*.json"))
        self.assertEqual(len(files), 3)
        for p in files:
            with open(p) as f:
                t = targets.build(json.load(f))
            self.assertTrue(t.queries, p)
            for q in t.queries:  # what is typed into a search box must survive the title filter
                self.assertTrue(t.matches_senior(q), (p, q))

    def test_preset_queries_pass_their_own_filter(self):
        for name in targets.PRESETS:
            t = targets.build({"preset": name})
            for q in t.queries:
                self.assertTrue(t.matches_senior(q), (name, q))


class Searches(Base):
    def test_snapshot_folder(self):
        sweep = load("sweep-boards")
        base = os.path.join(self.root, "jobs", "snapshots")

        def folder(**kw):
            a = flags(**kw)
            return sweep.snapshot_folder(a, targets.choose(a.preset, a.titles, a.exclude, self.root), self.root)

        self.assertEqual(folder(preset="pm"), os.path.join(base, "pm"))  # nothing saved: a one-off
        self.save({"preset": "pm"})
        self.assertEqual(folder(), base)
        self.assertEqual(folder(preset="pm"), base)  # the same filter as the saved one
        self.assertEqual(folder(preset="gtm"), os.path.join(base, "gtm"))
        self.assertEqual(folder(titles="nurse"), os.path.join(base, "custom"))

    def test_workday_plan(self):
        wd = load("workday-search")
        target, queries = wd.plan(flags(query=["welder"]), self.root)
        self.assertIsNone(target)
        self.assertEqual(queries, ["welder"])
        with self.assertRaises(SystemExit):
            wd.plan(flags(), self.root)
        self.save({"titles": "accountant"})
        with self.assertRaises(SystemExit):  # titles but nothing to type into the search box
            wd.plan(flags(), self.root)
        self.save({"titles": "accountant", "queries": ["senior accountant"]})
        self.assertEqual(wd.plan(flags(), self.root)[1], ["senior accountant"])

    def test_no_targets_stops_every_search(self):
        """In a copy with no targets file, each search stops before touching the network."""
        shutil.copytree(SCRIPTS, os.path.join(self.root, "scripts"), ignore=shutil.ignore_patterns("tests", "__pycache__"))
        for rel in ("jobs/watchlist.txt", "Connections.csv"):
            os.makedirs(os.path.dirname(os.path.join(self.root, rel)), exist_ok=True)
            open(os.path.join(self.root, rel), "w").close()
        for cmd in (["sweep-boards.py", "o.json"], ["careers-watch.py"], ["workday-search.py", "a:b:c"],
                    ["contact-companies.py", "Connections.csv", "o.json"], ["mobius-search.py", "o.json"]):
            r = subprocess.run([sys.executable, "-I", os.path.join("scripts", cmd[0])] + cmd[1:],
                               capture_output=True, text=True, cwd=self.root)
            self.assertNotEqual(r.returncode, 0, cmd)
            self.assertIn("No target roles set", r.stderr, cmd)


if __name__ == "__main__":
    unittest.main()

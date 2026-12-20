"""Tests for the coverage scripts (untracked.py, check-boards.py, careers-watch.py), no network.

  python3 -I -m unittest discover -s scripts/tests
"""
import csv
import datetime as dt
import importlib.util
import json
import os
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
SCRIPTS = os.path.dirname(HERE)
ROOT = os.path.dirname(SCRIPTS)
EX = os.path.join(ROOT, "examples", "jobs")


def load(name):
    spec = importlib.util.spec_from_file_location(name.replace("-", "_"), os.path.join(SCRIPTS, name + ".py"))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


class Untracked(unittest.TestCase):
    def setUp(self):
        self.u = load("untracked")
        self.row = next(csv.DictReader(open(os.path.join(EX, "pipeline.csv"))))

    def test_no_date_window(self):
        """A posting published before any window still shows if the tracker lacks it."""
        postings = [
            {"company": "NewCo", "title": "PM, Developer Experience", "url": "https://jobs.ashbyhq.com/newco/1",
             "date": "2026-12-03", "location": "Remote, US", "remote": True, "comp": "", "source": "ashby"},
            {"company": self.row["company"], "title": "Another title", "url": self.row["link"] + "?utm=x",
             "date": "2026-12-10", "location": "Remote", "remote": True, "comp": "", "source": "greenhouse"},
            {"company": self.row["company"] + " Inc.", "title": self.row["role"], "url": "https://elsewhere/1",
             "date": "2026-12-10", "location": "Remote", "remote": True, "comp": "", "source": "mobius"},
            {"company": "OldCo", "title": "Senior PM", "url": "https://x/old", "date": "2026-08-01",
             "location": "Remote", "remote": True, "comp": "", "source": "lever"},
            {"company": "OfficeCo", "title": "Senior PM", "url": "https://x/office", "date": "2026-12-11",
             "location": "Chicago, IL", "remote": None, "comp": "", "source": "lever"},
        ]
        urls, pairs = self.u.tracked_sets(os.path.join(EX, "pipeline.csv"), None)
        rows = self.u.untracked(postings, urls, pairs, dt.date(2026, 12, 13))
        by = {r["company"]: r["tags"] for r in rows}
        self.assertEqual(by["NewCo"], ["ok"])
        self.assertNotIn(self.row["company"], by)            # matched on link, query string ignored
        self.assertNotIn(self.row["company"] + " Inc.", by)  # matched on company and title
        self.assertEqual(by["OldCo"], ["stale"])
        self.assertEqual(by["OfficeCo"], ["not-remote"])
        self.assertEqual(rows[0]["company"], "NewCo")         # "ok" rows first

    def test_cli_reads_snapshots(self):
        snap = os.path.join(EX, "snapshots", sorted(os.listdir(os.path.join(EX, "snapshots")))[-1])
        r = subprocess.run([sys.executable, "-I", os.path.join(SCRIPTS, "untracked.py"), snap,
                            "--pipeline", os.path.join(EX, "pipeline.csv"),
                            "--tracker", os.path.join(EX, "Similar-Job-Postings.md"), "--today", "2026-01-12"],
                           capture_output=True, text=True, cwd=ROOT)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("not in the tracker", r.stdout)


class CheckBoards(unittest.TestCase):
    def test_classify_and_edit(self):
        cb = load("check-boards")
        dead, partial = cb.classify({"lever:kong": "no board", "greenhouse:kong": "no board",
                                     "ashby:plaid": "3 matching roles", "lever:plaid": "no board",
                                     "greenhouse:stripe": "0 matching roles"})
        self.assertEqual(dead, ["kong"])
        self.assertEqual(partial, {"plaid": ["lever"]})
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, "s.py")
            open(p, "w").write('GREENHOUSE = """stripe kong\n"""\nASHBY = """plaid\n"""\nLEVER = """kong plaid\n"""\n')
            cb.edit_lists(p, {("ashby", "kong")}, {("greenhouse", "kong"), ("lever", "kong")})
            src = open(p).read()
        self.assertIn('GREENHOUSE = """stripe\n"""', src)
        self.assertIn('ASHBY = """plaid kong\n"""', src)
        self.assertIn('LEVER = """plaid\n"""', src)


class CareersWatch(unittest.TestCase):
    def test_titles_on_page(self):
        cw = load("careers-watch")
        page = ('<a href="/jobs/1">Senior Product Manager, API</a><a href="/jobs/2">Product Marketing Manager</a>'
                '<a href="https://x/3"><span>Staff Product Manager</span></a><a href="/about">About us</a>')
        got = cw.titles_on(page, "https://co.example/careers", cw.targets.build({"preset": "pm"}))
        self.assertEqual(got, [("Senior Product Manager, API", "https://co.example/jobs/1"),
                               ("Staff Product Manager", "https://x/3")])

    def test_watchlist_parse(self):
        cw = load("careers-watch")
        self.assertEqual(cw.read_watchlist(os.path.join(EX, "watchlist.txt")),
                         [("Lumen Ledger", "https://jobs.example.com/lumen-ledger")])


if __name__ == "__main__":
    unittest.main()

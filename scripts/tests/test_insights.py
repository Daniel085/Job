"""Tests for the insight scripts, run against the fictional data in examples/jobs/.

  python3 -I -m unittest discover -s scripts/tests
"""
import csv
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
sys.path.insert(0, SCRIPTS)
import jobdata as jd  # noqa: E402


def run(script, *args):
    r = subprocess.run([sys.executable, "-I", os.path.join(SCRIPTS, script), *args],
                       capture_output=True, text=True, cwd=ROOT)
    if r.returncode != 0:
        raise AssertionError(f"{script} failed: {r.stderr}")
    return r.stdout


class Parsing(unittest.TestCase):
    def test_bands(self):
        self.assertEqual(jd.parse_band("$195,000 - $245,000 base + equity"), (195000, 245000))
        self.assertEqual(jd.parse_band("$185K – $230K • Offers Equity"), (185000, 230000))
        self.assertEqual(jd.parse_band("$160K-$200K; New York hybrid; Dec 20"), (160000, 200000))
        self.assertEqual(jd.parse_band("$210,000"), (210000, 210000))
        self.assertIsNone(jd.parse_band("$85/hr"))
        self.assertIsNone(jd.parse_band("not shown"))
        self.assertEqual(jd.parse_band("$5,000 signing bonus; $150,000 - $180,000"), (150000, 180000))

    def test_levels(self):
        self.assertEqual(jd.level("Director of PM, Developer Platform"), "Director and above")
        self.assertEqual(jd.level("Head of Product"), "Director and above")
        self.assertEqual(jd.level("Principal Product Manager, SDKs"), "Principal")
        self.assertEqual(jd.level("Group Product Manager"), "Staff or Group")
        self.assertEqual(jd.level("Sr. Product Manager, Checkout"), "Senior")
        self.assertEqual(jd.level("Product Manager, Payouts"), "No level in title")
        self.assertEqual(jd.level("CFO"), "Director and above")
        self.assertEqual(jd.level("Senior Accountant"), "Senior")
        self.assertEqual(jd.level("Accounting Manager"), "No level in title")

    def test_dates(self):
        self.assertEqual(str(jd.parse_date("January 6, 2026")), "2026-01-06")
        self.assertEqual(str(jd.parse_date("Dec 20", 2025)), "2025-12-20")
        self.assertIsNone(jd.parse_date("soon"))

    def test_tracker(self):
        entries = jd.parse_tracker(os.path.join(EX, "Similar-Job-Postings.md"))
        full = [e for e in entries if not e["below"]]
        below = [e for e in entries if e["below"]]
        self.assertEqual([e["score"] for e in full], [81, 76])
        self.assertEqual(full[0]["company"], "Northwind Payments")
        self.assertEqual(full[0]["compensation"], "$195,000 - $245,000 base + equity")
        self.assertIn(("pricing", full[0]["gaps"][1][1]), full[0]["gaps"])
        self.assertEqual([e["score"] for e in below], [62, 48, 40])
        self.assertTrue(below[0]["reason"].startswith("Leads a team"))


class HiringSignals(unittest.TestCase):
    def test_example_snapshots(self):
        with tempfile.TemporaryDirectory() as tmp:
            out_csv = os.path.join(tmp, "signals.csv")
            md = run("hiring-signals.py", "--dir", os.path.join(EX, "snapshots"), "--csv", out_csv)
            rows = {(r["company"], r["url"].rsplit("/", 1)[-1]): r["status"] for r in jd.read_csv(out_csv)}
        self.assertEqual(rows[("northwind", "staff-pm-platform-apis")], "reposted")
        self.assertEqual(rows[("northwind", "staff-pm-platform-apis-2025")], "closed")
        self.assertEqual(rows[("northwind", "pm-payouts")], "new")
        self.assertEqual(rows[("meridiancloud", "director-pm-devplatform")], "closed")
        self.assertEqual(rows[("northwind", "sr-pm-checkout")], "open")
        # quillstack's board errored in the newer sweep: its posting is not counted as closed
        self.assertNotIn(("quillstack", "principal-pm-sdks"), rows)
        self.assertIn("did not answer: 1 (greenhouse:quillstack)", md)
        self.assertIn("Open 60 days or more", md)

    def test_another_opening(self):
        a = {"date": "2026-02-01", "boards": {"greenhouse:acme": "1"}, "jobs": [
            {"ats": "greenhouse", "company": "acme", "title": "Staff PM, API", "url": "u1", "first_published": "2026-01-20"}]}
        b = {"date": "2026-02-15", "boards": {"greenhouse:acme": "2"}, "jobs": a["jobs"] + [
            {"ats": "greenhouse", "company": "acme", "title": "Staff PM, API", "url": "u2", "first_published": "2026-02-10"}]}
        with tempfile.TemporaryDirectory() as tmp:
            for s in (a, b):
                with open(os.path.join(tmp, s["date"] + ".json"), "w") as f:
                    json.dump(s, f)
            out_csv = os.path.join(tmp, "s.csv")
            run("hiring-signals.py", "--dir", tmp, "--csv", out_csv)
            status = {r["url"]: r["status"] for r in jd.read_csv(out_csv)}
        self.assertEqual(status, {"u1": "open", "u2": "another"})


class PayBands(unittest.TestCase):
    def test_example(self):
        md = run("pay-bands.py", "--pipeline", os.path.join(EX, "pipeline.csv"),
                 "--snapshot-dir", os.path.join(EX, "snapshots"), "--figure", "220000")
        self.assertIn("13 posted base ranges", md)  # 10 pipeline rows + 3 snapshot-only postings
        self.assertIn("| Senior | 5 | $160K | $195K | $200K | $205K | $210K |", md)
        self.assertIn("at or above the top of 7 (54%)", md)

    def test_tracker_only(self):
        md = run("pay-bands.py", "--pipeline", "none", "--no-snapshot",
                 "--tracker", os.path.join(EX, "Similar-Job-Postings.md"))
        self.assertIn("5 posted base ranges", md)


class Funnel(unittest.TestCase):
    def test_example(self):
        with tempfile.TemporaryDirectory() as tmp:
            html_path = os.path.join(tmp, "f.html")
            md = run("funnel.py", "--pipeline", os.path.join(EX, "pipeline.csv"),
                     "--outreach", os.path.join(EX, "outreach.csv"), "--html", html_path)
            with open(html_path, encoding="utf-8") as f:
                page = f.read()
        self.assertIn("| Applied | 5 |", md)
        self.assertIn("| Answered | 3 |", md)
        self.assertIn("| not referred | 4 | 2 | 50% | 1 | 25% | 12 |", md)
        self.assertIn("| referral | 2 | 2 | 100% | 2 |", md)
        self.assertTrue(page.startswith("<!DOCTYPE html>"))
        self.assertIn("<svg", page)

    def test_closed_without_application_is_not_applied(self):
        head = open(os.path.join(ROOT, "templates", "pipeline-template.csv")).read().strip()
        rows = ["a,Acme,PM,80,closed,2026-01-01,,,sweep,,,,yes,no,,,,",
                "b,Bolt,PM,80,closed,2026-01-01,2026-01-03,,sweep,,,,yes,no,,,,"]
        with tempfile.TemporaryDirectory() as tmp:
            p = os.path.join(tmp, "pipeline.csv")
            with open(p, "w") as f:
                f.write(head + "\n" + "\n".join(rows) + "\n")
            md = run("funnel.py", "--pipeline", p, "--outreach", os.path.join(tmp, "none.csv"))
        self.assertIn("| Applied | 1 |", md)


class GapStudy(unittest.TestCase):
    def test_example(self):
        md = run("gap-study.py", "--tracker", os.path.join(EX, "Similar-Job-Postings.md"),
                 "--snapshot-dir", os.path.join(EX, "snapshots"), "--term", "pricing=pricing|monetization")
        study, _, filters = md.partition("Search filters")
        self.assertIn("| pricing | 2 |", study)
        self.assertIn("| band | 3 |", filters)
        self.assertNotIn("| band |", study)


def write_snaps(tmp, snaps):
    for s in snaps:
        with open(os.path.join(tmp, s["date"] + ".json"), "w") as f:
            json.dump(s, f)


def snap(date, *jobs, filt=None):
    s = {"date": date, "boards": {"greenhouse:acme": "ok"},
         "jobs": [{"ats": "greenhouse", "company": "acme", "title": t, "url": u, "first_published": fp} for t, u, fp in jobs]}
    if filt:
        s["filter"] = filt
    return s


class ReviewRegressions(unittest.TestCase):
    """Cases from the independent review of the first version."""

    def statuses(self, tmp, *args):
        out_csv = os.path.join(tmp, "out.csv")
        run("hiring-signals.py", *args, "--csv", out_csv)
        return {r["url"]: r["status"] for r in jd.read_csv(out_csv)}

    def test_old_new_relative_paths_ignore_later_snapshots(self):
        with tempfile.TemporaryDirectory(dir=ROOT) as tmp:
            write_snaps(tmp, [
                snap("2026-01-01", ("PM A", "a", "2025-12-20")),
                snap("2026-01-15", ("PM A", "a", "2025-12-20"), ("PM B", "b", "2026-01-10")),
                snap("2026-02-01", ("PM A", "a", "2025-12-20"), ("PM C", "c", "2026-01-25")),
                snap("2026-03-01", ("PM C", "c", "2026-01-25"), ("PM D", "d", "2026-02-20")),
            ])
            rel = os.path.relpath(tmp, ROOT)
            st = self.statuses(tmp, "--old", f"{rel}/2026-01-15.json", "--new", f"{rel}/2026-02-01.json")
        self.assertEqual(st, {"a": "open", "c": "new", "b": "closed"})

    def test_two_new_links_same_title_after_a_close(self):
        with tempfile.TemporaryDirectory() as tmp:
            write_snaps(tmp, [
                snap("2026-01-01", ("Staff PM, API", "old", "2025-12-01")),
                snap("2026-01-15", ("Staff PM, API", "n1", "2026-01-10"), ("Staff PM, API", "n2", "2026-01-12")),
            ])
            st = self.statuses(tmp, "--dir", tmp)
        self.assertEqual(st, {"n1": "reposted", "n2": "another", "old": "closed"})

    def test_two_new_links_same_title_fresh(self):
        with tempfile.TemporaryDirectory() as tmp:
            write_snaps(tmp, [snap("2026-01-01"),
                              snap("2026-01-15", ("PM X", "x1", "2026-01-10"), ("PM X", "x2", "2026-01-11"))])
            st = self.statuses(tmp, "--dir", tmp)
        self.assertEqual(st, {"x1": "new", "x2": "another"})

    def test_different_filters_refused(self):
        with tempfile.TemporaryDirectory() as tmp:
            write_snaps(tmp, [snap("2026-01-01", ("PM A", "a", ""), filt={"preset": "pm", "titles": "pm"}),
                              snap("2026-01-15", filt={"preset": "gtm", "titles": "sales"})])
            r = subprocess.run([sys.executable, "-I", os.path.join(SCRIPTS, "hiring-signals.py"), "--dir", tmp],
                               capture_output=True, text=True)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("different title filters", r.stderr)

    def test_changed_filter_compares_the_titles_both_keep(self):
        """An edited filter must not stop the report, or make a newly dropped title look closed."""
        with tempfile.TemporaryDirectory() as tmp:
            write_snaps(tmp, [
                snap("2026-01-01", ("Product Manager A", "a", ""), ("Product Manager B", "b", ""),
                     ("Director of Production", "p", ""), filt={"preset": "pm", "titles": "product", "exclude": ""}),
                snap("2026-01-15", ("Product Manager A", "a", ""), ("Product Manager C", "c", ""),
                     ("Program Lead", "l", ""), filt={"preset": "pm", "titles": r"product(?!ion)|program", "exclude": ""}),
            ])
            st = self.statuses(tmp, "--dir", tmp)
            md = run("hiring-signals.py", "--dir", tmp)
        self.assertEqual(st, {"a": "open", "b": "closed", "c": "new"})
        self.assertIn("left out: 1 from 2026-01-01, 1 from 2026-01-15", md)

    def test_ashby_remote(self):
        cases = [
            ({"isRemote": True, "workplaceType": "Hybrid", "location": "San Francisco"}, False),
            ({"isRemote": False, "workplaceType": "OnSite", "location": "New York"}, False),
            ({"isRemote": True, "workplaceType": "Remote", "location": "San Francisco"}, True),
            ({"isRemote": None, "workplaceType": None, "location": "Remote (US)"}, True),
            ({"isRemote": None, "workplaceType": None, "location": "Austin"}, False),
            ({"isRemote": True, "location": "Austin"}, True),
            ({"isRemote": True, "workplaceType": "Hybrid", "location": "San Francisco",
              "secondaryLocations": [{"location": "United States, Remote"}]}, True),
        ]
        for posting, want in cases:
            self.assertIs(jd.ashby_remote(posting), want, posting)

    def test_company_name_matches_slug(self):
        md = run("hiring-signals.py", "--dir", os.path.join(EX, "snapshots"), "--company", "Northwind Payments")
        self.assertIn("| northwind | 3 |", md)

    def test_tracker_variants(self):
        text = """# Tracker 2026

| Rank | Company | Role | Score |
|---|---|---|---|
| 1 | Acme | Staff PM, API | 88 |

### 1. Staff PM, API (Fit Score: 88/100)
- **Company:** Acme
**Compensation**: $180,000-220,000
* **Gap, pricing:** none on record

#### Senior PM — Fit score: 80/100
**Company:** Beta Co

| Role | Company | Comp / location | Score | Why |
|---|---|---|---|---|
| Director, Platform | Gamma | $230K-$300K; remote | 60 | manages PMs |
"""
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "t.md")
            with open(path, "w", encoding="utf-8") as f:
                f.write(text)
            e = jd.parse_tracker(path)
        self.assertEqual([(x["title"], x["score"], x["below"]) for x in e],
                         [("Staff PM, API", 88, False), ("Senior PM", 80, False), ("Director, Platform", 60, True)])
        self.assertEqual(e[0]["company"], "Acme")
        self.assertEqual(jd.parse_band(e[0]["compensation"]), (180000, 220000))
        self.assertEqual(e[0]["gaps"], [("pricing", "none on record")])
        self.assertEqual(e[2]["detail"], "$230K-$300K; remote")

    def test_band_variants(self):
        cases = {
            "$160,000-200,000": (160000, 200000),
            "$160k-200k": (160000, 200000),
            "$180-220K": (180000, 220000),
            "USD 180,000 - 220,000": (180000, 220000),
            "$1,000,000 in funding raised; $200K-$250K": (200000, 250000),
            "$150K base, $300K OTE": (150000, 150000),
            "CA$150,000 - CA$190,000": None,
            "Contractors $60/hour; salary $170,000 - $210,000": (170000, 210000),
        }
        for text, want in cases.items():
            self.assertEqual(jd.parse_band(text), want, text)

    def test_sweep_money_keeps_ranges(self):
        import importlib.util
        spec = importlib.util.spec_from_file_location("sweep", os.path.join(SCRIPTS, "sweep-boards.py"))
        m = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(m)
        self.assertEqual(jd.parse_band(m.money("Salary $160,000-200,000 plus equity")), (160000, 200000))
        self.assertEqual(jd.parse_band(m.money("$150K base, $300K OTE")), (150000, 150000))

    def test_level_reads_leading_part(self):
        self.assertEqual(jd.level("Senior Product Manager, Group Payments"), "Senior")
        self.assertEqual(jd.level("Senior Product Manager, Principal Investments"), "Senior")
        self.assertEqual(jd.level("Product Manager, Chief of Staff Office"), "No level in title")
        self.assertEqual(jd.level("Product Management, Director"), "Director and above")

    def test_remote_rule(self):
        self.assertEqual(jd.remote_rule("Not remote; Austin, TX"), "on-site")
        self.assertEqual(jd.remote_rule("Remote, US", False), "on-site")
        self.assertEqual(jd.remote_rule("Austin, TX", True), "remote")

    def test_pay_bands_no_double_count_with_tracker(self):
        md = run("pay-bands.py", "--pipeline", os.path.join(EX, "pipeline.csv"),
                 "--snapshot-dir", os.path.join(EX, "snapshots"), "--tracker", os.path.join(EX, "Similar-Job-Postings.md"))
        self.assertIn("13 posted base ranges", md)

    def test_gap_skip_is_whole_word(self):
        text = """## Run, January 2026

### D1. Staff PM, Payments. Fit score: 80/100
**Company:** Acme
- **Gap, payments domain:** none
- **Gap, compliance:** none
- **Gap, band:** under the preference
"""
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "t.md")
            with open(path, "w", encoding="utf-8") as f:
                f.write(text)
            md = run("gap-study.py", "--tracker", path, "--no-snapshot")
        study, _, filters = md.partition("Search filters")
        self.assertIn("| payments domain |", study)
        self.assertIn("| compliance |", study)
        self.assertIn("| band |", filters)


class SweepSnapshot(unittest.TestCase):
    def test_snapshot_option_present(self):
        r = subprocess.run([sys.executable, "-I", os.path.join(SCRIPTS, "sweep-boards.py"), "--help"],
                           capture_output=True, text=True)
        self.assertIn("--snapshot-dir", r.stdout)
        self.assertIn("--no-snapshot", r.stdout)


if __name__ == "__main__":
    unittest.main()

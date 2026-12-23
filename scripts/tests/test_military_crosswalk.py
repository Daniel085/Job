"""Tests for scripts/military-crosswalk.py. No network: the web service is replaced by canned responses
shaped like its published schema, and the file reader runs on small CSVs written here.

  python3 -I -m unittest discover -s scripts/tests
"""
import importlib.util
import io
import json
import os
import re
import subprocess
import sys
import tempfile
import unittest
import urllib.error

HERE = os.path.dirname(os.path.abspath(__file__))
SCRIPTS = os.path.dirname(HERE)
SCRIPT = os.path.join(SCRIPTS, "military-crosswalk.py")

spec = importlib.util.spec_from_file_location("military_crosswalk", SCRIPT)
mc = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mc)
sys.path.insert(0, SCRIPTS)
import targets  # noqa: E402

SEARCH = {
    "start": 1, "end": 3, "total": 3,
    "military_match": [{"branch": "army", "code": "92Y", "title": "Unit Supply Specialist (Army - Enlisted)",
                        "active": True}],
    "career": [
        {"href": "x", "code": "43-5071.00", "title": "Shipping, Receiving, & Inventory Clerks", "tags": {},
         "match_type": "keyword"},
        {"href": "x", "code": "43-5081.00", "title": "Stockers & Order Fillers", "tags": {"bright_outlook": True},
         "match_type": "most_duties", "preparation_needed": "First term", "pay_grade": "E1"},
        {"href": "x", "code": "11-3071.00", "title": "Transportation, Storage, & Distribution Managers",
         "tags": {}, "match_type": "some_duties", "preparation_needed": "Long term", "pay_grade": "E7"},
    ],
}
CAREER = {"code": "11-3071.00", "title": "Transportation, Storage, & Distribution Managers", "tags": {},
          "also_called": [{"title": "Warehouse Manager", "summary": True},
                          {"title": "Distribution Center Manager", "summary": True},
                          {"title": "Logistics Manager", "summary": False}],
          "what_they_do": "Plan, direct, or coordinate transportation, storage, or distribution activities.",
          "on_the_job": [], "contents": []}


class Response(io.BytesIO):
    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False


def opener(seen):
    def open_(req, timeout=0):
        seen.append(req)
        body = SEARCH if "/veterans/military" in req.full_url else CAREER
        return Response(json.dumps(body).encode())
    return open_


class Api(unittest.TestCase):
    def test_request_carries_the_key_in_a_header_only(self):
        seen = []
        mc.from_api("92Y", "army", "secret-key", opener=opener(seen))
        req = seen[0]
        self.assertTrue(req.full_url.startswith("https://api-v2.onetcenter.org/veterans/military?"))
        self.assertIn("keyword=92Y", req.full_url)
        self.assertIn("branch=army", req.full_url)
        self.assertNotIn("secret-key", req.full_url)
        self.assertEqual(req.get_header("X-api-key"), "secret-key")

    def test_reads_matches_and_ranks_closest_first(self):
        military, careers = mc.from_api("92Y", "army", "k", opener=opener([]))
        self.assertEqual(military[0]["title"], "Unit Supply Specialist (Army - Enlisted)")
        order = [c["match"] for c in mc.ranked(careers, 10)]
        self.assertEqual(order, ["most_duties", "some_duties", "keyword"])
        self.assertTrue(mc.ranked(careers, 10)[0]["bright_outlook"])
        self.assertEqual(len(mc.ranked(careers, 2)), 2)

    def test_missing_optional_fields_do_not_break(self):
        def open_(req, timeout=0):
            return Response(json.dumps({"start": 1, "end": 1, "total": 1,
                                        "career": [{"code": "1", "title": "T", "tags": {}}]}).encode())
        military, careers = mc.from_api("ZZ", "all", "k", opener=open_)
        self.assertEqual(military, [])
        self.assertEqual(careers[0]["match"], "crosswalk")

    def test_also_called_reads_objects(self):
        seen = []
        titles, what = mc.also_called("11-3071.00", "k", opener=opener(seen))
        self.assertEqual(titles[:2], ["Warehouse Manager", "Distribution Center Manager"])
        self.assertTrue(seen[0].full_url.endswith("/veterans/careers/11-3071.00/"))
        self.assertTrue(what.startswith("Plan"))

    def test_web_service_results_carry_its_credit_and_file_results_do_not(self):
        api = [{"code": "1", "title": "T", "match": "most_duties", "preparation": "", "pay_grade": "", "bright_outlook": False}]
        self.assertIn("incorporates information from O*NET Web Services (https://services.onetcenter.org/)",
                      mc.report("92Y", "army", [], api, {}))
        self.assertNotIn("This site incorporates", mc.report("92Y", "army", [], [dict(api[0], match="file")], {}))

    def test_long_tail_without_shared_duties_is_counted_not_listed(self):
        def c(match, n):
            return [{"code": f"{match}{i}", "title": "T", "match": match, "preparation": "", "pay_grade": "",
                     "bright_outlook": False} for i in range(n)]
        shown, hidden = mc.closest(c("most_duties", 7) + c("some_duties", 3) + c("crosswalk", 30), total=165)
        self.assertEqual((len(shown), hidden), (10, 155))
        self.assertIn("155 more", mc.report("92Y", "army", [], shown, {}, hidden))
        # A short tail stays, and so does a list with no shared duties at all.
        self.assertEqual(len(mc.closest(c("some_duties", 5) + c("crosswalk", 5), total=10)[0]), 10)
        self.assertEqual(len(mc.closest(c("crosswalk", 30), total=30)[0]), 30)

    def test_branch_is_not_repeated_when_the_title_names_it(self):
        text = mc.report("0311", "marine_corps", [{"branch": "marine_corps", "code": "0311",
                         "title": "Rifleman (Marine Corps - Enlisted)", "active": True}], [], {})
        self.assertNotIn("(marine corps)", text)

    def test_bad_key_says_what_to_do(self):
        def open_(req, timeout=0):
            raise urllib.error.HTTPError(req.full_url, 401, "Unauthorized", {}, io.BytesIO(b"{}"))
        with self.assertRaises(mc.CrosswalkError) as e:
            mc.from_api("92Y", "army", "bad", opener=open_)
        self.assertIn("ONET_API_KEY", str(e.exception))


CSV_A = ("Military Crosswalk\n\nSVC,MOC,MOC Title,O*NET-SOC Code,O*NET-SOC Title\n"
         "A,92Y,Unit Supply Specialist,43-5081.00,Stockers and Order Fillers\n"
         "A,92Y,Unit Supply Specialist,43-5071.00,\"Shipping, Receiving, and Inventory Clerks\"\n"
         "A,92Y,Unit Supply Specialist,43-5081.00,Stockers and Order Fillers\n"
         "N,92Y,Something Else,11-1011.00,Chief Executives\n"
         "A,11B,Infantryman,33-9032.00,Security Guards\n")
CSV_B = "branch,military_code,military_title,civilian_title\narmy,92y,Unit Supply Specialist,Warehouse Supervisor\n"


# The layout of the O*NET download (milx0724.csv), with invented rows.
WIDE_HEAD = ("SVC,MPC,MOC,MOC_TITLE,DODOCC,DODOCC_TITLE,STATUS,SOC1,SOC2,SOC1_TITLE,SOC2_TITLE,"
             "ONET1,ONET2,ONET1_TITLE,ONET2_TITLE\n")
CSV_WIDE = (WIDE_HEAD +
            "N,E,IT,Information Systems Technician,115000,Wrong Title,A,15-1244,49-2011,x,y,"
            "15-1244.00,49-2011.00,Network Administrators,Machine Repairers\n"
            "Y,O,IT,Military Observer,-,-,A,,,,,,,,\n"
            "S,O,IT,A Navy Subspecialty,-,-,A,,,,,11-1011.00,,Chief Executives,\n"
            "N,E,IT,Old Navy Title,-,-,O,,,,,43-9011.00,,Computer Operators,\n"
            "F,E,2A551,Maintenance Journeyman,-,-,O,,,,,49-3011.00,,Aircraft Mechanics,\n"
            "F,E,2A571,Maintenance Craftsman,-,-,A,,,,,49-1011.00,,Supervisors of Mechanics,\n"
            "F,E,2A531,Maintenance Apprentice,-,-,A,,,,,49-3011.00,,Aircraft Mechanics,\n")


def write(text, name="x.csv"):
    d = tempfile.mkdtemp()
    p = os.path.join(d, name)
    with open(p, "w", encoding="utf-8") as f:
        f.write(text)
    return p


class File(unittest.TestCase):
    def test_finds_header_below_a_title_row_and_filters_by_code_and_branch(self):
        military, careers, cols = mc.from_file(write(CSV_A), "92y", "army")
        self.assertEqual(cols["mil_code"], "MOC")
        self.assertEqual(cols["soc_code"], "O*NET-SOC Code")
        self.assertEqual(cols["soc_title"], "O*NET-SOC Title")
        self.assertEqual(cols["mil_title"], "MOC Title")
        self.assertEqual([c["code"] for c in careers], ["43-5081.00", "43-5071.00"])  # duplicate dropped
        self.assertEqual(len(military), 1)

    def test_all_branches_shows_every_occupation_using_the_code(self):
        military, careers, _ = mc.from_file(write(CSV_A), "92Y", "all")
        self.assertEqual(len(military), 2)
        self.assertEqual(len(careers), 3)

    def test_simple_columns_without_soc_codes(self):
        _, careers, cols = mc.from_file(write(CSV_B), "92Y", "army")
        self.assertEqual(careers[0]["title"], "Warehouse Supervisor")
        self.assertNotIn("soc_code", cols)

    def test_onet_download_reads_every_occupation_column_and_not_the_dod_title(self):
        military, careers, cols = mc.from_file(write(CSV_WIDE), "IT", "navy")
        self.assertEqual(cols["soc_title"], "ONET1_TITLE")
        # Both side-by-side occupations, the subspecialty row (S is Navy here, not Space Force), and
        # nothing from the rescinded row.
        self.assertEqual([c["title"] for c in careers], ["Network Administrators", "Machine Repairers", "Chief Executives"])
        self.assertEqual({m["branch"] for m in military}, {"navy"})
        self.assertTrue(all(m["active"] for m in military))

    def test_onet_download_service_letters(self):
        military, _, _ = mc.from_file(write(CSV_WIDE), "IT", "air_force")
        self.assertEqual([m["title"] for m in military], ["Military Observer"])
        self.assertEqual(mc.from_file(write(CSV_WIDE), "IT", "space_force")[0], [])

    def test_onet_download_rescinded_code_is_shown_as_such(self):
        military, careers, _ = mc.from_file(write(CSV_WIDE), "2A551", "air_force")
        self.assertEqual([m["active"] for m in military], [False])
        self.assertEqual(careers[0]["title"], "Aircraft Mechanics")

    def test_onet_download_x_stands_for_the_skill_level(self):
        military, careers, _ = mc.from_file(write(CSV_WIDE), "2A5X1", "air_force")
        self.assertEqual([m["code"] for m in military], ["2A571", "2A531"])  # current rows only
        self.assertEqual([c["code"] for c in careers], ["49-1011.00", "49-3011.00"])

    def test_unreadable_files_say_why(self):
        with self.assertRaises(mc.CrosswalkError):
            mc.from_file(write("a,b\n1,2\n"), "92Y", "all")
        with self.assertRaises(mc.CrosswalkError) as e:
            mc.from_file(write("x", "military_crosswalk.zip"), "92Y", "all")
        self.assertIn("CSV", str(e.exception))


class Draft(unittest.TestCase):
    def test_title_patterns_catch_variants(self):
        p = re.compile(mc.title_pattern("Warehouse Supervisor"), re.I)
        for t in ("Warehouse Supervisor", "Warehouse Supervisor II", "Supervisor, Warehouse", "Night Warehouse-Supervisor"):
            self.assertTrue(p.search(t), t)
        self.assertFalse(p.search("Warehouse Associate"))
        self.assertTrue(re.search(mc.title_pattern("Distribution Center Manager"), "distribution center manager"))

    def test_draft_loads_as_target_roles_and_says_it_is_a_draft(self):
        picked = [{"code": "11-3071.00", "title": "Transportation, Storage, & Distribution Managers"}]
        d = mc.draft_targets("92y", "army", picked, {"11-3071.00": ["Warehouse Manager", "Logistics Manager"]})
        self.assertTrue(d["_about"].startswith("DRAFT"))
        self.assertIn("USDOL/ETA", d["_about"])
        t = targets.build(d)
        self.assertTrue(t.matches("Warehouse Manager"))
        self.assertTrue(t.matches("Manager, Logistics"))
        self.assertFalse(t.matches("Software Engineer"))
        self.assertEqual(t.queries, ["warehouse manager", "logistics manager"])

    def test_draft_from_a_file_warns_that_titles_are_occupations(self):
        d = mc.draft_targets("92Y", "army", [{"code": "43-5081.00", "title": "Stockers and Order Fillers"}], {})
        self.assertIn("not what employers post", d["_about"])
        targets.build(d)

    def test_draft_drops_bracketed_abbreviations_and_one_word_titles(self):
        picked = [{"code": "49-1011.00", "title": "First-Line Supervisors of Mechanics"}]
        d = mc.draft_targets("91B", "army", picked, {"49-1011.00": [
            "Electrical and Instrumentation Supervisor (E and I Supervisor)", "Carman", "Inspector",
            "Maintenance Supervisor", "Shop Foreman"]})
        self.assertEqual(d["queries"], ["electrical and instrumentation supervisor", "maintenance supervisor", "shop foreman"])
        self.assertIn("jobs the candidate actually held", d["_about"])

    def test_picks_accept_occupation_codes(self):
        codes = ["49-1011.00", "49-3031.00", "53-6051.07"]
        self.assertEqual(mc.parse_picks("53-6051.07, 1", 3, codes), [3, 1])
        with self.assertRaises(mc.CrosswalkError):
            mc.parse_picks("99-9999.00", 3, codes)

    def test_picks_are_checked(self):
        self.assertEqual(mc.parse_picks("2, 1,2", 3), [2, 1])
        for bad in ("4", "0", "a"):
            with self.assertRaises(mc.CrosswalkError):
                mc.parse_picks(bad, 3)


class CommandLine(unittest.TestCase):
    def run_script(self, *args, env=None):
        e = {k: v for k, v in os.environ.items() if k != "ONET_API_KEY"}
        e.update(env or {})
        return subprocess.run([sys.executable, "-I", SCRIPT, *args], capture_output=True, text=True, env=e)

    def test_no_source_explains_both_options(self):
        r = self.run_script("92Y")
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("ONET_API_KEY", r.stderr)
        self.assertIn("--file", r.stderr)

    def test_file_run_prints_list_and_writes_draft_once(self):
        p = write(CSV_A)
        out = os.path.join(os.path.dirname(p), "draft.json")
        r = self.run_script("92Y", "--branch", "army", "--file", p, "--pick", "1", "--targets", out)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("Stockers and Order Fillers", r.stdout)
        self.assertIn("for the candidate to keep or drop", r.stdout)
        with open(out) as f:
            self.assertEqual(json.load(f)["queries"], ["stockers and order fillers"])
        again = self.run_script("92Y", "--file", p, "--pick", "1", "--targets", out)
        self.assertNotEqual(again.returncode, 0)
        self.assertIn("not overwritten", again.stderr)

    def test_targets_needs_a_pick(self):
        r = self.run_script("92Y", "--file", write(CSV_A), "--targets", "/nonexistent/x.json")
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("--pick", r.stderr)


if __name__ == "__main__":
    unittest.main()

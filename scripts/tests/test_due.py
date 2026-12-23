"""Tests for scripts/due.py, on a throwaway repository built in a temp folder.

  python3 -I -m unittest discover -s scripts/tests
"""
import contextlib
import datetime as dt
import io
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
import due  # noqa: E402

D = dt.date.fromisoformat


def write(root, rel, text=""):
    p = os.path.join(root, rel)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w") as f:
        f.write(text)


class DueDates(unittest.TestCase):
    def test_weekday(self):
        # Weekly on Monday: the first Monday after the last run.
        self.assertEqual(due.due_after(D("2026-12-01"), 7, "Monday"), D("2026-12-07"))  # a Tuesday
        self.assertEqual(due.due_after(D("2026-11-30"), 7, "Monday"), D("2026-12-07"))  # a Monday
        self.assertEqual(due.due_after(D("2026-11-28"), 7, "Friday"), D("2026-12-04"))
        # Every two weeks: the second Monday.
        self.assertEqual(due.due_after(D("2026-11-30"), 14, "Monday"), D("2026-12-14"))
        self.assertEqual(due.due_after(D("2026-12-01"), 30, None), D("2026-12-31"))
        self.assertIsNone(due.due_after(None, 7, "Monday"))

    def test_dates_in(self):
        self.assertEqual(due.dates_in("## LinkedIn pass, November 28, 2026"), [D("2026-11-28")])
        self.assertEqual(due.dates_in("2026-12-03.json"), [D("2026-12-03")])
        self.assertEqual(due.dates_in("Friday, Dec 5", 2026), [D("2026-12-05")])
        self.assertEqual(due.dates_in("## Discovery Search, January 2026"), [])


class Repo(unittest.TestCase):
    def setUp(self):
        self.root = tempfile.mkdtemp()
        shutil.copy(os.path.join(ROOT, "cadence.json"), self.root)
        write(self.root, "Profile.md", "# Profile\n")
        self.set_up_on("2026-08-01")
        write(self.root, "jobs/snapshots/2026-11-23.json", "{}")
        write(self.root, "jobs/snapshots/2026-11-30.json", "{}")
        write(self.root, "jobs/snapshots/gtm/2026-12-02.json", "{}")  # one-off searches do not count
        write(self.root, "jobs/Similar-Job-Postings.md",
              "# Tracker\n## LinkedIn pass, November 16, 2026\n## Discovery Re-run, November 29, 2026\n"
              "## Weekly round, November 30, 2026\n## Single find, December 1, 2026\n"
              "## Notes on January 4, 2027 plans\n")
        write(self.root, "jobs/outreach.csv", "id,sent_date\no1,2026-11-20\no2,2026-11-26\n")
        write(self.root, "interviews/acme-2026-10-01.md")
        write(self.root, "jobs/cadence-log.json", json.dumps({"follow-ups": "2026-11-18"}))
        self.today = D("2026-12-02")

    def set_up_on(self, day):
        # Not a git repository, so the setup date is Profile.md's file date.
        t = dt.datetime.fromisoformat(day + "T09:00").timestamp()
        os.utime(os.path.join(self.root, "Profile.md"), (t, t))

    def tearDown(self):
        shutil.rmtree(self.root)

    def rows(self):
        return {r["id"]: r for r in due.status(self.root, self.today)}

    def test_status(self):
        r = self.rows()
        self.assertEqual(r["board-sweep"]["last"], "2026-11-30")
        self.assertEqual(r["board-sweep"]["due"], "2026-12-07")
        self.assertEqual(r["board-sweep"]["state"], "ok")
        self.assertEqual(r["weekly-round"]["last"], "2026-11-30")  # a single find on Dec 1 is not a round
        self.assertEqual(r["follow-ups"]["last"], "2026-11-18")  # the message sent Nov 26 is not a review
        self.assertEqual(r["follow-ups"]["state"], "overdue")  # due Wednesday Nov 25
        self.assertEqual(r["linkedin-search"]["due"], "2026-11-24")
        self.assertEqual(r["resume-interview"]["state"], "overdue")
        self.assertEqual(r["profile-check"]["state"], "never run")

    def test_new_user_is_not_flooded(self):
        self.set_up_on("2026-11-25")
        r = self.rows()
        self.assertEqual(r["profile-check"]["state"], "ok")  # first due 90 days after setup
        self.assertEqual(r["gap-study"]["due"], "2026-12-25")
        self.assertEqual(r["funnel"]["state"], "ok")

    def test_local_overrides(self):
        write(self.root, "network/sweep-for-a-friend.md", "**Next due:** Friday, Dec 4\n")
        with open(os.path.join(self.root, "cadence.local.json"), "w") as f:
            json.dump({"tasks": [
                {"id": "profile-check", "enabled": False},
                {"id": "friend", "title": "Sweep for a friend", "every": 7, "weekday": "Friday",
                 "evidence": [{"next_due": "network/sweep-for-a-friend.md"}]},
            ]}, f)
        r = self.rows()
        self.assertNotIn("profile-check", r)
        self.assertEqual(r["friend"]["due"], "2026-12-04")
        self.assertEqual(r["friend"]["state"], "due soon")
        self.today = D("2026-12-04")
        self.assertEqual(self.rows()["friend"]["state"], "due today")  # a written due date is not "never run"

    def test_done_log(self):
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(due.main(["--root", self.root, "--done", "follow-ups", "--date", "2026-12-01"]), 0)
        r = self.rows()
        self.assertEqual(r["follow-ups"]["last"], "2026-12-01")
        self.assertEqual(r["follow-ups"]["due"], "2026-12-02")
        with contextlib.redirect_stderr(io.StringIO()):
            self.assertEqual(due.main(["--root", self.root, "--done", "no-such-task"]), 2)

    def test_hook(self):
        text = due.hook_text(self.root, self.today)
        self.assertIn("Follow-up review", text)  # the sixth item is still named
        self.assertIn("never run", text)
        self.assertNotIn("Board sweep", text)  # not due until Monday Dec 7
        self.assertIn("Set my target roles", text)
        write(self.root, "jobs/target-roles.json", "{}")
        self.assertNotIn("Set my target roles", due.hook_text(self.root, self.today))
        os.remove(os.path.join(self.root, "Profile.md"))
        self.assertIn("not set up", due.hook_text(self.root, self.today))

    def test_csv_evidence(self):
        ev = {"csv": "jobs/outreach.csv", "column": "sent_date"}
        self.assertEqual(due.evidence_date(self.root, ev, self.today), ("last", D("2026-11-26")))

    def test_daily_reminder(self):
        self.assertIn("DUE:", due.daily_text(self.root, "a", self.today))
        self.assertEqual(due.daily_text(self.root, "a", self.today), "")  # once per session per day
        self.assertIn("DUE:", due.daily_text(self.root, "b", self.today))  # another session hears it too
        self.assertIn("DUE:", due.daily_text(self.root, "a", D("2026-12-03")))  # and so does the next day

    def test_daily_reminder_is_silent_when_nothing_is_due(self):
        off = [{"id": t["id"], "enabled": t["id"] == "board-sweep"} for t in due.load_schedule(self.root)]
        write(self.root, "cadence.local.json", json.dumps({"tasks": off}))
        self.assertEqual(due.daily_text(self.root, "a", self.today), "")

    def hook(self, *args):
        r = subprocess.run([sys.executable, "-I", os.path.join(SCRIPTS, "due.py"), "--hook", *args,
                            "--root", self.root, "--today", "2026-12-02"], capture_output=True, text=True,
                           input=json.dumps({"session_id": "s1", "prompt": "hello"}))
        self.assertEqual(r.returncode, 0)
        return r.stdout

    def test_session_start_counts_as_the_days_reminder(self):
        self.assertIn("DUE:", self.hook())
        self.assertEqual(self.hook("--daily"), "")

    def test_hook_never_fails(self):
        os.remove(os.path.join(self.root, "cadence.json"))
        r = subprocess.run([sys.executable, "-I", os.path.join(SCRIPTS, "due.py"), "--hook", "--root", self.root],
                           capture_output=True, text=True, stdin=subprocess.DEVNULL)
        self.assertEqual(r.returncode, 0)
        self.assertIn("could not read the schedule", r.stdout)


class ShippedSchedule(unittest.TestCase):
    def test_every_task_is_well_formed(self):
        with open(os.path.join(ROOT, "cadence.json")) as f:
            tasks = json.load(f)["tasks"]
        self.assertEqual(len({t["id"] for t in tasks}), len(tasks))
        for t in tasks:
            self.assertTrue(t.get("ask") or t.get("run"), t["id"])
            self.assertIn(t.get("where", "anywhere"), ("anywhere", "desktop"), t["id"])
            if t.get("weekday"):
                self.assertIn(t["weekday"].lower(), due.WEEKDAYS, t["id"])
            if t.get("headless"):
                self.assertTrue(os.path.exists(os.path.join(ROOT, t["headless"])), t["id"])


if __name__ == "__main__":
    unittest.main()

"""Tests that a sweep which could not reach the boards fails instead of passing for an empty week.

  python3 -I -m unittest discover -s scripts/tests
"""
import importlib.util
import os
import shutil
import subprocess
import tempfile
import unittest

SCRIPTS = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
spec = importlib.util.spec_from_file_location("sweep_boards", os.path.join(SCRIPTS, "sweep-boards.py"))
sweep = importlib.util.module_from_spec(spec)
spec.loader.exec_module(sweep)


class Unreachable(unittest.TestCase):
    def test_threshold(self):
        self.assertTrue(sweep.unreachable({"a": "ERR URLError", "b": "ERR URLError", "c": "2 PM roles"}))
        self.assertFalse(sweep.unreachable({"a": "ERR URLError", "b": "no board", "c": "0 PM roles"}))
        self.assertFalse(sweep.unreachable({}))


class WeeklySweep(unittest.TestCase):
    """Runs weekly-sweep.sh with a stand-in for sweep-boards.py that returns the exit codes given."""

    def setUp(self):
        self.root = tempfile.mkdtemp()
        os.makedirs(os.path.join(self.root, "scripts"))
        shutil.copy(os.path.join(SCRIPTS, "weekly-sweep.sh"), os.path.join(self.root, "scripts"))

    def tearDown(self):
        shutil.rmtree(self.root)

    def run_with(self, *codes):
        with open(os.path.join(self.root, "scripts", "sweep-boards.py"), "w") as f:
            f.write(f"""import os, sys
n = int(open("n").read()) if os.path.exists("n") else 0
open("n", "w").write(str(n + 1))
sys.exit({list(codes)}[n])
""")
        r = subprocess.run(["sh", os.path.join(self.root, "scripts", "weekly-sweep.sh")], capture_output=True,
                           text=True, env=dict(os.environ, SWEEP_WAIT="0"))
        with open(os.path.join(self.root, "n")) as f, open(os.path.join(self.root, "jobs/logs/weekly-sweep.log")) as g:
            return r.returncode, int(f.read()), g.read()

    def test_retries_until_the_boards_answer(self):
        code, runs, log = self.run_with(75, 0)
        self.assertEqual((code, runs), (0, 2))
        self.assertIn("sweep ok", log)

    def test_gives_up_and_says_so(self):
        code, runs, log = self.run_with(75, 75, 75)
        self.assertEqual((code, runs), (1, 3))
        self.assertIn("sweep FAILED", log)
        self.assertNotIn("sweep ok", log)

    def test_other_failures_are_not_retried(self):
        code, runs, log = self.run_with(1)
        self.assertEqual((code, runs), (1, 1))
        self.assertIn("sweep FAILED", log)


if __name__ == "__main__":
    unittest.main()

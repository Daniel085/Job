import importlib.util
import io
import os
import tempfile
import unittest
from contextlib import redirect_stdout

HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("scan_identity", os.path.join(HERE, "..", "scan-identity.py"))
si = importlib.util.module_from_spec(spec)
spec.loader.exec_module(si)


class Scan(unittest.TestCase):
    def kinds(self, text):
        return [k.split(" (")[0] for _, k in si.scan_text(text)]

    def test_finds_each_kind_once_per_line(self):
        self.assertEqual(self.kinds("NAME: X   SSN: 987-65-4321"), ["Social Security number"])
        self.assertEqual(self.kinds("Social Security No. 987654321"), ["Social Security number"])
        self.assertEqual(self.kinds("DOD ID NO: 1098765432   RANK: SSG"), ["DoD ID number"])
        self.assertEqual(self.kinds("EDIPI 1098765432"), ["DoD ID number"])
        self.assertEqual(self.kinds("1098765432"), ["ten-digit number"])

    def test_ordinary_numbers_are_left_alone(self):
        for ok in ("valued at $31.2M; 612 lines, $418K", "PERIOD COVERED: 2025-06-01 THRU 2026-05-31",
                   "phone 555-010-0199", "DA FORM 2166-9-2", "XXX-XX-XXXX and XXXXXXXXXX", "$1234567890.00",
                   "course 610-91B10 in 2019"):
            self.assertEqual(si.scan_text(ok), [], ok)

    def test_output_names_file_and_line_and_never_the_number(self):
        d = tempfile.mkdtemp()
        with open(os.path.join(d, "eval.txt"), "w") as f:
            f.write("line one\nNAME: X  DOD ID NO: 1098765432\nSSN 987-65-4321\n")
        with open(os.path.join(d, "ok.txt"), "w") as f:
            f.write("supervised 14 mechanics\n")
        with open(os.path.join(d, "scan.pdf"), "wb") as f:
            f.write(b"%PDF-1.7\n\0\0")
        out = io.StringIO()
        with redirect_stdout(out):
            code = si.main([d])
        text = out.getvalue()
        self.assertEqual(code, 1)
        self.assertIn("eval.txt: line 2: DoD ID number", text)
        self.assertIn("eval.txt: line 3: Social Security number", text)
        self.assertIn("ok.txt: clean", text)
        self.assertIn("scan.pdf: not scanned", text)
        self.assertNotIn("1098765432", text)
        self.assertNotIn("987-65-4321", text)

    def test_clean_folder_exits_zero(self):
        d = tempfile.mkdtemp()
        with open(os.path.join(d, "a.txt"), "w") as f:
            f.write("SSN: XXX-XX-XXXX\n")
        with redirect_stdout(io.StringIO()):
            self.assertEqual(si.main([d]), 0)


if __name__ == "__main__":
    unittest.main()

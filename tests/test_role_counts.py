import importlib.util
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "skills/mtg-deckbuilder/scripts/role_counts.py"
spec = importlib.util.spec_from_file_location("role_counts", SCRIPT)
rc = importlib.util.module_from_spec(spec)
spec.loader.exec_module(rc)
HEADER = "| Qty | Card | Primary | Secondaries | MV | Hits |\n|---|---|---|---|---|---|\n"


class RoleCountsTests(unittest.TestCase):
    def test_valid_table(self):
        rows = rc.parse_table(HEADER + "| 3 | Plains | Land | | | |\n| 1 | Example | Ramp | Draw | 2 | |")
        counts = rc.summarize(rows, set())
        self.assertEqual(counts["cards"], 4)
        self.assertEqual(counts["cheap_mana_draw_mv_le_2"], 1)
        self.assertEqual(counts["primary_or_secondary"]["Draw"], 1)

    def test_invalid_rows(self):
        for row in [
            "| x | Example | Ramp | | 2 | |",
            "| 0 | Example | Ramp | | 2 | |",
            "| 1 | Example | Unknown | | 2 | |",
            "| 1 | Example | Ramp | Unknown | 2 | |",
            "| 1 | Example | Ramp, Draw | | 2 | |",
            "| 1 | Example | Ramp | | -2 | |",
            "| 1 | Example | Ramp | | | |",
            "| 1 | Example | Ramp | | 2 |",
        ]:
            with self.subTest(row=row), self.assertRaises(ValueError):
                rc.parse_table(HEADER + row)

    def test_duplicate_rows(self):
        row = "| 1 | Example | Ramp | | 2 | |\n"
        with self.assertRaises(ValueError):
            rc.parse_table(HEADER + row + row)

    def test_invalid_add(self):
        with self.assertRaises(ValueError):
            rc.parse_add("Example|Ramp||2||unexpected")

    def test_duplicate_add_and_missing_commander_fail_cli(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "tags.md"
            path.write_text(HEADER + "| 1 | Example | Ramp | | 2 | |", encoding="utf-8")
            for args in [
                ["--add", "Example|Ramp||2|"],
                ["--commander", "Missing"],
            ]:
                result = subprocess.run([sys.executable, str(SCRIPT), str(path), *args], capture_output=True, text=True)
                self.assertNotEqual(result.returncode, 0)
                self.assertEqual(result.stdout, "")


if __name__ == "__main__":
    unittest.main()

"""CLI regression tests for the deckbuilder's game-state summaries."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

SCRIPT = Path(__file__).resolve().parents[1] / "skills/mtg-deckbuilder/scripts/quadrant_counts.py"
HEADER = "qty,card,develop,parity,win,lose,independent,topdeck,reason\n"
ROW = '2,"Test, Card",1,2,3,4,5,4,"late, defensive"\n'


class QuadrantTests(unittest.TestCase):
    def invoke(self, before, after=None):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "scores.csv"
            path.write_text(HEADER + before, encoding="utf-8")
            command = [sys.executable, str(SCRIPT), str(path)]
            if after is not None:
                revised = path.with_name("after.csv")
                revised.write_text(HEADER + after, encoding="utf-8")
                command.extend(["--after", str(revised)])
            return subprocess.run(command, capture_output=True, text=True)

    def test_weighted_distribution_and_swap(self):
        result = self.invoke(ROW + "1,Early,5,4,3,2,1,1,fast\n",
                             ROW + "1,Late,1,2,3,4,5,5,slow\n")
        self.assertEqual(result.returncode, 0, result.stderr)
        data = json.loads(result.stdout)
        self.assertEqual(data["before"]["counts_1_to_5"]["develop"], [2, 0, 0, 0, 1])
        self.assertEqual(data["before"]["strong_percent"]["lose"], 66.67)
        self.assertEqual(data["after"]["strong"]["win"], 0)
        self.assertEqual(data["strong_count_delta"]["develop"], -1)
        self.assertEqual(data["strong_count_delta"]["topdeck"], 1)

    def test_reject_invalid_scorecards(self):
        for rows in ("", ROW + ROW, ROW[1:], ROW.replace(",5,", ",6,"), "1,missing\n"):
            with self.subTest(rows=rows):
                self.assertEqual(self.invoke(rows).returncode, 2)


if __name__ == "__main__":
    unittest.main()

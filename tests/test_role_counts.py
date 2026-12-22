import importlib.util
import json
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

    def test_overlapping_roles_and_legacy_primary(self):
        rows = rc.parse_table(
            HEADER
            + "| 2 | Engine | Payoff | Draw, Enhancer, Payoff, Draw | 2 | |\n"
            + "| 1 | Maker | Tokens | Enabler | 1 | |\n"
            + "| 1 | Basic | Land | | | |"
        )
        counts = rc.summarize(rows, set())
        self.assertEqual(counts["functional_roles"]["Draw"], 2)
        self.assertEqual(counts["functional_roles"]["Tokens"], 1)
        self.assertEqual(counts["functional_roles"]["Land"], 1)
        self.assertNotIn("Payoff", counts["functional_roles"])
        self.assertEqual(counts["game_plan_roles"], {"Enabler": 1, "Payoff": 2, "Enhancer": 2})
        self.assertEqual(counts["payoff_or_enhancer"], 2)
        self.assertEqual(counts["primary"]["Payoff"], 2)
        self.assertEqual(counts["cheap_mana_draw_mv_le_2"], 2)

    def test_same_function_swap_changes_plan_only(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "tags.md"
            path.write_text(
                HEADER
                + "| 1 | Leader | Support | Enhancer | 3 | |\n"
                + "| 1 | Old | Draw | Enabler | 2 | |",
                encoding="utf-8",
            )
            output = subprocess.check_output([
                sys.executable, str(SCRIPT), str(path), "--commander", "Leader",
                "--cut", "Old", "--add", "New|Draw|Payoff|2|",
            ], text=True)
        result = json.loads(output)
        self.assertEqual(result["before"]["game_plan_roles"]["Enhancer"], 0)
        self.assertEqual(result["after"]["functional_roles"]["Draw"], 1)
        self.assertEqual(result["delta"]["functional_roles"], {})
        self.assertEqual(result["delta"]["game_plan_roles"], {"Enabler": -1, "Payoff": 1})
        self.assertEqual(result["delta"]["payoff_or_enhancer"], 1)

    def test_same_total_different_setup(self):
        def count(lines):
            return rc.summarize(rc.parse_table(HEADER + lines), set())

        before = count("| 25 | Makers | Tokens | Initiator | 2 | |")
        after = count(
            "| 10 | Makers | Tokens | Initiator | 2 | |\n"
            "| 7 | Shields | Protection | Sustainer | 2 | |\n"
            "| 8 | Returns | Recursion | Recovery | 2 | |"
        )
        change = rc.delta(before, after)
        self.assertEqual(after["game_plan_roles"]["Enabler"], 25)
        self.assertEqual(change["game_plan_roles"], {})
        self.assertEqual(change["plan_details"], {"Initiator": -15, "Sustainer": 7, "Recovery": 8})

    def test_details_overlap_and_legacy_unknowns(self):
        counts = rc.summarize([
            rc.parse_add("Engine|Draw|Enabler, Initiator, Recovery, Value, Conversion, Finisher, Enhancer|2|"),
            rc.parse_add("Old|Payoff|Enabler|3|"),
        ], set())
        self.assertEqual(counts["game_plan_roles"], {"Enabler": 2, "Payoff": 2, "Enhancer": 1})
        self.assertEqual(counts["payoff_or_enhancer"], 2)
        self.assertEqual(counts["unspecified_plan_roles"], {"Enabler": 1, "Payoff": 1})
        self.assertEqual(counts["plan_details"]["Finisher"], 1)
        self.assertEqual(counts["plan_details"]["Sustainer"], 0)

    def test_targeted_order_and_lands(self):
        for roles in ("Tokens|Targeted", "Targeted|Tokens"):
            counts = rc.summarize([
                rc.parse_add(f"Answer|{roles}|2|creature"),
                rc.parse_add("Utility|Land|Targeted|0|land"),
                rc.parse_add("Spell // Land|Support|Land, Targeted|2|flexible"),
            ], set())
            self.assertEqual(counts["functional_roles"]["Targeted"], 3)
            self.assertEqual(counts["targeted_mv_le_2"], 2)
            self.assertEqual(counts["targeted_hits"], {"creature": 1, "land": 1, "flexible": 1})

    def test_invalid_rows(self):
        for row in [
            "| x | Example | Ramp | | 2 | |",
            "| 0 | Example | Ramp | | 2 | |",
            "| 1 | Example | Initiator | | 2 | |",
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

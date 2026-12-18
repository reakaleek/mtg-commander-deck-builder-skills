#!/usr/bin/env python3
"""Summarize human-assigned Commander ratings. See quadrant-theory.md."""
import argparse
import csv
import json
from pathlib import Path

AXES = ("develop", "parity", "win", "lose", "independent", "topdeck")
HEADER = ["qty", "card", *AXES, "reason"]


def summarize(path):
    bins = {axis: [0] * 5 for axis in AXES}
    seen = set()
    total = 0
    with path.open(encoding="utf-8-sig", newline="") as stream:
        rows = csv.reader(stream, strict=True)
        if next(rows, []) != HEADER:
            raise ValueError(f"{path}: expected {','.join(HEADER)}")
        for row in rows:
            where = f"{path}:{rows.line_num}"
            if len(row) != len(HEADER) or any(not cell.strip() for cell in row):
                raise ValueError(f"{where}: incomplete row or unquoted comma")
            qty, card, *scores, reason = row
            key = card.strip().casefold()
            if key in seen:
                raise ValueError(f"{where}: duplicate {card}, combine copies using qty")
            seen.add(key)
            if not qty.isdecimal() or int(qty) < 1:
                raise ValueError(f"{where}: expected positive quantity")
            total += int(qty)
            for axis, score in zip(AXES, scores):
                if score not in ("1", "2", "3", "4", "5"):
                    raise ValueError(f"{where}: {axis} must be 1 through 5")
                bins[axis][int(score) - 1] += int(qty)
    if not total:
        raise ValueError(f"{path}: no scored cards")
    strong = {axis: sum(counts[3:]) for axis, counts in bins.items()}
    return {
        "copies": total,
        "counts_1_to_5": bins,
        "strong": strong,
        "strong_percent": {axis: round(100 * n / total, 2) for axis, n in strong.items()},
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("before", type=Path)
    parser.add_argument("--after", type=Path, help="complete revised scorecard")
    args = parser.parse_args()
    try:
        before = summarize(args.before)
        result = {"before": before}
        if args.after:
            after = summarize(args.after)
            result["after"] = after
            result["strong_count_delta"] = {
                axis: after["strong"][axis] - before["strong"][axis] for axis in AXES
            }
    except (OSError, ValueError, csv.Error) as error:
        parser.error(str(error))
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()

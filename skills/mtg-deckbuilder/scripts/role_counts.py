#!/usr/bin/env python3
"""Count roles, curve and land-formula inputs from a deckbuilder tag table.

The tag table is Markdown with a header row naming its columns. Required:
Card, Primary; MV required for nonlands. Optional: Qty (default 1 if column absent), Secondaries, Hits, Note. One row per card;
the commander row is excluded with --commander. A spell // land MDFC is a
row whose Secondaries include "Land". Hits (Targeted cards only) is one of
creature, artifact-enchantment, flexible, land, graveyard.

Swaps for a recount: --cut "Name" and --add "Name|Primary|Secondaries|MV|Hits"
(both repeatable); the output then has "before", "after" and "delta".

The land formula (principles §3) uses "cheap": nonland, non-MDFC rows at MV <= 2
tagged Ramp or Draw (primary or secondary), so cutting cheap ramp shows up in it.
"""

from __future__ import annotations

import argparse
import json
import math
import sys
from collections import Counter
from pathlib import Path
from typing import Any

FUNCTIONAL_ROLES = (
    "Land", "Ramp", "Draw", "Selection", "Targeted", "Mass", "Protection",
    "Tokens", "Recursion", "Support", "Wincon",
)
GAME_PLAN_ROLES = ("Enabler", "Payoff", "Enhancer")
PLAN_DETAILS = {
    "Enabler": ("Initiator", "Sustainer", "Recovery"),
    "Payoff": ("Value", "Conversion", "Finisher"),
}
DETAIL_TAGS = tuple(tag for group in PLAN_DETAILS.values() for tag in group)
TAGS = FUNCTIONAL_ROLES + GAME_PLAN_ROLES + DETAIL_TAGS
MDFC_LAND = {"default": 0.38, "mythic": 0.74}
# principles §3: lands = 31.42 + 3.13 × avgMV − 0.28 × cheap
LAND_FORMULA = (31.42, 3.13, 0.28)


def front(name: str) -> str:
    return name.split("//", 1)[0].strip().lower()


def split_tags(cell: str) -> list[str]:
    out = []
    for part in cell.replace(";", ",").split(","):
        word = part.strip().split(" ", 1)[0].strip("()")
        if not word or word in {"-", "—", "–", "none", "None"}:
            continue
        if word not in TAGS:
            raise ValueError(f"unknown role tag: {word!r}")
        out.append(word)
    return out


def parse_mv(cell: str) -> int | None:
    cell = cell.strip()
    if cell in {"", "-", "—", "–"}:
        return None
    if not cell.isascii() or not cell.isdecimal():
        raise ValueError(f"invalid mana value: {cell!r}")
    return int(cell)


def row_from(cells: dict[str, str]) -> dict[str, Any] | None:
    name = cells.get("card", "").strip()
    primary = split_tags(cells.get("primary", ""))
    if not name or len(primary) != 1:
        raise ValueError("each row needs a card and exactly one primary role")
    if primary[0] in DETAIL_TAGS:
        raise ValueError(f"{name}: use plan details in Secondaries")
    qty_cell = cells.get("qty", "1").strip()
    if not qty_cell.isascii() or not qty_cell.isdecimal() or int(qty_cell) < 1:
        raise ValueError(f"{name}: invalid quantity {qty_cell!r}")
    mv = parse_mv(cells.get("mv", ""))
    if mv is None and primary[0] != "Land":
        raise ValueError(f"{name}: missing mana value for nonland card")
    return {
        "name": name,
        "qty": int(qty_cell),
        "primary": primary[0],
        "secondaries": [t for t in split_tags(cells.get("secondaries", "")) if t != primary[0]],
        "mv": mv,
        "hits": cells.get("hits", "").strip().lower() or None,
    }


def parse_table(text: str) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    header: list[str] | None = None
    for line in text.splitlines():
        line = line.strip()
        if not line.startswith("|"):
            header = None if not line else header
            continue
        cells = [c.strip() for c in line.strip("|").split("|")]
        if header is None:
            header = [c.lower() for c in cells]
            if not {"card", "primary"} <= set(header) or len(header) != len(set(header)):
                raise ValueError("expected unique tag table headers including Card and Primary")
            continue
        if set("".join(cells)) <= set("-: "):
            continue
        if len(cells) != len(header):
            raise ValueError(f"wrong number of columns: {line}")
        row = row_from(dict(zip(header, cells)))
        if row:
            rows.append(row)
    check_unique(rows)
    return rows


def check_unique(rows: list[dict[str, Any]]) -> None:
    seen: set[str] = set()
    for row in rows:
        key = front(row["name"])
        if key in seen:
            raise ValueError(f"duplicate card row: {row['name']}")
        seen.add(key)


def parse_add(spec: str) -> dict[str, Any]:
    parts = spec.split("|")
    if len(parts) != 5:
        raise ValueError(f"bad --add {spec!r}: need Name|Primary|Secondaries|MV|Hits")
    row = row_from(dict(zip(("card", "primary", "secondaries", "mv", "hits"), parts)))
    if not row:
        raise SystemExit(f"bad --add {spec!r}: need Name|Primary|Secondaries|MV|Hits")
    return row


def summarize(rows: list[dict[str, Any]], mythic: set[str]) -> dict[str, Any]:
    primary: Counter[str] = Counter()
    any_tag: Counter[str] = Counter()
    unspecified: Counter[str] = Counter()
    hits: Counter[str] = Counter()
    payoff_or_enhancer = 0
    cheap_targeted = 0
    cheap_mana_draw = 0
    curve: Counter[str] = Counter()
    mv_total = 0
    mv_cards = 0
    lands = 0
    mdfcs: list[str] = []
    no_mv: list[str] = []
    for row in rows:
        qty = row["qty"]
        primary[row["primary"]] += qty
        tags = {row["primary"], *row["secondaries"]}
        for role, details in PLAN_DETAILS.items():
            if tags.intersection(details):
                tags.add(role)
            elif role in tags:
                unspecified[role] += qty
        if tags & {"Payoff", "Enhancer"}:
            payoff_or_enhancer += qty
        for tag in tags:
            any_tag[tag] += qty
        if "Targeted" in tags:
            hits[row["hits"] or "unset"] += qty
            # A utility land's MV does not price its activated ability.
            if row["primary"] != "Land" and row["mv"] is not None and row["mv"] <= 2:
                cheap_targeted += qty
        if row["primary"] == "Land":
            lands += qty
            continue
        if "Land" in row["secondaries"]:
            mdfcs.append(row["name"])
        if row["mv"] is None:
            no_mv.append(row["name"])
            continue
        curve["6+" if row["mv"] >= 6 else str(row["mv"])] += qty
        if "Land" not in row["secondaries"]:
            mv_total += row["mv"] * qty
            mv_cards += qty
            if row["mv"] <= 2 and {"Ramp", "Draw"} & tags:
                cheap_mana_draw += qty
    mdfc_credit = sum(MDFC_LAND["mythic" if front(n) in mythic else "default"] for n in mdfcs)
    avg_mv = mv_total / mv_cards if mv_cards else None
    formula = None
    if avg_mv is not None:
        base, per_mv, per_cheap = LAND_FORMULA
        value = base + per_mv * avg_mv - per_cheap * cheap_mana_draw
        formula = {"value": round(value, 2), "rounded_up": math.ceil(value)}
    return {
        "cards": sum(r["qty"] for r in rows),
        "primary": dict(sorted(primary.items())),
        "primary_or_secondary": dict(sorted(any_tag.items())),
        "functional_roles": {tag: any_tag[tag] for tag in FUNCTIONAL_ROLES},
        "game_plan_roles": {tag: any_tag[tag] for tag in GAME_PLAN_ROLES},
        "plan_details": {tag: any_tag[tag] for tag in DETAIL_TAGS},
        "unspecified_plan_roles": {role: unspecified[role] for role in PLAN_DETAILS},
        "payoff_or_enhancer": payoff_or_enhancer,
        "targeted_hits": dict(sorted(hits.items())),
        "targeted_mv_le_2": cheap_targeted,
        "curve_nonland": {k: curve.get(k, 0) for k in ("0", "1", "2", "3", "4", "5", "6+")},
        "lands": lands,
        "spell_land_mdfcs": mdfcs,
        "land_total_with_mdfc_credit": round(lands + mdfc_credit, 2),
        "avg_mv_nonland_excl_mdfc": round(avg_mv, 3) if avg_mv is not None else None,
        "cheap_mana_draw_mv_le_2": cheap_mana_draw,
        "land_formula": formula,
        "rows_without_mv": no_mv,
    }


def delta(before: dict[str, Any], after: dict[str, Any]) -> dict[str, Any]:
    out: dict[str, Any] = {}
    for key in (
        "primary", "primary_or_secondary", "functional_roles", "game_plan_roles",
        "targeted_hits", "curve_nonland", "plan_details", "unspecified_plan_roles",
    ):
        keys = set(before[key]) | set(after[key])
        changed = {k: after[key].get(k, 0) - before[key].get(k, 0) for k in sorted(keys)}
        out[key] = {k: v for k, v in changed.items() if v}
    for key in (
        "lands", "land_total_with_mdfc_credit", "targeted_mv_le_2",
        "cheap_mana_draw_mv_le_2", "payoff_or_enhancer",
    ):
        if after[key] != before[key]:
            out[key] = round(after[key] - before[key], 2)
    if before["land_formula"] and after["land_formula"] and before["land_formula"] != after["land_formula"]:
        out["land_formula"] = round(after["land_formula"]["value"] - before["land_formula"]["value"], 2)
    return out


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n", 1)[0])
    ap.add_argument("tags", help="Markdown file with the tag table")
    ap.add_argument("--commander", action="append", default=[], help="row to exclude (repeatable)")
    ap.add_argument("--stats", help="rk-mtg-scryfall deck-stats JSON, for MDFC rarity")
    ap.add_argument("--cut", action="append", default=[], help="card to remove (repeatable)")
    ap.add_argument("--add", action="append", default=[], help="Name|Primary|Secondaries|MV|Hits")
    args = ap.parse_args()

    skip = {front(n) for n in args.commander}
    all_rows = parse_table(Path(args.tags).read_text(encoding="utf-8"))
    missing_commanders = skip - {front(r["name"]) for r in all_rows}
    if missing_commanders:
        raise ValueError(f"commander missing from tag table: {sorted(missing_commanders)}")
    rows = [r for r in all_rows if front(r["name"]) not in skip]
    if not rows:
        print("No tag rows parsed; need a header row with Card and Primary", file=sys.stderr)
        return 1

    mythic: set[str] = set()
    if args.stats:
        stats = json.loads(Path(args.stats).read_text(encoding="utf-8"))
        mythic = {front(m["name"]) for m in stats.get("spell_land_mdfcs", []) if m.get("rarity") == "mythic"}

    before = summarize(rows, mythic)
    if not args.cut and not args.add:
        json.dump(before, sys.stdout, indent=2)
        sys.stdout.write("\n")
        return 0

    names = {front(r["name"]) for r in rows}
    missing = [c for c in args.cut if front(c) not in names]
    if missing:
        print(f"--cut not in table: {', '.join(missing)}", file=sys.stderr)
        return 1
    cuts = {front(c) for c in args.cut}
    if len(cuts) != len(args.cut):
        raise ValueError("duplicate cuts")
    adds = [parse_add(a) for a in args.add]
    if any(front(a["name"]) in skip for a in adds):
        raise ValueError("cannot add a commander to the library")
    after_rows = [r for r in rows if front(r["name"]) not in cuts] + adds
    check_unique(after_rows)
    after = summarize(after_rows, mythic)
    json.dump({"before": before, "after": after, "delta": delta(before, after)}, sys.stdout, indent=2)
    sys.stdout.write("\n")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except ValueError as exc:
        print(f"Invalid tag table or swap: {exc}", file=sys.stderr)
        sys.exit(1)

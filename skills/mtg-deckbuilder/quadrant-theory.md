# Quadrant theory in Commander

Use [EDHREC's four game states](https://edhrec.com/guides/the-edhrec-guide-to-quadrant-theory-in-commander) and [Card Kingdom's examples](https://blog.cardkingdom.com/cursed-mirror-quadrant-theory-in-commander/) alongside [principles §8](principles.md). Commander independence, the topdeck scenario and the scoring convention below are local heuristics. Scores describe a particular list and pod. They do not measure win probability.

## Quick assessment

Trace one plausible line in each state, starting with the commander. Name the supporting cards and what can break the line. In a build, identify which weaknesses the rest of the list should cover. In a review, summarize the most important strength, gap and uncertainty. Use existing dependency checks and playtest evidence. Skip numeric scoring unless doing a deep review or a requested scorecard.

| State | Question |
|---|---|
| Developing | Can you establish the plan on time with the mana and setup available? |
| Parity | Can you break a stall or pull ahead against similarly developed opponents? |
| Winning | Can you convert a lead or protect it through likely interaction? |
| Losing | Can you survive or regain agency against the leading opponent? Name their threat and the time available. |

In multiplayer, specify who threatens to win and who can interact. Check what still works if the commander is removed and expensive to recast. Separately test a turn-ten draw with ten usable mana, an empty hand before drawing, no nonmana permanents and no commander access. State colour, graveyard and other setup assumptions. Count what the card does before your next untap, including defence. Identify any further turn or attack required.

Distinguish a threatening enemy board, rebuilding after everyone was wiped, and plentiful mana with no useful plays. A sweeper that leaves tokens can solve the first, while a refill may be better in the last. Record which occurred, or mark unknown. An empty hand alone does not establish that the pilot was losing.

## Full scorecard

1. Set a common scenario for each column. Document different recovery cases separately when they change the verdict. Use full Oracle text and realistic costs. Explain the commander's quadrants separately, including tax. List dedicated lands separately and discuss relevant utility abilities.
2. Score each remaining main-deck card once, including spell-front MDFCs. Exclude command zone and sideboards. Reconcile names and quantities against the deck. Mark missing evidence and coverage gaps outside the CSV. Never fill gaps with invented scores.
3. Rate each axis from 1 (usually blank), 2 (narrow), 3 (serviceable), 4 (strong) to 5 (excellent). Independent means useful in its intended role without the commander, even if it needs other cards. Topdeck uses the stated ten-mana scenario. Give a concrete reason for each row. A specialist can be excellent in one state and weak elsewhere.
4. Save the scored rows as UTF-8 CSV in scratch space. Use the exact header and quote fields containing commas. Example for an illustrative creature-heavy table with a stalled board and a wide opposing army when behind:

```csv
qty,card,develop,parity,win,lose,independent,topdeck,reason
1,Martial Coup,2,4,2,5,5,5,"At ten mana clears destructible creatures and leaves eight blockers, costs seven to wipe."
```

Run `python3 scripts/quadrant_counts.py scores.csv` from the skill folder. For comparisons append `--after revised.csv` with the full revised set. The helper weights copies, reports distributions in ascending score order, and counts ratings of 4 or 5 with percentages of scored copies. Show both denominators if they differ. Check the scored set against the packet separately. The helper cannot detect omitted cards.

Report the largest trade-off with supporting lines and make the scorecard available. Never average axes, prescribe quotas or treat a rating as a failed eval. For swaps, describe what each side gains and loses, including dependencies that change for retained cards. Reassess affected rows before comparing. Keep observed results, recurring patterns and hypothetical lines distinct. Use the pilot's evidence and existing approval rules when they conflict with ratings.

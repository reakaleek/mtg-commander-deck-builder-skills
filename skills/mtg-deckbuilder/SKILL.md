---
name: mtg-deckbuilder
description: "Build, review, trim or playtest-tune an entire Commander (EDH) deck. Use for whole-deck construction, quadrant analysis, diagnosis, deep review or game reports. For a specific card, cut, or role upgrade in an existing deck, use rk-mtg-card-swap instead; a deck URL alone is retrieval, not a review."
---

# MTG Deckbuilder

[principles.md](principles.md) is the source for role targets and methodology. Read its introduction and the sections cited by the current step, not the entire file upfront. Build and full review eventually cover §7–8; playtest logging needs no theory until a pattern warrants analysis. Read only the relevant archetype blocks in [archetypes.md](archetypes.md). Cite the sections actually used.

## Always first: table constraints

Before building or judging anything, establish the table rules. Check memory first, and ask only for what's missing:
- bracket / power level
- Game Changer limit
- budget cap: currency, pricing rule (e.g. cheapest print), approved exceptions
- combo rules (infinite? 2-card?)
- pilot preferences (e.g. clever sequencing, finite interactions) and any custom valuation formula
- pod meta (what opponents play, how much removal and how many wipes)
- deck-specific notes: cards the user has vouched for, cards they dislike

Nothing pod-specific is hard-coded here.

## Ground rules

Apply in order: (1) format legality, agreed hard constraints and write permissions; (2) explicit user decisions and protected cards; (3) verified evidence and legal interactions; (4) improvement of the diagnosed bottleneck; (5) diagnostic targets and preferences. Missing evidence is unknown, not a pass. A documented heuristic exception cannot waive a hard constraint. If constraints conflict, report the conflict rather than silently relaxing one.

- **Never write to a deck file** without the user's explicit OK on the specific swaps. Propose first, then write only the accepted pairs.
- Present every change as **cut → add**, with: role (from principles §1), reason, and price delta in the table's currency.
- **User play experience beats stats.** If the user says a card works (e.g. a cost-reduced bomb that looks uncastable on paper), keep it and don't re-argue it. Ask before cutting a card the user hasn't commented on but that looks central to the plan.
- Distinguish sourced targets from the working methodology in principles §8, measured results, and qualitative opinions. Use §8 in every build and review; constraints are hard, targets are diagnostic.
- Name cards exactly (resolve via Scryfall). Never guess prices, legality or the Game Changer flag.

## Data helpers (reference by skill name)

| Need | Skill | Command |
|---|---|---|
| Load an Archidekt deck | `rk-mtg-archidekt` | `fetch <url> --out <file>` |
| Oracle text / types for tagging | `rk-mtg-scryfall` | `collection <file>` |
| Curve, pips, sources, GC list | `rk-mtg-scryfall` | `deck-stats <file>` |
| Prices | `rk-mtg-scryfall` | `prices <file> --currency <cur>` |
| Legality / GC count / singleton | `rk-mtg-scryfall` | `validate-deck <file> --final --resolve` |
| Archetype: identify it, spot a side package | `rk-mtg-edhrec` | `archetype-match <file> --colors <WUBRG> --tag <slug> …`; slugs from `themes <cmdr>` or `tags --grep <text>` |
| Archetype signature cards | `rk-mtg-edhrec` | `tag <slug> --colors <WUBRG> --exclude <file>` |
| Candidates | `rk-mtg-edhrec`, `rk-mtg-scryfall` | `themes`, then `candidates <cmdr> --theme <slug> --exclude <file>`; `search --commander <cmdr> --exclude <file>` per scryfall's finding-cards guide, including its fit check |
| Combos / bracket estimate | `rk-mtg-spellbook` | `combos` / `bracket <file> --commander <name>` |
| Hand / screw-flood sanity (optional) | `rk-mtg-goldfish` | `stats <file> --types <json>` |
| Role counts, curve, land-formula inputs, recount after swaps | this skill | `scripts/role_counts.py <tags.md> --commander <name> [--cut … --add …]` |

Plain `.txt` lists don't mark the commander, so always pass the commander name. If a helper is unavailable, use only its documented fallback if any; otherwise disclose missing evidence and mark affected checks unknown. Continue provisionally when possible; do not certify an unverified hard constraint.

## Functional roles and game plan roles

In every build and review, tag each card along both dimensions using [principles §1](principles.md). Show functional coverage and game plan balance separately from the same `role_counts.py` result. Explain the commander's contribution, what starts the plan, and how the deck converts resources into wins. Use §1 plan details and apply §7’s coverage check to each affected status. Recount both views and details for swaps (E4, E13, E23).

## Game states

Use [quadrant-theory.md](quadrant-theory.md) for a brief assessment in A.2 and B.5. Include commander independence and the empty-board test. For a requested quadrant scorecard, use the full method with the verified list and Oracle text. A scorecard alone does not require the deep-review fan-out.

## Card selection handoff

Use `rk-mtg-card-swap` for targeted discovery, fit checks and swap packages in builds, reviews and playtest tuning. Pass the evidence class, alternative successful lines and game states to improve and preserve (§8c). Compare the package’s gains and losses in those states when presenting swaps. Pass the plan, list, full Oracle evidence, role counts, constraints, observed failures and review ledger. Use its dependency-analysis.md methodology to diagnose trigger concentration and shared failure states before selecting candidates. Keep the deckbuilder's final evals and approval gate. If the skill is missing, disclose reduced checks and perform the same analysis inline.

## A. BUILD

1. Ask for the commander and the table constraints (above).
2. **Define the plan** (principles §4): the archetype or a declared hybrid (archetypes.md), a log line, 2–3 steps, the commander's role, and the wincon(s). Confirm it with the user before filling slots.
3. **Fill the skeleton by role** (§1) using EDHREC theme pages and the archetype's `tag` page, not the blended average deck (§6.1). Cover every part in the archetype's block. Prefer cards that fill two roles. Adjust the plan mix to the commander and archetype (§4). Use the card-swap discovery and dependency checks as the skeleton develops.
4. **Shape the curve** (§2) to the plan, and match ramp to the commander's MV (§5).
5. **Lands** via the formula (§3): run `deck-stats`, compute avgMV and the cheap count, show the arithmetic, round up. Then build the mana base per §3a and size colors with §3b (show the arithmetic): colored sources (untapped for turn-1 plays), tapped-land budget, basics for every fetch effect.
6. **Check constraints**: total price, Game Changer count, Spellbook combos against the combo rules, bracket estimate. Fix violations with justified swaps, preferring same-role changes.
7. **Run the evals** (§7) on the draft. Apply §8c–d to draft revisions. Address failures with justified swaps or document heuristic exceptions. Offer an `rk-mtg-goldfish` mana check before the user buys anything.
8. Show the list grouped by primary function, with counts vs. targets. After the user's OK, write an Archidekt-importable list (`1 Card Name` lines only) to `~/mtg/<deck>.txt` via `rk-mtg-scryfall write-deck`.

## B. REVIEW / CUTS

1. Load the deck (Archidekt URL → `fetch --out`, or `~/mtg/<deck>.txt`). Read `~/mtg/<deck>.log.md` if it exists, plus memory notes for this deck. **If play experience is missing, invite it** (1–3 questions, as in C.1): which cards win games or feel strongest, what usually kills or stalls the deck, and how the table treats it (e.g. targeted early). Cards named as winners count as vouched; a recurring complaint is a problem to rank in B.6. Do not invent playtest observations or block a requested provisional review on missing answers.
2. Run `deck-stats` and `prices`. Check budget and GC count first; constraint violations are problems before anything else.
3. **Identify the plan** before tagging, because it decides what counts as Enabler, Payoff or off-plan. Run `archetype-match` on 3–5 likely slugs (archetypes.md, How to use it). From the commander, the list and that output, state the archetype, log line, steps, commander role and wincons, and name any second package the match shows. Map the engines, true win condition and dependencies (§8a). Invite correction; proceed provisionally if confirmation is unavailable, and record assumptions.
4. **Tag every card** (§1 tags, with secondaries) from the full oracle text, never a truncated excerpt (a card's last line is often its engine), one row per card in a table with `Qty | Card | Primary | Secondaries | MV | Hits` columns (Hits: what a Targeted card answers). Get every role count from `scripts/role_counts.py`, never by hand. Keep the tag table available; lead with the plan and findings. Record effective costs separately from MV (§8b).
5. **Run the evals** (§7) and engine checks (§8): show evidence and status for each row, plus turn mapping, availability versus castability, and failure scenarios, including trigger and dependency concentration for affected roles. Never present unrun checks as passes.
6. **Rank supported findings**, allowing fewer or none. Apply §8c to classify the evidence and rank by impact and frequency. Use §6 to break ties.
7. **Compare no change, minimal repair and further swaps** with `rk-mtg-card-swap` (§5, §8d). For justified changes show cut → add, role, reason and price delta. Prefer same-role swaps and role compression; justify cross-role trades with remaining coverage and marginal value (§8c–d). **Before cutting a card, check it against the commander's text** and state the interaction in one line (e.g. "pumps the commander's power, which sets its burn"; "none"). A card that multiplies or protects the commander's own engine is central to the plan: ask before cutting it, whatever its tag says.
8. **Recount after the proposed changes** (eval E13): show before → after for each role, the curve, the land formula (`land_formula`, from avgMV and `cheap_mana_draw_mv_le_2`; cutting cheap ramp raises it) and the total price on the agreed basis (including cuts, missing prices and coverage), and re-run failed and affected evals. Recheck the merged package's combos, anti-synergies, dependency coverage and user-defined valuation. Compare bottleneck metrics, not just role counts (§8d). Take the numbers from `role_counts.py` with `--cut`/`--add`. Give the final gameplay judgment (§8d) and wait for approval. If keeping the list, skip swap-only checks and report what to watch.

## B+. DEEP REVIEW (opt-in)

When the user asks for a deep, thorough or full review, follow [deep-review.md](deep-review.md) instead of B.5–B.8: four parallel lens subagents (mana & curve, vegetables & interaction, plan & synergy, opponent at the table) split the evals, then a verifier checks the merged swaps. It costs several times a normal review, so don't start it unasked. The ground rules above still apply.

## C. PLAYTEST LOOP

Log file: `~/mtg/<deck>.log.md`, append-only. Create it with a `# <Deck> playtest log` header if missing.

1. The user reports a game in free text. If it's vague, ask **1–3 targeted questions**, e.g. "Did you miss land drops? By what turn?", "Which cards sat in hand uncast?", "What killed you or stalled you?"
2. **Append one entry** in exactly this format:

   ```
   ## YYYY-MM-DD — <W/L, turn, opponents if known>
   - Felt: <user's words, lightly trimmed>
   - Stars: … | Duds: … | Stuck in hand: …
   - Game state: <developing, parity, winning, losing or unknown> — <threat or resource gap if known>
   - Problems: <screw/flood, no answers, ran out of gas, too slow, …>
   - Changes made: <cut → add> (or "none")
   ```
3. **Read the whole log** before suggesting anything. Tally recurring problems and cards across entries, and show the tally.
4. **Act only on patterns**: a problem in 2+ games, or a card that disappointed repeatedly. A single flop is not a cut unless the user says so. When nothing is a pattern yet, say "no change yet" and what to watch for next game.
5. Revisit the relevant quadrant and recovery scenario for recurring problems. Map each pattern to a role with §7's symptom table (e.g. "ran out of gas" → Draw, "no answers" → Targeted/Mass, "screw" → lands/ramp, recomputed with §3). Use B.6–8 to compare a minimal fix with keeping the list and any larger package.
6. After the user decides, update **that entry's** `Changes made:` line with the accepted swaps (the only edit allowed to an existing entry). Then write the accepted swaps to the deck file.

## Output style

Lead with the actual plan, strengths, bottlenecks and proposals, not a full card dump. Separate verified results, estimates and untested assumptions. Keep tables compact. Cite principles.md sections (e.g. "§5 non-stacking") rather than restating them.

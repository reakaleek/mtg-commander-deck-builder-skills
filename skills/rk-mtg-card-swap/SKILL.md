---
name: rk-mtg-card-swap
description: "Evaluate a specific Commander card, what to cut for it, alternatives, or targeted role upgrades in an existing deck. Use for focused swap packages or a diagnosed need delegated by mtg-deckbuilder; not whole-deck diagnosis, piloting or raw card lookup."
---

# Commander card swaps

Optimize the change, not the standalone card. Load references at the relevant step: [dependency-analysis.md](dependency-analysis.md) for role coverage, [discovery.md](discovery.md) when searching, [evaluation.md](evaluation.md) for candidate fit, and [swaps.md](swaps.md) for cuts and package validation. Do not load discovery for a named-card assessment unless alternatives are requested or needed. Regression examples are for manual testing, not runtime guidance.

## Inputs and boundaries

Accept the full list and all command-zone cards, confirmed or provisional plan, role tags and counts if available, actual bottleneck or requested card, table rules, budget and price basis, and review ledger (vouched/disliked cards, observed failures, rejected candidates, proposed and accepted changes). Reuse known answers; ask only for missing essentials. If the deck is unavailable, offer a conditional fit assessment, not a validated swap.

Separate official legality/bracket from house rules and soft pilot preferences. Support configurable Game Changer limits and valuation formulas, combo restrictions (including mandatory loops), budget ceilings and sequencing preferences. Never assume a particular table's rules. Precedence: legality, agreed hard constraints and permissions; explicit user decisions; verified evidence; deck-specific marginal benefit; diagnostic heuristics and soft preferences. Report conflicts instead of relaxing constraints. Never write the deck file; return proposals to the caller or user.

## Helpers

Resolve installed skills by name, run their documented commands from their skill directories, and use --help for unclear flags. Use only a helper's explicitly documented fallback when the helper fails; otherwise mark affected checks unknown. Use rk-mtg-scryfall for full Oracle text (all faces), collection, search, deck-stats, prices and validate-deck; rk-mtg-edhrec for themes and candidate leads; rk-mtg-spellbook for included/almost-included combos and bracket; rk-mtg-archidekt for deck URLs; rk-mtg-goldfish optionally for supported measurements. Use mtg-deckbuilder's principles and role_counts.py for its role taxonomy and recounts when available; do not reinvent its numerical targets. If data or helpers are missing, identify unverified gates and mark proposals provisional; never guess prices, flags or text.

## Workflow

1. Establish the job and baseline deck state. Classify evidence and severity using evaluation.md. Define success and alternative lines before searching.
2. Profile the existing role's enablers, events, shared prerequisites and failure states before searching. See dependency-analysis.md.
3. If discovery is needed, derive search predicates from deck behavior and coverage gaps; follow discovery.md. Include underplayed and inexpensive fits. For a named candidate, proceed to screening.
4. Screen full Oracle text, identity, legality, price, Game Changer status and unwanted interactions. Check candidate enablers and failure-state coverage before presenting it.
5. Apply evaluation.md equally to the incumbent and candidate, including timing, cost, decision richness and anti-synergies.
6. If a swap is requested, find cuts with explicit opportunity costs; respect the ledger. Reevaluate cuts after all proposed adds. Do not force a swap.
7. Use swaps.md to compare no change, minimal repair and larger packages. Validate the entire resulting package, then give the final gameplay judgment and return evidence, before/after coverage, total value and unresolved checks. Stop at a small high-confidence set; allow no change.

## Output

Lead with the decision and strongest gameplay reason, including when to keep the current list. Each cut → add includes reason, gained/lost roles and dependencies, price delta, and confidence. For each pair, explain changes to both functional coverage and game plan roles (Enabler, Payoff, Enhancer). Show the key rejected alternatives and why, especially when they look attractive generically. Distinguish measured results, illustrative sequences and unknowns. Keep pending proposals distinct from accepted changes. For a deckbuilder handoff include the resulting list in memory/scratch only, updated ledger, role/count changes and remaining validation obligations.

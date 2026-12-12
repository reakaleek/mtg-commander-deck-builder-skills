---
name: rk-mtg-card-swap
description: "Discover and evaluate Commander card additions, cuts and swap packages for an existing deck. Use for card fit, alternatives, what to cut, targeted upgrades, or when mtg-deckbuilder delegates a diagnosed need."
---

# Commander card swaps

Optimize the change, not the standalone card. Read [discovery.md](discovery.md), [dependency-analysis.md](dependency-analysis.md), [evaluation.md](evaluation.md), and [swaps.md](swaps.md). [examples.md](examples.md) contains behavioral regression cases, not default recommendations.

## Inputs and boundaries

Accept the full list and all command-zone cards, confirmed or provisional plan, role tags and counts if available, actual bottleneck or requested card, table rules, budget and price basis, and review ledger (vouched/disliked cards, observed failures, rejected candidates, proposed and accepted changes). Reuse known answers; ask only for missing essentials. If the deck is unavailable, offer a conditional fit assessment, not a validated swap.

Separate official legality/bracket from house rules and soft pilot preferences. Support configurable Game Changer limits and valuation formulas, combo restrictions (including mandatory loops), budget ceilings and sequencing preferences. Never assume a particular table's rules. Never write the deck file; return proposals to the caller or user.

## Helpers

Resolve installed skills by name, run their documented commands from their skill directories, and use --help for unclear flags. Do not substitute ad-hoc HTTP. Use rk-mtg-scryfall for full Oracle text (all faces), collection, search, deck-stats, prices and validate-deck; rk-mtg-edhrec for themes and candidate leads; rk-mtg-spellbook for included/almost-included combos and bracket; rk-mtg-archidekt for deck URLs; rk-mtg-goldfish optionally for supported measurements. Use mtg-deckbuilder's principles and role_counts.py for its role taxonomy and recounts when available; do not reinvent its numerical targets. If data or helpers are missing, identify unverified gates and mark proposals provisional; never guess prices, flags or text.

## Workflow

1. Establish the job and baseline deck state. Record actual observed failures separately from hypotheses.
2. Profile the existing role's enablers, events, shared prerequisites and failure states before searching. See dependency-analysis.md.
3. Derive search predicates from deck behavior and coverage gaps; discover candidates per discovery.md. Include underplayed and inexpensive fits.
4. Screen full Oracle text, identity, legality, price, Game Changer status and unwanted interactions. Check candidate enablers and failure-state coverage before presenting it.
5. Compare incremental benefit, effective cost, timing, decision richness and anti-synergies using evaluation.md.
6. Find cuts with explicit opportunity costs; respect the ledger. Reevaluate cuts after all proposed adds. Do not force a swap.
7. Validate the entire resulting package per swaps.md; return evidence, before/after coverage, total value and unresolved checks. Stop at a small high-confidence set; allow no change.

## Output

Lead with the need and strongest proposals. Each cut → add includes reason, gained/lost roles and dependencies, price delta, and confidence. Show the key rejected alternatives and why, especially when they look attractive generically. Distinguish measured results, illustrative sequences and unknowns. Keep pending proposals distinct from accepted changes. For a deckbuilder handoff include the resulting list in memory/scratch only, updated ledger, role/count changes and remaining validation obligations.

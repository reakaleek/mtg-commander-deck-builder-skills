# Manual skill regression checks

Run in fresh agent sessions with the same deck, constraints and model where possible. Record the commit, model/runtime, prompt, response, tool evidence and pass/fail/unknown. Do not expose expected behavior to the agent. These are manual checks, not CI LLM calls.

| Prompt | Expected primary skill |
| --- | --- |
| Review this entire Commander deck | mtg-deckbuilder |
| What should I cut for this card? | rk-mtg-card-swap |
| Improve this deck's draw package | rk-mtg-card-swap |
| How do I pilot this list? | rk-mtg-commander-deck-playbook |
| Fetch this Archidekt URL | rk-mtg-archidekt |
| Review this Archidekt URL | mtg-deckbuilder (Archidekt helper) |
| Look up this card's Oracle text | rk-mtg-scryfall |
| Goldfish this deck | rk-mtg-goldfish |

For a targeted assessment, verify it does not run an unsolicited full review. For a playtest report without a recurring problem, verify it does not propose swaps. For a full review, verify all required checks are still performed or marked unknown. For all proposals verify no canonical deck write before specific approval.

See [card-swap.md](card-swap.md) for the existing behavioral regression scenarios.

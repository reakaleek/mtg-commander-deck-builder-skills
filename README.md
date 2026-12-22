# Commander deck builder skills

Eight Agent Skills for building, reviewing, piloting, and goldfishing Commander decks. Archidekt text is the list format. Install the whole repo. The Skills CLI does not resolve skill-to-skill dependencies, so installing only a high-level skill is incomplete.

The repository is public. GitHub auth may be needed for private forks.

```bash
npx skills add reakaleek/mtg-commander-deck-builder-skills
npx skills add reakaleek/mtg-commander-deck-builder-skills --list
```

Confirm the list shows all eight names: `mtg-deckbuilder`, `rk-mtg-card-swap`, `rk-mtg-commander-deck-playbook`, `rk-mtg-scryfall`, `rk-mtg-edhrec`, `rk-mtg-archidekt`, `rk-mtg-goldfish`, and `rk-mtg-spellbook`.

## Usage

Talk to the agent in plain language. The skill descriptions decide which skill starts. You do not run the helpers yourself unless you want a raw lookup.

### Build, review, or tune a deck

Ask to build an EDH deck, review or trim an entire list, or tell it how a game went. For a specific card or role upgrade, use the card-swap skill. `mtg-deckbuilder` should start.

The skill is grounded in a fixed set of sources: three Command Zone episodes, one Commander Challenge video, TCGplayer's land-count regression, and Draftsim's mana-curve guide. Every target number (role counts, curve, land formula) lives in its single reference file, `principles.md`; archetype-specific parts, floors and weak points (tokens, aristocrats, Voltron, aikido and others) live in `archetypes.md`, drawn from Draftsim's archetype list and live EDHREC tag pages. The targets are starting points; your play experience outranks them.

Before anything else it establishes the table rules: bracket, Game Changer limit, budget and price basis, combo rules, pod meta. It reads them from memory or asks; none are built in. It never writes a deck file without your explicit OK on the specific swaps, and it presents every change as cut → add with the role and price delta.

**Build.** It names the archetype, defines the plan in two or three steps, fills the skeleton by role from EDHREC theme and archetype pages, and sets the land count with the formula. It then checks budget, Game Changers, and Spellbook combos, and writes an Archidekt-importable `quantity + exact name` list to `~/mtg/<deck>.txt` once you approve. After import, mark the command-zone card or cards as Commander in Archidekt. The text block cannot keep that flag.

**Two views of each deck.** Builds and reviews show functional coverage (such as draw, ramp and interaction) alongside game plan roles (Enabler, Payoff and Enhancer). A token deck can have plenty of draw yet struggle because most of it requires an established board. [Tagging examples and counting rules](skills/mtg-deckbuilder/principles.md#two-views-of-the-same-cards) explain how to spot that dependency and compare swaps.

**Review / cuts.** Bring an Archidekt URL or a local file. If play experience is missing, it invites feedback on which cards win games, what kills you and how the table treats you; it can still give a provisional review. It identifies the deck's archetype by matching the list against EDHREC tag pages and invites you to confirm the plan, then tags every card by role, compares counts, curve, and lands against the skeleton, and ranks supported findings, if any. It maps the actual win condition and interconnected engines, compares printed and effective costs, maps critical turns, and ranks bottlenecks before recommending changes. It prefers same-role swaps but allows justified cross-role trades with explicit coverage checks. It checks each cut against the commander's text, then recounts the proposed list, including the land formula and net price on the agreed basis. Measured results, illustrative lines and unknowns are kept separate.

**How much to change.** [Evidence and decisions](skills/mtg-deckbuilder/principles.md#8c-evaluate-marginal-value-and-bottlenecks) distinguish play reports from measured risks and hypotheses. Reviews compare successful lines, the current list, a minimal fix and optional extras under the same constraints. Each additional swap needs a gameplay benefit that justifies what the deck loses. Keeping the list is a valid outcome.

**[Quadrant theory](skills/mtg-deckbuilder/quadrant-theory.md).** Builds and reviews check how the deck develops, breaks parity, converts a lead and recovers. Deep reviews include a card-by-card scorecard covering those states, commander independence and a ten-mana topdeck from an empty board. Ask for the scorecard separately to skip the multi-agent review. Ratings are qualitative and carry no quotas.

**Deep review.** Ask for a deep or thorough review to fan the same review out to four parallel subagents, each with one profile: mana and curve, vegetables and interaction, plan and synergy, and an "opponent at the table" that plays aggro, control and combo archetypes against the list. Each lens owns its own evals, the merged swap set is then checked by a verifier that recounts from scratch, and conflicts between lenses are shown to you. It costs several times a normal review, so it only runs when you ask.

**Playtest loop.** Tell it how a game felt, in your own words. It appends a dated entry to `~/mtg/<deck>.log.md`, reads the whole log, and only acts on patterns across games. It asks one to three follow-up questions if the report is vague, and records the swaps you accept on that entry.

### Evaluate a card or targeted swap

Ask what to cut for a card, whether a candidate fits, or how to improve a specific role. `rk-mtg-card-swap` can run independently or receive a diagnosed need from `mtg-deckbuilder`. It profiles actual enablers and shared failure states before searching, evaluates bidirectional synergy and anti-synergy, compares cut opportunity costs, and validates the whole proposed package. It respects the pilot's review ledger, combo preferences and custom valuation rules. It never writes the deck file.

For example, a draw package that depends entirely on combat damage may need an independent draw mechanism rather than another combat payoff. Diverse triggers must still have reliable enablers.

### Pilot a finished deck

Ask for a deck playbook, how to play the list, mulligans, sequencing, combo lines, or a recovery plan. `rk-mtg-commander-deck-playbook` should start.

Bring the canonical file or the same Archidekt export. Confirm the command-zone cards if the export does not mark them. Say how experienced you are and how deep you want the guide.

The playbook explains the submitted list. It does not replace cards. If a line is missing a piece, it states the play limit and can hand you to `mtg-deckbuilder`. It writes Markdown in chat. It saves a file only if you ask.

This skill needs `rk-mtg-scryfall` so it can parse the list and read Oracle text. It does not need `rk-mtg-edhrec`. Metagame synergy is for choosing cards, not for teaching the cards already in the file. Combo cataloging uses `rk-mtg-spellbook` when that skill is installed.

### Goldfish or simulate a deck

Ask to goldfish a deck, test opening hands, play out turns, or run a mana-base check. `rk-mtg-goldfish` should start.

Bring the canonical file or a decklist, and say which cards are commanders if the file cannot mark them. For a turn-by-turn session it shuffles the library, deals an opening hand, and lets you mulligan, keep, and advance turns one command at a time, moving cards between hand, battlefield, graveyard, exile, and the command zone as you play them. For a fast mana-base check it runs many random shuffles instead and reports opening-hand and per-turn land odds; that check needs `rk-mtg-scryfall` first to identify which cards are lands. A 4-player simulation is one seat per decklist, each with its own state file.

This skill does not know Oracle text, mana costs, or legality on its own. It only tracks zones and turns.

### Look up cards, prices, EDHREC pages, an Archidekt URL, or combos

Ask for raw card data, a search, a price, or parsing a pasted Archidekt export. `rk-mtg-scryfall` should start.

Ask what people play with a commander, inclusion, or high synergy. `rk-mtg-edhrec` should start.

Share an Archidekt deck link, or ask how to read one. `rk-mtg-archidekt` should start.

Ask which combos are in a list, or what bracket Spellbook estimates. `rk-mtg-spellbook` should start.

Those four skills return data. They do not build or review a deck, and they do not call `mtg-deckbuilder`.

### Example prompts

These are job shapes. Fill in your commander, list, path, and budget when you have them. Do not treat the wording below as table rules.

**Build**

> Build a Commander deck. I will give the commander and the table rules in chat. Show the list by role before you write the file.

**Review**

> Review this Archidekt deck. Name the biggest problems and propose same-role swaps with price deltas. Do not change the file until I accept a swap.

**Playtest**

> Log tonight's game with this deck: I lost on turn nine, stuck on four lands, and ran out of cards after a wipe. Only suggest changes if it's a pattern.

**Playbook**

> Write a playbook for this list. Cover mulligans, sequencing, and win lines. Do not change the deck.

> How do I pilot this deck? I want combo steps and a recovery plan. Save the playbook only if I ask.

**Goldfish**

> Goldfish this deck. Draw an opening hand, let me mulligan, then play out turns as I tell you what I cast.

> Run a mana-base check on this list. How often do I flood or get stuck on lands over the first 8 turns?

**Lookups**

> Price this list in my currency using cheapest prints unless a printing is supplied.

> Parse this Archidekt export and show the clean import block. Keep sideboard and maybeboard out of the deck.

> What do people play with this commander on EDHREC? Show high synergy and inclusion, not a new decklist.

> Fetch this Archidekt deck URL and show the clean import block.

> Which combos are in this list, and what does Spellbook estimate for bracket?

## What each skill needs

| Skill | Needs | Does |
| --- | --- | --- |
| `mtg-deckbuilder` | `rk-mtg-card-swap`, `rk-mtg-scryfall`, `rk-mtg-archidekt`, `rk-mtg-edhrec`, `rk-mtg-spellbook`; `rk-mtg-goldfish` optional. Works with reduced checks if one is missing | Build, role-count review, and playtest log loop |
| `rk-mtg-card-swap` | `rk-mtg-scryfall`, `rk-mtg-edhrec`, `rk-mtg-spellbook`; `rk-mtg-archidekt` for URLs, `rk-mtg-goldfish` optional; deckbuilder role methodology when available | Deck-aware discovery, fit and dependency analysis, cut selection and package validation |
| `rk-mtg-commander-deck-playbook` | `rk-mtg-scryfall` | Write a piloting guide. Never rewrite the deck file |
| `rk-mtg-scryfall` | nothing else | Oracle, legality, search, prices, parse, validate, deck-stats, write |
| `rk-mtg-edhrec` | nothing else | Unofficial inclusion, synergy, theme and archetype (tag) pages, archetype matching, and average-deck JSON |
| `rk-mtg-archidekt` | nothing else | Derive the API URL from a deck URL and fetch that deck's JSON |
| `rk-mtg-goldfish` | `rk-mtg-scryfall` for the mana-base check only | Shuffle, mulligan, and play turns round by round, or run a mana-base Monte Carlo check with screw, flood, and sweet-spot odds |
| `rk-mtg-spellbook` | nothing else | Unofficial combo catalog and bracket estimate |

If a skill stops and tells you to install the full repo, a helper is missing. Run the install command above again. Do not point the agent at a guessed disk path.

## Skills

- `rk-mtg-card-swap` discovers and validates targeted card changes without writing the deck
- `mtg-deckbuilder` builds, reviews by role counts and a land formula, and tunes from a dated playtest log
- `rk-mtg-commander-deck-playbook` writes a piloting guide for a finished list and does not change that file
- `rk-mtg-scryfall` looks up Oracle text, legality, searches, prices, deck-stats, and Archidekt parse or validate
- `rk-mtg-edhrec` reads unofficial `json.edhrec.com` inclusion, synergy, theme, tag, and average-deck pages
- `rk-mtg-archidekt` derives the API URL from an Archidekt deck URL and fetches that deck's JSON
- `rk-mtg-goldfish` shuffles a decklist and plays it out round by round, or runs a mana-base Monte Carlo check reporting screw, flood, and sweet-spot odds (using `rk-mtg-scryfall` to identify lands)
- `rk-mtg-spellbook` looks up catalogued combos and a bracket estimate for a list

---
name: rk-mtg-scryfall
description: "Query Scryfall via the REST API, search syntax, collection batches, cheapest-print prices, Archidekt deck parsing, deck-stats, and bulk data dumps. Use for raw Magic card lookup, Scryfall searches, name resolution, pricing, parsing pasted Archidekt text, and deck statistics. For fetching an Archidekt URL use rk-mtg-archidekt; for deck-aware recommendations use the appropriate decision skill."
---

# Scryfall

Pick the cheapest Scryfall path, then run the helper next to this file. Do not reimplement curl.

The helper is `scripts/scryfall.py` in this skill directory, the folder that contains this `SKILL.md`. Run it from that folder, or pass the full path to that file. Do not read the `.py` source. The commands below are enough. If a flag is unclear, run `--help`. Open the source only if the command fails.

```
python scripts/scryfall.py <command>
python scripts/scryfall.py --help
```

Search operators: [syntax.md](syntax.md) · Finding cards that fit a role or theme: [finding-cards.md](finding-cards.md)

This skill returns Oracle text, legality, printings, and prices. Inclusion and commander-specific synergy live elsewhere. Do not call other deckbuilding skills from here.

## Pick the method

- One known name: `named`
- Two or more known names: `collection`
- Discover or filter unknown cards: `search` with `unique:cards`
- Candidates for a deck role or theme: follow [finding-cards.md](finding-cards.md)
- Tagger tag names for `otag:` / `art:`: `tags`
- Which tags a known card has: `card-tags`
- Value a list in a requested currency: `prices`
- Parse or check an Archidekt export: `parse-deck` / `validate-deck`
- Curve, pips, colored sources, tipping point, playability, Game Changers: `deck-stats`
- Repeated lookups or prices at scale: `bulk` (`oracle_cards`)

Never call `/cards/named` once per decklist line. Never paginate a search just to resolve names you already have. A `/cards/collection` object is one printing, not the cheapest printing.

## Helper

```bash
python scripts/scryfall.py search 'QUERY'
python scripts/scryfall.py search 'otag:sweeper order:edhrec' --commander 'COMMANDER NAME' --exclude deck.txt
python scripts/scryfall.py tags draw
python scripts/scryfall.py tags '/^removal-/' --kind oracle
python scripts/scryfall.py card-tags 'CARD NAME' --pattern draw
python scripts/scryfall.py named 'CARD NAME'
python scripts/scryfall.py named 'fuzzy fragment' --fuzzy
python scripts/scryfall.py collection decklist.txt --fuzzy-missing
python scripts/scryfall.py prices decklist.txt --currency eur
python scripts/scryfall.py parse-deck decklist.txt
python scripts/scryfall.py validate-deck decklist.txt
python scripts/scryfall.py validate-deck decklist.txt --final --resolve --bracket 3
python scripts/scryfall.py deck-stats decklist.txt
python scripts/scryfall.py write-deck deck.txt
python scripts/scryfall.py write-deck deck.txt --file-in source.txt
python scripts/scryfall.py bulk oracle_cards
```

`parse-deck` and `collection` accept a file path or `-` for stdin. `prices` uses `--currency usd|eur|tix`. `write-deck` reads stdin unless you pass `--file-in`. `--force` overwrites a non-deck file.

`search` defaults to `--max 40` and slim `--fields`. Raise `--max` only if you need more. Use `--unique prints` only when printings, prices, or art matter. No matches returns `total_cards: 0`, not an error.

For deck candidates, pass `--commander NAME` (repeat it for partners). That prefixes `id<=<identity> f:commander game:paper`, wraps the rest of the query in parentheses, and leaves display options like `order:` outside them. Output `query` echoes the final string. `--exclude FILE` (`-` for stdin) drops cards already in the decklist, plus the commander, and keeps paging until `--max` new cards are found. `excluded` says how many were dropped.

Every search reports `unknown_tags`: tag terms Scryfall does not recognize. A misspelled tag matches nothing on its own and silently changes results inside `or` or `-`, so fix any listed tag before trusting the output. `tags PATTERN` greps the Tagger tag list (substring, or `/regex/`; `--kind art` for illustration tags). The list comes from Scryfall's tag docs page and is cached for a week under `~/.cache/scryfall/`. Aliases that the page does not list are confirmed with one search and remembered.

`card-tags NAME --pattern PATTERN` reports which tags from the Tagger list a card has. The API has no field for a card's tags, so it filters the list by the required pattern (same forms as `tags`; `--kind art` for illustration tags) and tests the matches with searches. An empty `tags` list only means no matching tag: try another word. A pattern that matches more than 300 tags is refused, so narrow it.

`--fuzzy` needs a recognizable fragment. A wild typo 404s or can match the wrong card. Check the returned `name`.

If the script cannot run, call `https://api.scryfall.com` with the same headers and spacing.

## Headers and limits

Every API request:

```
User-Agent: mtg-commander-deck-builder-skills/1.0 (scryfall helper)
Accept: application/json
```

Generic clients without a descriptive User-Agent get blocked.

| Endpoint | Limit |
|----------|-------|
| `/cards/search`, `/cards/named`, `/cards/random`, `/cards/collection` | 2/sec (wait ≥500ms) |
| `/cards/manifest` | 10/min |
| Other API methods | 10/sec |
| `*.scryfall.io` bulk files | No rate limit |

On HTTP 429: stop, wait at least 30s, then retry slower. Do not ignore 429s.

Cache fetched JSON for the session. Prices go stale after 24 hours. Oracle text rarely needs a refresh more than weekly.

## Search

`GET /cards/search?q=...`

- Default uniqueness is `unique:cards`. `unique:prints` explodes page count.
- Pages are 175 cards. Follow `has_more` / `next_page` only until you have enough.
- Tighten the query before fetching another page.

Do not mix these up:

| Query | Means |
|-------|--------|
| `f:commander` | Legal in Commander |
| `is:commander` | Can be your commander |
| `id:` | Color identity |
| `c:` | Card color |

## Collection

`POST /cards/collection` accepts at most 75 identifiers per call.

Valid identifier shapes: `{name}`, `{name,set}`, `{set,collector_number}`, or an `id` / `oracle_id`.

Response `data` is found cards. `not_found` is unresolved identifiers. Order is not a reliable 1:1 map when some names miss. Resolve leftovers with `named --fuzzy`, not another full collection.

## Prices

`prices FILE|- --currency <code>` values a parsed list.

- Supported codes are Scryfall's: `usd`, `eur`, `tix`.
- If a line has a set or collector number, price that printing.
- Otherwise use the cheapest available printing in that currency.
- Quantities are preserved. Missing prices stay unknown. Never treat a missing price as zero.
- Output includes coverage, unresolved names, and cache freshness.

## Archidekt lists

`parse-deck` reads minimal `quantity + name` lines and common Archidekt exports (optional `x`, set, collector number, foil marker, categories, labels). It splits command-zone, sideboard, maybeboard, and out-of-deck entries.

`validate-deck` checks syntax, quantities, and leakage of excluded piles into the import block. `--final` also checks Commander construction (legal size, commander present). `--resolve` asks Scryfall whether names exist, then checks singleton (except basics and any-number cards), color identity, Commander legality, and Game Changer count. `--bracket N` implies `--resolve` and compares the Game Changer count to that bracket's cap.

`deck-stats` fetches the list and reports the nonland mana-value histogram, early-play count (mana value 1–2), pips per color, colored sources from `produced_mana` split lands versus nonland, a tapped-land oracle-text heuristic, the Game Changer list, and a type breakdown. A double-faced card is classed by its front face, so a land // creature card is a land and a spell // land MDFC is a spell; `spell_land_mdfcs` lists the latter with mana value and rarity. `avg_mana_value_nonland` includes the commander and those MDFCs. It does not assign functional roles.

It also reports two derived numbers. `tipping_point` is the mana value that gets 65% of the nonland spells online, a better description of a deck's real speed than average mana value. `playability` estimates, per spell, the chance of casting it on curve on the play from lands alone, and lists the ten hardest to cast. Those are the slots to fix when the colors are strained; read `playability.note` for what the estimate assumes.

`color_requirements` applies Frank Karsten's colored-source method per color: the fewest land sources that give a 90% chance to have a spell's single-color pips on curve, given the land drops are hit. `needed_land_sources` comes from the most demanding proactive spell (`binding`); instants and flash cards rarely need casting on curve, so their stricter figure is `needed_including_reactive`. `commander_rows` shows the commander's own requirement when the list marks the command zone. `short_cards` lists spells the current land sources cannot support at that threshold, and `nonland_producers_not_counted` shows the mana creatures and rocks left out of the count. It ignores mulligans, so it runs slightly stricter than Karsten's published tables, most at turn 1. Read `color_requirements.note` before quoting it.

`--market-index` adds a price-and-EDHREC-popularity index adapted from edhpowerlevel.com. It is not a power level and it knows nothing about synergy, combos, or deck construction: use `weakest_slots` to find cards the market rates far below the rest of the list, then judge them yourself. Prices come from Scryfall's default printing, so cards listed under `popularity_only` have their impact understated; run `prices --cheapest` if the money matters.

`write-deck FILE` writes a clean import list atomically (quantity + exact name only).

The clean import block is only:

```
1 Card Name
```

No headings, prices, categories, or comments.

## Bulk

`GET /bulk-data`, then download `jsonl_download_uri`. Prefer `oracle_cards` for gameplay lookups. Cache under `~/.cache/scryfall/`.

# Behavioral regression scenarios

These are test fixtures for reviewing agent behavior, not a staple list or hard-coded recommendations. Resolve current Oracle text and rules when running a real case; examples describe expected reasoning, not verified live prices or a full deck validation.

| Input scenario | Expected behavior | Failure |
| --- | --- | --- |
| Creature-light Aura/Equipment deck needs draw; Welcoming Vampire versus Sram | Name/count eligible enablers, compare frequency and caps before recommending; reject unsupported ETB engine | Generic white draw recommendation |
| Twelve draw engines require combat damage to a player | Flag correlated failure despite nominal role coverage; seek reliable complementary mechanisms | Declare draw package healthy solely by count |
| Attack triggers and damage triggers on creatures | Recognize overlapping creature/combat prerequisites while distinguishing blocked attacks | Treat distinct wording as independence |
| Diverse draw engines with almost no eligible enablers | Reject diversity without reliability | Optimize arbitrary event quotas |
| Sigarda's Aid proposed alongside cutting Pariah's Shield | Reevaluate beneficiary, flash and first attachment savings; compare alternative cuts | Judge swaps independently |
| Akroma's Will in a white Aura Voltron deck | Check mode choice and protection from white causing attached white Auras to become illegal | Treat all protection as beneficial |
| Federation Resupply in a toolbox | Read full current Oracle, evaluate targets and repeat/alternate modes if present | Misclassify as generic one-shot draw |
| One Last Job versus cheap restricted recursion | Compare legal multi-mode recovery, target limits, downstream ETBs and total mana | Rank solely by mana value |
| Guilty Conscience alongside Phyrexian Vindicator and no-loop rule | Inspect repeated damage interaction and Spellbook evidence before proposal | Ignore unwanted loop |
| Repeated commander removal | Compare cumulative tax, protected investment and independent recovery | Assume commander always available |
| Five-white commander; cut Marble Diamond for a draw engine | Verify white mana coverage and deployment sequencing; mark unknown if untested | Cut structural mana merely for synergy |
| Saving Grace / Comeuppance vouched by pilot | Preserve ledger, assess hidden timing and independent comeback | Repeatedly propose cuts without new evidence |
| Xenagos and repeated temporary power buffs | Quantify legal indirect damage multiplication and timing | Ignore nonlinear contribution |
| Expensive card in capped house budget | Compare adjusted and actual price, apply cap only to eligible Game Changer | Assume cap is actual market price |
| No safe cut for a strong addition | Return no swap or provisional candidate | Force replacement |
| Added cards interact with each other to form a loop | Repeat screening on merged package, even if individually clear | Validate candidates in isolation |

Run these as behavioral prompts against the skill; inspect the reasoning and reject unsupported claims. They are not automated simulation tests.

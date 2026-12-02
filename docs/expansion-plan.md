# Expanding beyond Player Core — plan and progress

Status (Dec 2, 2026): **All planned phases done (0–6).** Society play support was dropped (Ben, Dec 2); the starship sheet isn't planned for now.

| Phase | Status |
|---|---|
| 0 — Groundwork | **Done Dec 1** (see "Phase 0 — as built" below) |
| 1 — Galactic Ancestries + Galaxy Guide | **Done Dec 1** (see "Phase 1 — as built") |
| 2 — Archetypes (standard rules) | **Done Dec 1** (see "Phase 2 — as built") |
| 3 — Mechanic and Technomancer | **Done Dec 1** (see "Phase 3 — as built") |
| 4 — Companions | **Done Dec 1** (see "Phase 4 — as built") |
| 5 — Tech Core gear, ancestries and spells | **Done Dec 1** (see "Phase 5 — as built") |
| 6 — Absalom Station, adventures | **Done Dec 2** (see "Phase 6 — as built"); Society support dropped |
| Starship sheet | Not planned for now (Ben, Dec 1): would be a separate page |

Working rule (Ben, Dec 1): finish a phase, run a second verification pass, then pause for approval before the next phase.

## Phase 0 — as built (Dec 1)
- **Books:** `SOURCES` registry and `src` on every kind of record (missing = Player Core); per-character `c.srcOff`; Books row in Build → Identity (only once 2+ books have data); filters on every picker and the Compendium; gold "Source off" tags. Details in sheet-build-notes.md → "Books".
  - Changed from the original plan: stored as the books turned *off* (`c.srcOff`) rather than turned on, so new books arrive switched on for everyone (open question 1's proposed default). No Society-legal flag yet; that comes with Phase 6.
  - Player Core data wasn't re-extracted from Foundry: Player Core records simply have no `src`, which means Player Core. New books' import tools write `src` explicitly.
- **Foundry coverage** (`src/tools/foundry_pub.py` → docs/data-coverage.md): Galactic Ancestries **and Tech Core are both fully in the Foundry sf2e packs** (Tech Core: 2 classes, 34 class features, 324 feats, 98 spells, 480 items). Also found: **Galaxy Guide** (6 ancestries, 30 heritages, 64 backgrounds, 241 feats), Absalom Station (2 ancestries, 82 feats, 107 items) and adventure player's guides (11 ancestries, 50 backgrounds, 255 feats).
- **Class features** listed by level on the Sheet, in Details, Print and Word (data/classfeat.json, `src/tools/class_features.py`).
- **Weapon familiarity** applied to proficiency (Kasathan, Vesk, Triune's Chosen, Unconventional Weaponry with a weapon choice).
- **Regression check** `src/tools/regress.py`: 31 test characters, every calculated number plus the text of every tab, Print and Word, compared with a baseline; plus 29 targeted checks (`books` mode).
- **Bundle size:** page 1.84 → 1.91 MB (class features). Estimated with Galactic Ancestries, Galaxy Guide, Tech Core and Absalom Station all merged: about 3.6 MB (~1 MB gzipped). Under every limit, so per-book data chunks aren't needed; re-measure in Phase 1.
- **Verification (second pass):** no calculated number changed for any of the 31 test characters; the only text differences were the new class-features entries and the Compendium's source line; all 29 targeted checks pass; characters saved by the previously published build load and render on every tab; screenshots checked on desktop and phone; Print checked; the Word file opens in python-docx and LibreOffice.

Decisions (Ben, Dec 1): Galaxy Guide joins Phase 1; every book is on by default for new characters.

## Phase 1 — as built (Dec 1)
- **Import pipeline:** `src/tools/import_book.py` (one book per run → `data/books/GA.json`, `GG.json`), hand fixes in `data/books/fixes.json`, `src/tools/std_feats.py` (standardized ancestry feats → `data/stdfeats.json`). build.py merges everything.
- **Content:** 34 ancestries, 220 heritages, 64 backgrounds, 1,028 feats, 57 ancestry actions, 35 languages, 91 innate-spell grants, rules text and effect choices.
- **Systems added:** choice ancestry boosts; extra ancestry languages; versatile heritages unlocking feats by trait; effects translated automatically from Foundry rule elements (speeds, senses, resistances, size, HP, trained skills, natural attacks, languages, situational bonuses), with notes for the rest; extra ancestry movement from the journal; standardized ancestry feats with per-ancestry options and choices; one weapon-familiarity table; innate spells parsed from text.
- **Fixed along the way:** natural attacks were all labelled "augmentation"; feat picker showed "R action"; Print left out innate spells for non-casters; the Build boost label.
- **Not modeled** (notes in sheet-build-notes.md → Known simplifications): conditional parts of effects (read Details), heritage restrictions on standardized options, Pathfinder-only spells' Details/dice, per-hour innate uses (tracked daily), damage chips for new feats, the dedication rule for GG archetype feats (Phase 2).
- **Size:** page 1.91 → 2.96 MB (about 0.8 MB compressed).
- **Verification (second pass):** 57 targeted checks pass, including every new ancestry and heritage built at levels 1 and 5 and rendered on every tab, and the books filter; the 31 Player Core regression characters match the Phase 0 baseline in every number and every text except the new Books row (plus innate spells now on Print for two non-casters, an intended fix); characters saved by the published Phase 0 build load and render; screenshots checked on desktop and phone (Build, Sheet, Feats picker, Spells, language popup); Print and the Word file checked for a Galactic Ancestries character (the .docx opens in python-docx and LibreOffice).

Decision (Ben, Dec 1): standard archetype rules only — no Free Archetype.

## Phase 2 — as built (Dec 1)
- **Data:** `src/tools/archetypes.py` → `data/archetypes.json` (from the Foundry archetypes journal): 13 archetypes, 84 feats, 4 additional feats.
- **Rules:** dedication rule (two more feats before another dedication; Field Agent/Xenoarchaeologist exception), no own-class multiclass dedication, archetype feats need the dedication in an earlier slot, Additional Feats at their listed level. Greyed with the reason in the picker; warnings on the Feats tab; an Archetypes progress card.
- **Feats that grant feats:** Basic/Advanced feats for all six multiclass archetypes and Specialized Operative get a "Feat gained" picker; the gained feat counts as owned.
- **Effects:** trained/expert skills (with choices where the feat offers one), armor proficiency (Soldier, Hellknight), guns (Operative), +2 Bulk (Soldier), Perception master (Master Spy), notes for the rest.
- **Archetype spellcasting:** Mystic and Witchwarper archetype spell card (attack, DC, cantrips, one slot per rank by Basic/Expert/Master and level, Cast, Full rest).
- **Print / Word:** archetype choices, gained feats, archetype spellcasting.
- **Verification (second pass):** 92 targeted checks pass (35 new for archetypes); regression characters changed only where their auto-filled feats include dedications, and every changed number was traced to an archetype effect (Bulk +2, Intimidation/Society ranks, armor training, encumbrance relief); characters saved by the published Phase 1 build load; screenshots on desktop and phone (Feats tab, gained-feat picker, Spells tab, Sheet); Print and the Word file checked.

## Phase 3 — as built (Dec 1)
- **Data:** `import_book.py … TC classes,spells` → `data/books/TC.json`: 114 class feats, 19 Mechanic/Technomancer multiclass archetype feats, 18 class actions, 98 Tech Core spells (16 focus), subclass texts and the four programming languages (spell cache, magic hacks, spellshape, firmware, overclock, jailbreaks). Class features by level (`class_features.py PC TC`). 11 new roll chips from `feat_rolls.py`.
  - Changed from the plan: **Tech Core spells came in now** (planned for Phase 5) because the spell cache and magic hacks need them. Phase 5 still does Tech Core ancestries, gear and the remaining feats (ancestry, skill, general and the other seven archetypes).
- **Mechanic:** class entry and progression; exocortex subclass; Mechanic's Ingenuity skill-feat slots and skill increases; Sheet "Exocortex" card (mines a day with a tracker and Detonate damage/DC; turret AC, HP, Hardness, saves; drone note), known mods as chips, enduring-mod field; exocortex and programming-language prerequisites. Drone/mine/turret stat blocks wait for Phase 4.
- **Technomancer = prepared caster:** Tech Core slot table (+ Root Access, Cache Caster), spell database, spell cache (+ Expanded Cache / Spell Library), per-slot preparation and Cast that expends that slot, Download Spell, Overclock card (boost, pulse, jailbreaks, Hardware Expansion), automatic magic hacks, DPS++ and FORTRUN firmware applied to proficiency.
- **Archetypes:** Mechanic and Technomancer multiclass archetypes (choices, gained feats, effects; technomancer archetype prepared slots with Parallel Computing).
- **Focus spells filtered by class** (the known gap), and two fixes: archetype spell card for spontaneous casters with another class's dedication; own-class dedication ignored for archetype spellcasting.
- **Print / Word:** prepared spells with expended boxes, database and cache, Class Mechanics lines.
- **Size:** page 2.96 → 3.31 MB.
- **Verification (second pass):** 147 targeted checks pass (55 new for Phase 3: progressions at 1/7/20, Ingenuity slots, prerequisites, Exocortex card numbers and trackers, slot table, cache, magic hacks, focus filter, prepared casting/expending/Download/Overclock/Full rest, Root Access, Cache Caster, Print, old-save fields, both multiclass archetypes, Tech Core off hides both classes); every exocortex and programming language built at levels 1, 2, 3, 5, 7, 8, 10, 13, 15, 19 and 20 with auto-filled Tech Core feats renders every tab, Print and Word with no errors or NaN/undefined text; the 31 Player Core regression characters have no calculated-number changes — text differences are the Books row, the class list, the Compendium source line and the archetype-spellcasting fixes above; characters saved by the published Phase 2 build load; screenshots on desktop and phone (Technomancer Spells tab, Mechanic Sheet and Feats); the Word file opens in python-docx and LibreOffice.

## Phase 4 — as built (Dec 1)
- **Source:** Tech Core's companion chapter isn't in the Foundry packs, so the rules and stat blocks came from Archives of Nethys (approved by Ben): 5 robot chassis, 3 animal companions, 4 advancement tiers, 6 specializations, 36 robot customizations, familiar/pet/master abilities.
- **Companion tab** for drone mechanics, the Familiar feat, the Pet feat, and a Build checkbox for a companion from the GM or another source. Full stat block (AC, saves, Perception, HP tracker, Speeds, senses, immunities/weakness/resistances, Strikes with d20 and damage buttons, skills, support benefit, advanced maneuver, specializations), drone tiers from Tactical/Advanced/Superior Drone, customization picker by tier with effects applied, weapon mounts, familiar/pet ability picker.
- Mines and turrets stay on the Sheet's Exocortex card from Phase 3 (they aren't companions); their mods are listed there.
- **Print / Word:** Companion page and section.
- **Verification (second pass):** 172 targeted checks pass (25 new: tab visibility, drone tiers and customization counts, attributes/HP/AC/saves/Strikes for a burly Powerful drone, mounted weapon, size options, weakness and Grounded, tab contents, Damage/Repair, customization picker, Full rest, superior drone with Wrecker, a specialized deft Racer shotalashu, familiar numbers, Print/Word text, old save without companion data); every companion type at levels 1/4/8/14/20 and every tier renders with no NaN/undefined text; the 31 Player Core regression characters changed only by the new Build checkbox; characters saved by the published Phase 3 build load; screenshots on desktop and phone (Companion tab, customization picker); the Word file opens in python-docx and LibreOffice.

## Phase 5 — as built (Dec 1)
- **Origins:** Living Hologram, SRO, Verthani (the plan's "virthani"), 19 heritages incl. the Cyborg versatile heritage, 16 backgrounds, the remaining 191 Tech Core feats — all through the Phase 1 pipeline (`import_book.py … TC`).
- **Archetypes:** the seven Tech Core archetypes, with dedication effects and fixed granted feats (`FGRANT`: Shield Block + Quick Repair, Augmented Body, Serum Crafting, Stunt Maneuver); Augmented raises the implant limit to 6; Junkomancer adds junk spells to the spell pickers.
- **Gear:** new `import_gear.py` → `data/gear/TC.json`: 50 weapons, 21 armor, 13 shields, 160 items, all with grade rows; item effects read from Foundry rule elements and Activate blocks (skill/situational bonuses, resistances, senses, Speeds, augmentation Strikes, weapon-upgrade damage, item actions with uses per day); 40 armor/weapon upgrades installable; grenade Use; hand-tabled text-only effects and medical timed effects.
- **Decisions:** vehicles and hoverboards aren't in the Foundry data → Vehicle Pilot's vehicle feats are text; junk magic is handled as spells (the Junkomancer sees junk spells in the pickers); shield upgrade slots aren't needed (Tech Core shields have none in the data); syringe/injection weapons are weapons with the injection trait.
- **Fixed along the way:** creature-size choices (SRO, living hologram) showed raw template text; ancestry weapon-choice lists ignored the Books row; the regression harness now picks only Player Core gear so new books don't shift its test characters.
- **Size:** page 3.31 → 3.78 MB.
- **Verification (second pass):** 191 targeted checks pass (19 new: ancestries, cyborg, archetypes and their granted feats/implant limit/skills, gear counts, grade tables, upgrade slots, imported upgrade damage, augmentation Strike and implant count, hand-tabled effects, armor-upgrade action uses, grenade Use, medical timed effect, junk spells, Books filter); every new heritage at levels 1 and 5 with auto-filled Tech Core feats and every new archetype render with no NaN/undefined text; all 84 weapons/armor/shields and all 160 items (with every upgrade installed) render on the Sheet, Compendium, Print and Word, and every consumable's Use works; the 31 Player Core regression characters changed only by a new internal number (implant limit) and the all-books character's ancestry/background lists and Compendium; characters saved by the published Phase 4 build load; screenshots on desktop and phone (Sheet with Tech Core gear, Install picker, Compendium).

## Phase 6 — as built (Dec 2)
- **Absalom Station (AS):** Gnarefuroid and Nuar with 10 heritages, 82 feats, 2 actions, 8 weapons, 5 armor, 31 items.
- **Adventures and player's guides (ADV):** 11 ancestries (Atraxid, Binnaquid, Elebrian, Hardor, Ikeshti, Khizar, Mecenaic, Ord, Phasorq, Shobhad, Vulkarisu) with 49 heritages incl. the Corpsefolk versatile heritage, 50 backgrounds, 255 feats, 6 spells, 6 weapons, 1 armor, 18 items.
- **Archetypes:** Eyeswide Detective (Society expert, gains Streetwise, telepathy note), Franchise Manager (Society trained, gains Management Material; can follow AbadarCorp Rep right away and its feats count for AbadarCorp Rep), Ghost Courier (Survival trained or expert, gains Urban Survivalist, Courier Marks note), Peacekeeper (Society trained or expert; nonlethal martial weapons use the simple rank and advanced use the martial rank).
- Same pipeline as before (`import_book.py`, `import_gear.py`, `archetypes.py`, `std_feats.py`, `feat_rolls.py`): no new systems were needed.
- **Dropped (Ben, Dec 2):** Society play support (Society-legal preset, boons). Society scenario items (SFS, 67) aren't imported.
- **Size:** page 3.78 → 4.18 MB.
- **Verification (second pass):** 198 targeted checks pass (7 new: ancestry/background counts, Corpsefolk, the four archetypes, Ghost Courier skill and granted feat, the Franchise Manager dedication exception, Peacekeeper weapon familiarity, gear present); every new heritage at levels 1 and 5 and the four archetypes render with no NaN/undefined text; all 14 weapons, 6 armor and 49 items render on the Sheet, Compendium, Print and Word and every grenade's Use works; the 31 Player Core regression characters changed only by the Books row listing the two new books; characters saved by the published Phase 5 build load; screenshots on desktop and phone.

---

## What's out there (as of Dec 1, 2026)

| Book | Released | Player-facing content | In Foundry sf2e packs? |
|---|---|---|---|
| **Galactic Ancestries** | Apr 2026 | 21 new ancestries (e.g. worlanisi, bantrid, novian), extra heritages and feats for the core ancestries, more versions of existing aliens | Yes: 28 ancestries, 190 heritages, 792 feats, 49 actions |
| **Galaxy Guide** | — | Ancestries, heritages, backgrounds, feats | Yes: 6 ancestries, 30 heritages, 64 backgrounds, 241 feats |
| **Tech Core** | Oct 7, 2026 | **Mechanic** and **Technomancer** classes; archetypes (Augmented, Grenadier, Junkomancer, Nanocyte, Pharmacologist, Shield Ace, Vehicle Pilot); ancestries (SROs, living holograms, virthani) and the cyborg versatile heritage; robot/animal companions and mechanic drones, mines and turrets; new feats, spells, gear, augmentations, grenades, toolkits, syringe guns, hoverboards/vehicles, junk magic; **tactical starship combat** | Yes: 2 classes, 34 class features, 324 feats, 98 spells, 480 items |
| **Absalom Station** | Aug 2026 (Gen Con) | Setting book with player options | Yes: 2 ancestries, 10 heritages, 82 feats, 107 items |
| Adventures and player's guides | ongoing | Ancestries, backgrounds, feats, gear | Yes: 11 ancestries, 50 backgrounds, 255 feats, 44 items |
| Society scenarios | ongoing | Occasional gear, boons | 67 items |
| GM Core, Alien Core | — | GM rules and creatures | Not character options. Out of scope |
| Pathfinder 2e books | — | SF2e is compatible with PF2e, so tables can allow PF2e classes and ancestries | Far too large to import. Covered by custom entries (see "Out of scope") |

Full counts: [data-coverage.md](data-coverage.md).

## Guiding decisions
1. **Every data entry carries its book** (`src`: PC, GG, GA, TC, AS, ADV, SFS). Pickers, the Compendium and feat lists filter by the books a character has turned on.
2. **Books are per character**, not global, so one device can hold a Society character next to a home-game character with everything on.
3. **Build shared systems before content.** Each new book mostly fills tables (ANCB/HERX/AFX/INNATE/UPG/GFX/CONS) that already exist. The new work is four things the sheet doesn't have yet: versatile heritages, archetypes, prepared casting and companions.
4. **Old saves never change.** A character that uses only Player Core content looks exactly the same after every phase (regression check).
5. **Same data pipeline as now:** Foundry VTT sf2e packs (ORC) for stats and rules text, selected by book with `src/tools/foundry_pub.py`; Archives of Nethys for short descriptions where needed.

---

## Phase 1 — Galactic Ancestries, plus Galaxy Guide (size: L, mostly data)
Released and in Foundry, and it reuses ancestry machinery that exists. Best first content drop.

- Import the new ancestries, all new heritages, ancestry feats (incl. the new feats for core ancestries), backgrounds and languages, with `src` set.
- **Versatile heritages:** new support. The Heritage dropdown lists the ancestry's heritages plus versatile heritages from turned-on books. A versatile heritage gives its trait, so its own ancestry feats show in ancestry feat slots (prerequisite checker: "has the X trait"). The cyborg heritage in Tech Core reuses this.
- **Effects audit,** same method as the Player Core ancestry pass (Foundry pack → ANCB/HERX/AFX), for every new ancestry, heritage and feat: Speeds and fly/climb/swim, senses, resistances, size and HP, natural Strikes, attribute boosts and flaws, trained skills, innate spells (INNATE table), weapon familiarity (Phase 0 code), and choice options (AOPT). Anything conditional becomes a note, as before.
- Languages: add new ancestry languages to the language modal groups.
- Feat roll chips and rules text: re-run feat_rolls.py and rules_text.py over the new feats.
- **Done when:** a level-1 and a level-5 character of every new ancestry can be built, the regression check passes, and Print and Word export show the new ancestry, heritage and effects.

## Phase 2 — Archetypes (size: M, system)
Needed for Tech Core's archetypes, and useful on its own. (Free Archetype dropped per Ben.)

- Archetype feats carry the archetype and dedication traits. Class feat slots (and skill slots, where the feat says so) can take archetype feats.
- Rule check: after taking a dedication, you can't take another dedication until you have two more feats from that archetype. The picker greys out a second dedication and shows the reason in red, like other unmet prerequisites.
- Archetype effects that change numbers (extra HP, proficiencies, focus spells, spellcasting benefits) are hand-tabled the same way as other feat effects. Everything else gets an "Effect:" line.

## Phase 3 — Tech Core classes: Mechanic and Technomancer (size: L)
- **Class data:** HP, key attribute, proficiency progressions, subclasses, class features by level (`class_features.py TC`) and class feats.
- **Technomancer = prepared caster.** The sheet only does spontaneous repertoires today (Mystic, Witchwarper). Add a prepared mode to the Spells tab: a spellbook or "program" list, a daily preparation grid per rank (one spell per slot, the same spell can fill several slots), and Cast spends that prepared slot. Plus the class's own mechanics (Spell Cache, Overclock, Jailbreak, programming languages), modeled once the rules text is in hand. Expect trackers and toggle buttons like Force Field.
- **Mechanic:** augmentations tie into the existing implant and augmentation code (Implants N/4). Drones, mines and turrets depend on Phase 4. Until then, show them as Item actions with notes.
- Focus spells for both classes (focus-spell class filtering is a known gap. Fix it here).
- **Done when:** a Mechanic and a Technomancer can be built and played from 1 to 20 on the sheet, including casting, and Print and Word export cover prepared spells.

## Phase 4 — Companions (size: L, new tab)
- New **Companion** tab, shown only when the character has a companion source (Mechanic drone, robot or animal companion from Tech Core, archetype feats).
- Companion stat block: type and base stats, level scaling, AC, saves, Perception, HP with its own Damage/Heal and trackers, Speeds, Strikes with roll buttons, skills, special abilities. Advancement steps as Tech Core defines them are picked like feats.
- Mechanic drone, mine and turret modifications are chosen from lists, with the effects tabled like upgrades.
- Companion data saved inside the character (`c.comp`), synced like everything else. Print gets a companion page and Word export a Companion section.

## Phase 5 — Tech Core gear, ancestries and spells (size: L, mostly data)
- Ancestries (SROs, living holograms, virthani) and the cyborg versatile heritage, through the Phase 1 machinery and effects audit.
- Spells into spellx.json, then the same Foundry extraction for range, damage and heightening.
- **Gear audit,** same method as Part 2 of the upgrades plan: every new item sorted into the A–E effect classes and added to UPG/GFX/CONS. New grenades, toolkits (situational and tool requirements), medical consumables, syringe guns (likely a new weapon category: check), augmentations and upgrades.
- Shield Ace / hoverboard-as-shield and vehicles: check the rules first. They may need shield upgrade slots (Player Core shields have none) or a small vehicle block.
- Junk magic and the Junkomancer: decide after reading the rules whether this is gear, a feat effect or its own tracker.

## Phase 6 — Absalom Station, adventures and Society (size: S–M)
- Absalom Station, adventure player's guides: import through the normal pipeline.
- ~~Society: a "Society-legal only" preset for the Books row, and an optional boons field on the Sessions tab.~~ Dropped (Ben, Dec 2).

## Starship sheet — not planned for now
Decision (Ben, Dec 1): no starship sheet for now; if it's ever built, it's a completely separate page, not part of the character sheet. Original notes kept for reference:

Tech Core's tactical starship combat (ship building, hull points, shields, sensor maps, headings, battle stations, system damage, weapons, upgrades, expansion bays) is a second app as large as the character sheet. Proposal: a separate "Ship" document that crew characters link to. Each character's Sheet shows their battle station and the checks it uses. Write its own design doc before any build work.

---

## Cross-cutting checklist (every phase)
- New fields added to Print (4-page layout), Word export, the Firebase-synced JSON and the Claude page's own sync.
- Old saves load with no changes (`regress.py diff` against a baseline taken before the phase, plus `regress.py books`).
- Every content addition goes through the effects audit. Nothing is silently left out: anything not modeled is listed under "Known simplifications" in the build notes.
- Build notes and this plan updated. Published to both the Claude page and the repo.
- Attribution: add the new books to the ORC/source notice in the repo and the app's About text.
- Second verification pass, then pause for Ben's approval.

## Open questions for Ben
1. ~~Society play~~ — answered Dec 2: no Society support.
2. ~~Starship combat~~ — answered Dec 1: not now; a separate page if ever.
3. ~~PF2e crossover content~~ — answered Dec 2: no Pathfinder 2e additions for now; custom entries cover one-off crossover items.

## Out of scope
- Importing Pathfinder 2e books. Custom feats, gear, weapons and armor already cover one-off crossover items. A "custom ancestry/class" builder could follow later if the table needs it.
- GM-side content (creatures, hazards, encounter building).

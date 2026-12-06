# Changelog — December 2026

Every change and addition, oldest first. Times are US Central. Days are separated by a `--------` line.

## 2026-12-01

- **10:48** — Expansion Phase 0: books, class features, weapon familiarity, regression check.
  - Books: every record carries its book (missing = Player Core). Each character has a Books setting that filters every picker and the Compendium; content from a book that's switched off gets a gold tag. The Books row appears once a second book has data.
  - Class features by level on the Sheet, Details, Print and Word.
  - Weapon familiarity applied to proficiency (Kasathan, Vesk, Triune's Chosen, Unconventional Weaponry with a weapon choice).
  - Tools: foundry_pub.py (content by book, docs/data-coverage.md), class_features.py and regress.py (31-character regression plus targeted checks).
  - Docs: expansion plan, build notes, development guide.
- **11:36** — Expansion Phase 1: Galactic Ancestries and Galaxy Guide.
  - 34 ancestries, 220 heritages, 64 backgrounds, 1,028 feats and 57 actions imported by the new import_book.py, with hand fixes in data/books/fixes.json.
  - Ancestry boosts with choices, extra ancestry languages and movement, versatile heritages that unlock feats by trait, imported effects, universal ancestry feats with per-ancestry options, and innate spells from heritages and feats.
  - Fixes: natural attacks are tagged "ancestry" instead of "augmentation"; feat picker action labels; Print lists innate spells for non-casters.
- **13:16** — Expansion Phase 2: archetypes (standard rules, no Free Archetype).
  - Archetypes, their feats and additional feats from the Foundry archetypes journal.
  - Dedication rule (two more archetype feats before another dedication; Field Agent and Xenoarchaeologist exception), no multiclass dedication for your own class, archetype feats need their dedication first. Picks that break a rule are greyed with the reason, with warnings on the Feats tab and an Archetypes progress card.
  - Feats that grant a feat (Basic/Advanced X, Specialized Operative) get a "Feat gained" picker.
  - Effects for skill training, armor, guns, Bulk and Master Spy; an archetype spellcasting card for the Mystic and Witchwarper dedications; Print and Word include all of it.
- **16:12** — Expansion Phase 3: Mechanic and Technomancer (Tech Core).
  - Both classes with their class feats, actions, spells and multiclass archetypes.
  - Technomancer prepared casting: spell database, spell cache, a preparation per slot, Download Spell and Overclock.
  - Mechanic exocortex card (mine, turret, drone); focus spells filtered by class.
- **16:20** — Plan: no starship sheet for now (it would be a separate page).
- **16:36** — Expansion Phase 4: companions (Tech Core).
  - Companion tab for mechanic drones, familiars, pets and companions from other sources.
  - Robot chassis and animal companion stat blocks, tiers, specializations, customizations, an HP tracker, Strikes and skill rolls, Print and Word output.
- **19:03** — Expansion Phase 5: Tech Core ancestries, archetypes and gear.
  - Living Hologram, SRO, Verthani, the Cyborg versatile heritage, backgrounds and the remaining Tech Core feats.
  - Seven Tech Core archetypes with their granted feats.
  - New import_gear.py for weapons, armor, shields and items, with grade rows and effects.

--------

## 2026-12-02

- **11:07** — Expansion Phase 6: Absalom Station and adventure content.
  - Gnarefuroid, Nuar and 11 adventure ancestries with heritages, backgrounds, feats, spells and gear.
  - Eyeswide Detective, Franchise Manager, Ghost Courier and Peacekeeper archetypes.
  - Society play support dropped.
- **14:39** — Plan: no Pathfinder 2e additions for now. Custom entries cover one-off crossover items.
- **14:47** — Companion tab laid out like the main Sheet.
  - Attribute boxes, AC/Perception/Speed boxes, and saves and skills tables with rank diamonds.
  - Hit Points card like yours: the colored bar, Damage and Heal (robots: Repair) buttons, a temporary HP field and Dying/Wounded trackers. Full rest clears them.
  - Defenses and Abilities cards and a full-width Strikes table. Familiars and pets get the same layout without attributes or Strikes.
- **17:57** — Monthly changelog files added in changelog/, filled in from the repo history back to Nov 30.
- **18:13** — Training diamond before weapon and armor names.
  - Sheet → Strikes and the worn armor in Defenses & Conditions: a tier-colored U/T/E/M/L diamond before the name shows your proficiency in that weapon category or armor tier. Untrained items keep their red name and show the U diamond.
  - Companion tab: attacks show the companion's unarmed-attack rank; the Armor line shows its unarmored-defense rank.
- **18:25** — Gear, proficiencies and rank diamonds.
  - Gear bought from the lists shows its name and Bulk as fixed text; Bulk is the item's base Bulk times the quantity (e.g. 4 Medpatches = 4 L). Custom gear rows stay editable.
  - Proficiencies card: weapons in the left column, armor in the right, untrained ones hidden, ranks shown with the five skill-style diamonds.
  - Skills card legend uses diamonds instead of squares (main sheet and companion).
  - Weapon and armor names are centered on their training diamond.
- **18:32** — Proficiency bonus strip on the Proficiencies card: the bonus each rank gives at your level (U +0, T level+2, E +4, M +6, L +8), with a popover explaining it.
- **18:45** — Gear card and proficiency boxes.
  - Gear is now a full-width card below Defenses & Conditions. Each item's actions (daily uses, rolls, temp HP) sit in its own row instead of the Effects card.
  - Proficiency and Base Proficiency boxes (half width, like Hero Points) above the Skills card: bonus per rank at your level, and your level as the base. They replace the strip on the Proficiencies card.
- **18:40** — Proficiency box removed; Perception moved up from below Skills to sit beside Base Proficiency above the Skills card. Base Proficiency no longer says "your level".
- **18:50** — Toolkits (Medkit, Repair Toolkit, Hacking/Infiltrator's/Maker's Toolkit…) get a Use button in their Gear row that rolls the tool's skill, adding the toolkit's item bonus at Tactical grade. (They never had one before; only consumables did.)
- **18:52** — Perception and Initiative roll buttons moved to the right of their numbers (also the Companion's Perception box).
- **19:06** — Undone, per Ben: the Perception and Initiative roll buttons are back at the bottom of their boxes.
- **19:25** — Healing and temporary HP audit.
  - Healing spells, spell gems and ampoules: "Heal me +N" button on the roll. Spells that give you temp HP (battle forms, False Vitality, Metamorphosis, Warp Time's Rewind) apply them when cast; Vampiric Feast/Exsanguination and Vitality Web get a "Gain N temp HP" button.
  - Feats that give temp HP get a "Gain N temp HP" chip (Relentless Endurance, Bolstered by Battle, Soothing Anchor, Bullet Fever, Harmonic Convergence, Hang in There).
  - Medpatches now also end dying (wounded +1) when they bring you above 0 HP, like the Heal button.
- **19:30** — Gear rows: Use buttons at the far left (gear actions like Dragon Gland roll their damage and show the DC; uses are spent automatically). Grade and its upgrade button have their own column for weapons, armor, shield and gear. Action frequency moved to the Usage column in short form (1/day, every 10 min).
- **19:20** — Features & Feats is a full-width card with its list in two columns (one column on phones); Effects and Actions & Reactions sit side by side below it.
- **19:40** — Gear situational bonuses only after Use; Use button placement; Effects moved.
  - A gear item's situational bonuses (toolkits, Hideaway Limb, Holoskin…) show in Effects only after you press its Use button, with a Done button to hide them; a Full rest clears them. Items with only situational bonuses get a Use button for this.
  - Use buttons sit next to Sell, or in the bottom-right corner of the item when it has no Sell. Implants that aren't ticked Implanted show no Use button.
  - Effects moved under the Inventory card; Actions & Reactions is full width at the bottom with two columns.
- **19:50** — Speed box shows what changes your Speed (armor, shield, heritage, Fleet, item bonuses from gear or active serums, encumbrance): a small colored line and a popover with the full breakdown. Gear giving the active Speed bonus is tagged in its row. Gear Use buttons line up with the last line of the item's action, or sit in the Notes line when there's no Sell button.
- **20:00** — Upgrade and item actions use a Use button instead of checkboxes. In Effects, each weapon/armor upgrade with actions has one Use button; with more than one action it asks which, then rolls its dice, shows its DC and counts the daily use ("N of M left today"). Gear items work the same way, and items with extra activations (e.g. Iridescent Baton) now offer each one.
- **20:10** — Weapon damage with extra damage types is rolled and shown by type (e.g. 3 bludgeoning + 6 fire + 1 void = 10), with each part's dice listed and any persistent damage noted.
- **20:30** — Dying and item effects audit.
  - Recovery checks: Auto-CPR Unit (−2) and Toughness (−1) lower the DC, and the Hit Points card says which apply. Diehard raises the death threshold to dying 5.
  - Undying, Revivification Protocol and Too Stubborn to Die get buttons on the Hit Points card when they apply.
  - Radiation Buffer adds a Fortitude roll against radiation; Corona Serum's cold weakness now shows as a weakness; Mobility Enhancer (augmentation) lets you pick burrow/climb/fly/swim and adds its bonus to that Speed.
- **20:15** — Damage-by-type rolls: no total, damage types capitalized and each in its own color (e.g. 9 Bludgeon + 5 Fire + 2 Void).

--------

## 2026-12-03
- **16:10** — All damage rolls work the same way: Strikes with one damage type, spells, spell gems and ampoules, feat damage, gear actions, grenades, companion attacks and mines now show each damage type with its own capitalized, colored name and no total (e.g. 4 Electricity, 42 Void).
- **16:50** — Removed the rank badge from the Class DC, Armor Class and Perception boxes.

--------

## 2026-12-05
- **15:45** — Export now downloads a fillable PDF instead of a Word file: the print pages as pictures with editable text boxes holding your current values (no calculations, dropdowns or buttons). Long pages continue onto extra PDF pages. The web app caches the two PDF libraries after the first export.
- **21:00** — PDF export now looks like the screen: the Sheet, Feats, Spells and Companion tabs in the dark theme with the same card sizes and positions (desktop layout, even from a phone), cut into Letter pages, with editable text boxes over every value.

--------

## 2026-12-06
- **06:25** — PDF export: all editable text boxes use white text.

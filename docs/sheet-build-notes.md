# Starfinder 2e interactive sheet — build notes

Live sheet (Claude page): https://claude.ai/artifact/LYvd4Q73u6kUvAPZXsSC95
Web app (GitHub Pages): https://bludwig89.github.io/Starfinder/ — repo bludwig89/Starfinder

See also: [upgrades-and-gear-effects.md](upgrades-and-gear-effects.md) (upgrades, gear, ancestry effects) and [development.md](development.md) (how to build and publish).

## Web app (added Nov 28)
- Same sheet, packaged as an installable web app (PWA): manifest, "SF" icons, and a service worker so it works offline after the first visit. Installs from Chrome/Edge's address-bar icon, Safari "Add to Home Screen", or Android "Install app".
- Characters save in that device's browser storage (persistent-storage requested) and survive closing the app. Signing in (below) adds cross-device sync. Save / Load → Download/Upload for backups.
- Repo layout: site files at the root (index.html, sw.js, manifest.webmanifest, icons/); sources in src/ (template.html, data/, build.py, build_pwa.py); documentation in docs/. `_config.yml` tells the GitHub Pages build to publish only the site files (Nov 29). Rebuild: `cd src && python3 build.py && python3 build_pwa.py`, commit, push. The service-worker version is a hash of the page, so installed copies update on next online open.
- Every sheet change gets published to both the Claude page and the repo.

## Decisions
- Format: single interactive web page, not a fillable PDF. Tabs on screen; browser Print reproduces the 4-page ShadowR PDF layout.
- Scope: Starfinder Player Core, Galactic Ancestries and Galaxy Guide (data from Archives of Nethys and Foundry VTT). More books are being added in phases — see [expansion-plan.md](expansion-plan.md).
- Automation: ancestry/background/class dropdowns apply boosts, HP, speed, skills, proficiencies; levels 1–20 with class proficiency progression; feat slot pickers filtered by slot level; spell repertoire/slots for Mystic and Witchwarper; d20 roll buttons beside numbers.
- Tabs: Build, Sheet, Feats, Spells, Sessions, Compendium. (Nov 30: the Notes tab was folded in — Origin & Appearance, Personality and Campaign cards now sit at the top of Sessions; the actions list moved to the Feats tab, which was renamed "Feats & Actions"; later on Nov 30 the actions card moved to the Sheet under Effects and the tab went back to "Feats".) ("Build & Gear" became "Build" on Nov 29 once weapons, armor, shield and gear all moved to the Sheet.)
- Build layout (Nov 29): a pinned bar of the six attribute modifiers (Str…Cha) stays just under the tabs while scrolling the Build tab (on phones it pins under the tab row, since the header isn't sticky there). Left column: Identity, Free Attribute Boosts (half-width; level 1/5/10/15/20 rows of four dropdowns; no Result block; "Manual Adjustments" toggle button opens the six adj. fields, auto-open when any is set). Right column: Ancestry, Background, Class. (Languages moved to the Sheet on Nov 29 — see Languages.)
- Sheet: Proficiencies list hides anything untrained. Features & Feats shows an "Effect:" line per entry.
- Sci-fi dark theme, two-column Sheet in 5e style, color-coded proficiency tiers, checkbox trackers (hero points, dying/wounded/doomed, focus points and focus pool max).
- Button labels are plain text — no emojis (per Ben, Nov 29). The ⚠️ in encumbrance warnings is intentional (Ben asked for it).
- "Add …" buttons share one style: full-width outlined 40px button in a .row.invadd (Add Custom Weapon/Armor/Gear, Add Custom Feat on Feats, Add Custom Action on the Sheet, Add Resistance / Add Condition / Add Language, Manual Adjustments).
- Explanations go in click-to-open popovers rather than lines of text: the armor Check value, the Bulk number (when encumbered/overburdened) and the Strikes "1st / 2nd / 3rd" header are dashed-underlined buttons that open a small box; clicking elsewhere closes it.
- Pick-lists open in a modal with toggle chips styled like the language buttons (+ name / ✓ name).

## Languages (moved to Sheet Nov 29)
- Sheet → Proficiencies → Languages works like Resistances & immunities: chips for each known language — ancestry languages as plain chips (no ✕, tooltip "Known from your ancestry"), chosen extra languages — then a small note "Extra languages: N · M from Intelligence (plus any from feats)" (red if over), then an "Add Language" button.
- "Add Language" opens a modal of toggle chips grouped Common ancestry / Common regional / Uncommon languages; ancestry languages show ✓ and are disabled. Stored in c.langs (comma-separated) as before.
- Adding and removing happens only in the popups (Nov 29): language, resistance and condition chips on the Sheet have no ✕ — tap the item again in its "Add …" popup to remove it. Resistance/weakness values and condition values are still edited on the chips.

## Invested items (Nov 29)
- Rule: items with the Invested trait give benefits only while invested (during daily preparations); limit 10 invested at a time.
- The Invested checkbox appears only for gear with the Invested trait in the data (8 Player Core items: Hardlight Handwraps, Akashic Lens, Duo-Enhancers, Programmer's Plushie, Diva's Microphone, Aeon Stone, Antigrav Harness, Pain Journal), custom items not in the data, and any item already ticked (so it can be unticked). Hidden for everything else (e.g. Medpatch). Same rule in the print inventory "inv." column. Helper: canInv(g).

## Sheet layout (Nov 30, per Ben)
- Top, two columns: left = attribute column + Skills (with Perception under it), then Proficiencies & Languages (moved up Nov 30); right = Hero Points / Class DC / AC / Initiative / Speed boxes, Saving Throws, Hit Points, Spellcasting (casters), Inventory.
- Middle, full width: Strikes, then Defenses & Conditions — wide enough for their columns.
- Bottom, two columns: left = Effects; right = Features & Feats, Actions & Reactions.
- Phones: one column in the same order.

## Traits as tags (Nov 30)
- Weapon, armor, shield and gear traits show as small tags; a trait added by an upgrade is green. Trait lists are split only on top-level commas (splitTr), so a Modular trait like "Modular (C and Shove, V)" stays one tag. Strike math tests only top-level traits, ignoring what a Modular (…) list mentions.

## Hit Points card (changed Nov 29)
- Max / Current / Temporary, HP bar, Change HP + Damage/Heal, then one row: "Temporary HP" input on the left, vertically centered on the Wounded row of the Dying / Wounded / Doomed trackers beside it (stays side by side on phones), then dying note and Full rest.

## Conditions, resistances, weaknesses & immunities (added Nov 29)
- Defenses & Conditions has two groups, each with chips and an "Add …" button:
  - Resistances & immunities → "Add Resistance" opens a modal with a Resistance / Weakness / Immunity switch and chip buttons for SF2e damage types: Physical (all), Bludgeoning, Piercing, Slashing, Bleed; Energy (all), Acid, Cold, Electricity, Fire, Sonic, Force, Vitality, Void; Mental, Poison, Spirit, Precision, Nonlethal, All damage. Immunity also offers effects/traits/conditions: Critical hits, Death effects, Disease, Emotion, Fear effects, Mental effects, Poison effects, Sleep, Paralyzed, Stunned, Blinded, Deafened, Off-Guard, Radiation. Selected entries appear as chips: "<Type> resistance [N]" (blue), "<Type> weakness [N]" (red) with an editable value (defaults to 5), "<Type> immunity" (green); remove by tapping it again in the popup (with the same Resistance/Weakness/Immunity switch).
  - Conditions → "Add Condition" opens a modal of SF2e Player Core conditions grouped: Conditions (Blinded, Clumsy*, Confused, Controlled, Dazzled, Deafened, Drained*, Enfeebled*, Fascinated, Fatigued, Fleeing, Frightened*, Glitching*, Grabbed, Immobilized, Off-Guard, Off-Kilter, Paralyzed, Persistent Damage*, Petrified, Prone, Quickened, Restrained, Sickened*, Slowed*, Stunned*, Stupefied*, Unconscious, Untethered), Detection (Observed, Concealed, Hidden, Undetected, Unnoticed, Invisible), Attitudes (Helpful, Friendly, Indifferent, Unfriendly, Hostile), Equipment & tech (Broken, Compromised*, Inoperable, Malfunctioning, Suppressed, Wrecked*). * = valued; their chips have − value + steppers (min 1). Dying, Wounded, Doomed and Encumbered are left out (tracked automatically).
- Data: c.resList [{k:'Resistance'|'Weakness'|'Immunity', t, v}], c.condList [{n, v}]. Old free-text c.resist / c.conditions still show as an "Other" field only if they have text. Print and Word export use resLine()/condLine() summaries.
- Conditions are display-only (no automatic stat penalties yet).

## Encumbrance (added Nov 29)
- Rule (SF2e Player Core): carry up to 5 + Str modifier Bulk without penalty; more = encumbered; can't hold or carry more than 10 + Str. Encumbered = clumsy 1 and −10 ft to all Speeds (not below 5 ft). Clumsy = status penalty to Dexterity-based rolls and DCs, incl. AC, Reflex saves, ranged attack rolls, and Acrobatics/Stealth/Thievery checks. SF2e has no separate "overburdened" condition (that was SF1e).
- Sheet: Bulk is computed early in calc(); R.encS = 0 normal, 1 encumbered (Bulk > 5+Str), 2 "overburdened" (Bulk > 10+Str, i.e. over the carry maximum — flagged as such, with the same encumbered penalties; no extra invented penalties).
- Effects applied when encumbered/overburdened: AC −1, Reflex −1, Dex-based skills −1 (Acrobatics, Piloting, Stealth, Thievery), Strikes using Dex (ranged, or finesse when Dex > Str) −1 to attack, class DC −1 if the key attribute is Dex, Speed −10 ft (min 5).
- Indicators: "⚠️ Encumbered" (yellow) or "⚠️ Overburdened" (red) chip beside every affected stat (AC box, Speed box, Reflex row, affected skill rows, affected Strikes, Class DC when key is Dex). Inventory: Bulk number and bar turn yellow when encumbered, red when over the max; clicking the Bulk number opens a popover saying what applies and how much Bulk to drop.
- Gear Bulk edits re-render immediately (gear.N.bulk commits like a number field).

## Armor check penalty (checked Nov 29)
- Rule (SF2e Player Core): while wearing armor you take its check penalty to Strength- and Dexterity-based skill checks (not actions with the attack trait); if your Strength modifier meets the armor's Strength value you don't take it. Flexible armor doesn't apply it to Acrobatics or Athletics.
- Sheet: the penalty is included in each affected skill's modifier (and so in skill rolls and feat roll chips), and the skill row shows a small red "−N armor" tag. Clicking the armor's Check value opens a popover naming the affected skills, the Flexible exception, and the Strength value that removes it — or "Strength +N met — no check penalty". Example: Armored Coat (Flexible, check −1, Str 2) → −1 to Piloting, Stealth, Thievery when Str < +2.

## Equipment on the Sheet (Nov 29) — buy, add custom, sell, unequip
- All equipment management lives on the Sheet; buying happens in the Compendium.
- Each equipment section ends with two equal single-line buttons: a gradient "Buy …" button and an outlined "Add Custom …" button:
  - Strikes: "Buy Weapons" (→ Compendium Weapons) + "Add Custom Weapon" (toggles a form: name, melee/ranged, category, damage, traits, range, upgrade slots, Bulk (L, 1, 2…; Nov 30 — counts toward encumbrance), and a "Uses ammo" checkbox that reveals an "Ammo capacity" field (Nov 30) → "Add weapon"). With ammo, the weapon is stored with custom.mag = "N rounds", so it gets the same ammo dots and Shoot/Reload as a normal magazine weapon; capacity must be 1 or more.
  - Defenses & Conditions: "Buy Armor" (→ Compendium Armor & Shields) + "Add Custom Armor" (toggles a form: name, tier, AC bonus, Dex cap, check penalty, speed penalty, Strength, Bulk, traits → "Wear this armor"; the previously worn armor goes to Inventory). Custom armor is stored as c.customArmor and armorOf() returns it when c.armor matches its name; it can be unequipped and re-worn from Inventory like normal armor. No grades/Sell for custom armor.
  - Inventory: "Buy Gear" (→ Compendium Gear) + "Add Custom Gear" (adds a blank gear row).
- Editing custom items (Nov 30): a custom weapon's action row has an Edit button (in place of Sell) that opens a popup with all its fields prefilled — name, melee/ranged, category, damage, traits, range, upgrade slots, Bulk, Uses ammo + capacity — and "Save changes" updates it (turning ammo off clears its ammo count; a smaller capacity caps the rounds left). Worn custom armor gets the same Edit button beside Sell/Unequip (name, tier, AC, Dex cap, check penalty, Speed penalty, Strength, Bulk, traits, slots); renaming keeps it worn. Custom gear needs no popup: its name, quantity, Bulk and notes are edited right in its Inventory row.
- Compendium search box has a round ✕ inside its right edge (shown only when there's text) that clears the search and shows the full list again (Nov 30).
- Compendium → Gear rows have a quantity box (default 1, up to 999) beside Purchase (Nov 30): buying 3 Medpatches costs 3 × the price, and the button disables while the total is more than your credits. Bought gear stacks onto an existing plain row of the same item and grade (no notes, upgrades, or equipped/invested/null-space ticks); otherwise it's a new row with that quantity.
- Compendium Purchase deducts credits; armor/shield bought there is worn/equipped immediately and the old one goes to Inventory.
- Sell: weapons, armor, shield and gear rows have a Sell button. Value = the item's current price (grade price if graded, else list price × quantity for gear); you get half, rounded down. First tap turns the button into "Sell +N cr?" (resets after 4 s); second tap sells. Items with no list price ("varies", e.g. Fist) and custom items have no Sell button.
- ✕ on weapons and gear drops the item with no refund.
- Unequip on armor/shield moves it to Inventory (note "armor, not worn" / "shield, not equipped", grade kept). Armor or shield rows in Inventory get a Wear/Equip button that swaps it back on (the currently worn one goes to Inventory).
- Action rows: for each weapon, the armor and the shield, a full-width row directly under the item holds the grade dropdown + "▲ N cr" upgrade chip on the left and Sell / ✕ (weapons) or Sell / Unequip (armor, shield) on the right, all on one line (stacks naturally on phones).

## Strikes (weapons) (changed Nov 30)
- Weapons are managed in Sheet → Strikes (full width). Columns: Weapon | 1st / 2nd / 3rd | Damage | Range | Hands | Reload | Ammo | Bulk (Bulk added Nov 30, like the armor table; shows the weapon's Bulk or —, and counts toward encumbrance as before).
  - Weapon: name (red if untrained) + upgrade slot diamonds; type line (Ranged/Melee · category · group · magazine, "N per shot"); trait tags; crit/upgrade notes; installed upgrades.
  - Range shows "N ft", "N ft thrown", "N ft reach" or Melee. Reload shows actions (Free / 1 action / 2 actions).
  - Ammo (weapons with a magazine): one clickable dot per round/charge — click a filled dot to spend down to it, an empty one to load up to it; weapons that use more than 1 per shot group the dots per shot. Shows shots left ("Empty" in red) and Reload (refills). Stored as w.ammo (missing = full). Rolling the weapon's damage spends one shot (its rounds per shot) and the roll notice says how many shots are left; with an empty magazine the damage still rolls with a "reload" reminder. Attack rolls don't spend ammo. (Nov 30, per Ben: the Shoot button was removed.)
- Then the action row (grade/upgrade left, Sell/✕ right). On phones each weapon stacks into labeled rows.
- Inventory gear rows show Lvl and Usage columns after the name, and the item's traits as tags.
- Below the table: Buy Weapons / Add Custom Weapon buttons (see Equipment), then "Weapon specialization active." when it applies.
- The "1st / 2nd / 3rd" column header is a dashed-underlined popover button (#mappop) explaining the multiple attack penalty (−5/−10, agile −4/−8); the old MAP text line is gone. On phones, where table headers are hidden, that header alone still shows above the weapon rows.

## Inventory and Gear cards (changed Nov 30, per Ben)
- Inventory card: Bulk / Encumbered / Maximum + bulk bar (with Bulk popover), then Credits and UPBs as two large gold counter boxes styled like the Free trainings boxes (number typed in the box, no ▲▼ steppers — the value is saved and the sheet updates when you leave the box or press Enter, Nov 30; the Compendium's "Set credits" field works the same way; label above the box on phones), then the Bulk note.
- Gear is its own card right below: Implants / Invested counters, container note, column labels, the item rows, Buy Gear / Add Custom Gear.
- Column labels and rows share one CSS grid (--invg: Item | Lvl | Usage | Qty | Bulk | ✕), so labels always sit over their fields (checked by measuring: identical left/right edges on desktop and phone). On phones the Usage column is dropped and shown as "Usage: …" under the item name.

## Inventory on the Sheet (changed Nov 29)
- The Sheet's "Bulk & Wealth" card is renamed "Inventory" and holds the gear list.
- Card order: Bulk / Encumbered / Maximum + bulk bar (with encumbrance colors and Bulk popover), Credits and UPBs, then "Gear": one compact row per item — line 1: item name, Qty, Bulk, ✕; line 2: grade control (if the item has grades), Notes, Invested checkbox, Wear/Equip (armor/shield only), Sell; grade effect text under it. Column labels (Item / Qty / Bulk) above the list. Bulk counts quantity.
- Below the list: Buy Gear / Add Custom Gear buttons.

## Armor & shield on the Sheet (changed Nov 29)
- Shown in the Sheet's "Defenses & Conditions" card as plain displays (no dropdowns), laid out like Strikes:
  - Armor table — columns Armor | Tier | AC | Check | Speed | Str | Bulk. The Armor cell: armor name in bold (red if untrained in its tier), traits, "N upgrade slots · resilient +X to saves"; then the action row. Tier = Unarmored / Light / Medium / Heavy (red if untrained). AC shows the grade's AC bonus. No Dex cap shown (still applied in AC). Check value is a popover button, red when the penalty applies.
  - Shield table — columns Shield | AC | Hardness | HP (BT) | Bulk. Shield cell: name, traits/speed; then the action row; "No shield" when none. HP cell has the current-HP input "/ max (BT)".
  - Buy Armor / Add Custom Armor buttons, then Resistances & immunities, Conditions (see above), Special movement.
  - On phones the tables stack into label/value rows.
- Compendium → Armor marks armor in tiers the character is untrained in with red name and category.

## Grade controls (streamlined Nov 29)
- One compact row everywhere (weapons, gear, armor, shield): a small grade dropdown (28px tall, auto width) and, on the same row, a chip "▲ N cr" (cost of the next grade; tooltip/aria "Upgrade to <next grade> for N credits") that pays the difference from credits — disabled when credits are short, hidden at top grade. Compendium grade selects use the same compact style.

## Untrained weapons (added Nov 29)
- A weapon whose category the character is untrained in (proficiency rank 0, per the same rule Strikes use, incl. operative gun proficiencies) shows its name in red — red highlight only, no "Untrained" text — in Sheet → Strikes (attack and damage numbers also red) and Compendium → Weapons (so you can see before buying).
- Strikes don't show a U/T/E/M/L rank badge next to the weapon name (removed per Ben).

## Export to Word (added Nov 29)
- "Export" button in the top bar (next to Print) downloads "<name> - Starfinder 2e.docx", built in the browser (no library: hand-written WordprocessingML + store-only zip with CRC32). Opens in Word, Pages and Google Docs.
- Every calculated number is written as plain text — no formulas or links back to the app — so it's a standard editable character sheet.
- Sections: header boxes (player, level, XP, hero points, ancestry, heritage, background, class, size, speed, key attribute, class DC), Attributes, Defenses (AC, saves with rank, Perception, Initiative, shield, armor line), Hit Points (max/current/temp, dying/wounded/doomed boxes, resistances, conditions), Skills table, Strikes table, Proficiencies/Languages/Senses, Features & Feats table (level, type, name, effect), Spellcasting (casters: stats, then Focus / Cantrips / each rank table with Spell, Range, Targets/Area, Actions, Defense, Damage/Healing and slot boxes ☐/☒; empty rows for new spells), Inventory table with blank rows + bulk/credits/UPBs, Actions & Reactions, Background & Notes, Session log.

## Skills on the Sheet (changed Nov 29)
- Skill training happens in the Sheet's Skills section (the Skill Training card on Build was removed).
- Top of the Skills section: "Free trainings" and "Skill increases" used-of-allowed counters (box color: blue = left to spend, green = all spent, red = over). No "N left" / "All spent" text under them (removed per Ben, Nov 29).
- Each rank diamond (U/T/E/M/L) is a button: clicking a diamond sets exactly that rank (no click-again-to-lower). Auto-trained skills (class/background/subclass) have the Untrained diamond greyed out and can't go below Trained — no "auto" label. Master is blocked below level 7 and Legendary below level 15 (dimmed dashed diamonds, toast explains). Going over the budget is allowed but turns the counter red.
- Lore 1 / Lore 2 name fields sit in their rows; "Extra trainings" field is at the bottom of the card.
- The Hero Points label is a popover button (#heropop): gain 1 at the start of each session and when the GM grants one; spend 1 to reroll a check; spend all to avoid death (Nov 30).
- Top boxes: Hero Points and Class DC are the same height (118px) as AC, Initiative and Speed, so Skills (left) and Saving Throws (right, above Hit Points) start on the same line.

## Saving throws (checked Nov 29)
- Rule: save ranks come only from class features at fixed levels (already modeled per class), not from player-spent increases — so save diamonds are not clickable.
- Feats that raise saves are auto-applied: Canny Acumen (pick Fortitude/Reflex/Will/Perception in a dropdown under the feat on the Feats tab; expert, master at 17th level) and Soldier's Toughness (master Fortitude). Works from a feat slot or Bonus & Custom Feats. When a feat raises a save above the class rank, the Sheet shows the feat's name as a tag on that save.

## Weapon damage (checked Nov 29)
- Rule (SF2e Player Core): melee and unarmed damage add Strength; ranged weapons add no attribute except thrown (full Str). Finesse lets Dex replace Str on the attack roll only, never damage. No Dex-to-damage as in 5e. The sheet already does this, plus weapon specialization.

## Spells tab (changed Nov 29)
- Single column. Top card "Spellcasting" combines spell attack / spell DC / max rank / tradition with a "Slots left today" summary (Focus, Cantrip ∞, each rank left/total).
- Then one card per category in order: Focus Spells, Cantrips, 1st Rank, 2nd Rank, … Each card's header holds its resource: Focus Points + pool max trackers; "Unlimited — no slot used"; or that rank's slot checkboxes with "N of M left".
- Each chosen spell shows Range, Targets (or Area), Cost (cast actions · "no slot" for cantrips or "1 Focus Point" for focus spells · material cost if any; the rank slot for repertoire spells isn't written, since every slot spell uses one — Nov 30), Defense (with DC or attack), Damage/Healing dice at the rank it's cast, Duration, then the description. Warns if a spell's rank is above its slot rank.
- Descriptions on the Spells tab are the longer version (data/spellx.json "ld"): the spell's main text from Foundry, before the Heightened section, inline roll codes turned into plain text (damage formulas evaluated at the spell's base rank), capped at ~560 characters at a sentence end. Displayed clamped to 4 lines on desktop (8 on phones), with the Details link below. Other places (datalists, modals) still use the short AoN one-liners in data/desc.json.
- Cast button: spends the slot/Focus Point, then rolls on screen like Strikes — spell attack d20 for attack spells; for save spells a notice "targets attempt a (basic) <save> against your spell DC N"; then rolls each damage/healing formula. Cast rank: cantrips and focus spells at max rank (half level, rounded up); repertoire spells at their slot's rank. Heightening: interval spells add dice per step; fixed-heightening spells use the highest listed level ≤ cast rank.
- Not modeled: spell variants by action count (e.g., Heal's extra healing for the 2-action version) — only the base formula rolls.
- Spell stats data (range/targets/area/cast time/cost/duration/damage formulas/heightening/defense/long description) come from the Foundry VTT sf2e and pf2e spell packs (github.com/foundryvtt/pf2e, ORC license; sf2e pack preferred), extracted to data/spellx.json and merged by build.py. All 399 spells matched; 109 have damage or healing dice.
- Spell cards use class "feat spl"; a later label rule `.spl` (small uppercase labels) also matched them and turned all spell text uppercase and tiny. Fixed Nov 30 with `.feat.spl{font-size:inherit;text-transform:none;…}` — keep that override if `.spl` is reused.
- Sheet's Spellcasting card also shows small info-only dots for remaining Focus Points and slots per rank (cyan for focus, violet for slots); spending happens on the Spells tab.

## Actions picker (added Nov 30)
- Feats tab → Actions, Free Actions & Reactions (moved from the Notes tab Nov 30; it spans the full width under Feats by Level) has two buttons: "Add from List" (gradient) and "Add Custom Action" (the old blank entry).
- "Add from List" opens a searchable popup of toggle rows (+ name / ✓ name; tap ✓ to remove), grouped: Your class, Your ancestry, Your feats (feats you have that cost actions, from the feat data), Basic actions, Skill actions (sorted by skill). Each row shows the action icon, cost, skill, traits, trigger and description. Empty groups hide while searching.
- Picking adds an entry with name, action type (1/2/3/free/reaction), traits (+ "<Skill> skill action"), trigger and effect filled in; it can still be edited. Only actions that cost an action, a free action or a reaction are listed (exploration/downtime activities such as Hack, Treat Wounds, Gather Information are left out).
- Data: src/data/actions.json (103 actions), made by src/tools/actions.py from the Foundry VTT pf2e repo packs (packs/sf2e/actions for Starfinder actions, packs/pf2e/actions for the shared basic/skill ones). Which actions are in Starfinder Player Core comes from Archives of Nethys (2e.aonsrd.com/actions and the skill pages). Class/ancestry actions are only those printed in Player Core (Tech Core's mechanic/technomancer are left out). build.py merges it as DATA.ACTS.

## Signature and innate spells (added Nov 30)
- Signature spells (Player Core class feature, Mystic and Witchwarper from level 3): for each rank, choose one repertoire spell you can heighten freely. Each spell in a rank card has a "Make signature" button; the chosen one shows a gold "Signature" button (tap again to clear). One per rank (picking another replaces it). Stored as c.spells.sigR {rank: name}. Feats that add extra signature spells (Xenodruid/Divine/Life/Data Bond, Multiverse Magic) aren't tracked separately. Casting still spends a slot of the rank card the spell sits in (casting a signature spell from a higher slot isn't automated).
- Innate spells: an "Innate Spells" card on the Spells tab (casters and non-casters) is built automatically from the character's heritage and feats (slots and bonus feats), using INNATE in template.html — every Player Core heritage/feat that grants an innate spell, from the Foundry VTT sf2e packs (heritages: Dreamer Barathu, Venomthought Vesk; feats: Psychic Talent, Death-Touched Caster, Data Jockey, Living Battery, Arcane Sense, Battleblessed, Tech Caster, Psychic Scholar, Psychic Bully, Deific Obedience, Expansive Verse, Psychic Master, Psychic Mastery, History Buff, Linguistic Master, Remix World's Rhythm, Disciple of the Cycle, Chattermander, Scramble Tech, Synthetic Speech, Psychic Investigator, Cleanse Spirit, Swarm Evolution, Song of My People, Grandmother's Favorite, Battle Saint, Psychic Paragon).
  - Each row: spell (details link), rank tag (cantrips heightened to half level rounded up; Arcane Sense 1/3/4 by Arcana rank; Deific Obedience 3, or 4 if legendary in Religion), tradition tag, source, description, note; daily-use boxes (e.g. Scramble Tech 2/day) or "At will".
  - "Choose" entries get a dropdown of matching spells from the data (cantrips or the stated rank of that tradition; Death-Touched Caster: Vitality Lash or Void Warp); Deific Obedience takes a typed name. Stored in c.spells.inn {"<source>#<i>": {p: picked name, u: uses spent}}.
  - Header line: innate spell attack (roll button) and DC — Charisma + trained, or your spellcasting proficiency if higher.
  - Full rest resets innate uses. Print and Word export list signature and innate spells.
  - The old free-text fields stay: "Other innate spells" (c.spells.innate), and "Signature spell notes" (c.spells.sig) only if it has text.
  - Divine Decree (Grandmother's Favorite) isn't in the sheet's Player Core spell data, so it shows without a details link.

## Feat rolls (added Nov 29; re-checked Nov 30, per Ben)
- Feats that call for a roll show small chips with a d20 button, on the Sheet's Features & Feats list and under each feat on the Feats tab:
  - Skill / Perception / Lore / save checks you make (button rolls d20 + your current modifier, e.g. "Deception +7").
  - Flat checks (e.g. "Flat DC 15").
  - Damage dice, including level-scaled formulas evaluated at the character's level (e.g. Supernova = level d8 fire). Alternative damage types are merged into one chip.
  - Saves targets make against your DC: info chip "Target (basic) Reflex vs DC <class DC>" (not a roll for you).
- **Only rolls the feat's own text calls for** (Nov 30 rebuild — src/tools/feat_rolls.py → data/featx.json, from the Foundry pf2e repo's packs/sf2e and packs/pf2e feats):
  - Counted: inline @Check rolls; "attempt/roll a <Skill> check"; "use/using/with <Skill>" (e.g. "use Performance to Demoralize" → Performance only); skill actions you perform (Treat Wounds → Medicine, Coerce → Intimidation, Climbing → Athletics, [[/act … skill=X]] → X); reaction triggers "you're about to roll a <X> check/save" (Influence → Deception, Diplomacy, Intimidation; Swift Reposition → Reflex); "+N to initiative rolls" → Initiative.
  - Not counted: skills named only in the prerequisite (e.g. Kiss It Better needs expert Deception, but it gets a Deception chip because its text says "Attempt a Deception check" — the old extra Medicine chip, from "same DC as Treat Wounds", is gone); passive bonuses ("+1 circumstance bonus to Perception checks"); someone else's roll ("a creature must succeed at a Perception check against your Deception DC", "the GM rolls a secret … check"); DC references; negated or hypothetical mentions ("aren't attempting to Sneak", "as though you'd succeeded at using Diplomacy"); the skill an action is redirected away from ("instead of Diplomacy", "in place of a Stealth check"); trained-skill grants ("you become trained in Crafting").
  - Saves: "(basic) <Save> save using/against your … DC" → target save chip (Unleash Pneuma, Nanite Form).
  - Hand-set: Canny Acumen (chosen save), Feign Death (none), Swift Sneak (Stealth), Charming Liar (Deception), Unified Theory (Arcana), Streetwise (Society), Communal Crafting (Crafting), Death Blossom / Scattering Fire (target save kept).
  - Result: 182 of 669 feats have chips (was 237); 162 skill/save chips (was 259). Feats outside Player Core (e.g. Bon Mot typed as a custom feat) have no data and no chips.

## Feat picker and prerequisites (Nov 30, per Ben)
- Each feat slot on the Feats tab is a button that opens a picker (search box + list of every feat that fits the slot, by level then name, with action count, description and prerequisite). Feats whose prerequisites the character doesn't meet are shown greyed out and can't be clicked; the missing part of the prerequisite is shown in red. "Clear slot" empties the slot. Applies to every slot type (ancestry, class, skill, general). Bonus & Custom Feats still take free text.
- Checker (preMissing): the prerequisite text is split on ";" (all parts needed) and " or " (any option will do; a bare skill after "or" takes the rank before it). Checked: skill/Lore/Perception ranks (incl. "a skill", "a magic skill", "a Recall Knowledge skill", slash lists, named Lore like cooking Lore), attribute minimums (Str +2), feats you have (slots, bonus feats, background feat), heritages, backgrounds, subclass ("divine connection", "analyst paradox"), spellcasting class feature. Anything it can't judge (e.g. "Starfinder Society member", "another connection skill", "follower") doesn't block.
- A chosen feat whose prerequisite stops being met (e.g. a skill rank lowered) shows "Prerequisite not met: …" under the slot.

## Books (added Dec 1 — expansion Phase 0)
- Every ancestry, heritage, background, class, feat, spell, action and item can carry `src`, a book code from `SOURCES` in template.html: PC Player Core, GG Galaxy Guide, GA Galactic Ancestries, TC Tech Core, AS Absalom Station, ADV adventures and player's guides, SFS Society scenarios. Missing = Player Core.
- Per character: `c.srcOff` lists the books turned off (missing/empty = every book on, so new books arrive switched on). Player Core can't be turned off.
- Build → Identity shows a "Books" row of toggle chips (language-chip style; Player Core locked) only once two or more books have data. The "Books" label is a popover button explaining it.
- Turned-off books are hidden from: ancestry, heritage, background and class dropdowns; the feat picker and feat datalists; cantrip, focus, repertoire and innate spell lists; the actions picker; the upgrade "Buy & install" list; and the Compendium. The Compendium gets a "Book" dropdown (once 2+ books are on) and a small book-code tag on non-Player Core rows; its footer names the books shown.
- Anything a character already has from a turned-off book stays and works, with a gold "Source off: <book>" tag (Build ancestry/heritage/background/class, feat slots, spells on the Spells tab, Strikes, gear rows).

## Class features (added Dec 1)
- Sheet → Features & Feats lists every class feature the character has reached (name as a Details button, "<class> <level>" label, Effect line with the feature's first sentence). Details shows the full text for that class (shared features such as Reflex Expertise hold one paragraph per class; only this class's is shown).
- Print (Feats box) and Word export (Features & Feats table, type "Class feature") list them too.
- Data: data/classfeat.json from the Foundry sf2e class packs (src/tools/class_features.py). 119 features across the six classes.

## Weapon familiarity (added Dec 1)
- Rule (Player Core): with familiarity, a martial weapon counts as simple and an advanced weapon as martial for proficiency.
- Applied in strike() (Strikes and the Compendium's untrained check): Kasathan Weapon Familiarity (kasatha-trait weapons plus dueling sword, plasma sword, shock truncheon, singing spear), Vesk Weapon Familiarity (vesk-trait weapons; trained with all doshkos), Triune's Chosen (pulse gauntlet counts as simple), Unconventional Weaponry (one weapon chosen under Effects → Ancestry choices, from the martial and advanced weapons).
- The Strike shows a note "Familiar: counts as simple for proficiency" (plus "critical specialization effect on a crit" from 5th level for the kasatha and vesk feats). Custom weapons aren't affected.

## Galactic Ancestries and Galaxy Guide (added Dec 1 — expansion Phase 1)
- Imported from the Foundry sf2e packs by `src/tools/import_book.py` (one run per book: GA, GG) into `src/data/books/GA.json` and `GG.json`; build.py merges them. Hand corrections go in `src/data/books/fixes.json` (never overwritten by the import).
- Content: 34 ancestries (28 GA incl. dwarf, elf, gnome, goblin, halfling, leshy, orc; 6 GG: astrazoan, contemplative, dragonkin, kalo, sarcesian, vlaka), 220 heritages (incl. versatile Gap-Touched and Xenometric Android), 64 backgrounds (GG), 1,028 feats (incl. GG archetype dedications such as Space Pirate, Xenoarchaeologist, Hellknight, Xenodruid — the dedication rule itself is Phase 2), 57 ancestry actions for "Add from List", 35 new languages ("Other ancestry languages" group in the language popup), full rules text for Details, and choice options for Use/Cast.
- Ancestries: boosts can be a choice ("Int or Wis" — Urog) as well as fixed or free; extra languages (e.g. dwarf +1) count toward the language budget; extra movement from each ancestry's journal entry (Novian fly 20 and hover, Kalo swim 30, Talphi burrow 15, …).
- Dropdowns: ancestries and backgrounds are sorted alphabetically across books.
- Versatile heritages: listed for every ancestry; a versatile heritage's trait unlocks its ancestry feats (Gap-Touched feats; Xenometric Android → android feats). Ancestry feat slots now match traits exactly (e.g. "Elf" no longer matches inside another word).
- Effects are translated from Foundry rule elements: Speeds (land, fly, swim, climb, burrow), senses, resistances (with level formulas such as max(1, floor(level/2))), size, ancestry HP, trained skills (rule elements plus "You become trained in X and Y" in the text), natural Strikes, extra languages, situational bonuses (circumstance/status bonuses that need a condition show in Effects with roll buttons), bonus feats and granted actions (notes). Anything conditional or not translated becomes a short note from the heritage text. Penalties aren't listed as bonuses.
- Standardized ancestry feats (Galactic Ancestries' universal feats: Ancestral Skills, Ancestral Unarmed Attack, Ancestral Cantrip, Ancestral Magic, Ancestral Resistance, Ancestral Weapon Familiarity, Swimming/Climbing/Burrowing/Flight Specialist, Ancestral Darkvision, …): which ancestries can take them, and each ancestry's options, come from the "Standardized Ancestry Feats" tables in the Foundry ancestries journal (`src/tools/std_feats.py` → `src/data/stdfeats.json`). Applied only while Galactic Ancestries is on. The feat picker, Feats tab and Sheet show "Your ancestry: …". Effects: trained skills, speeds, darkvision, resistance (type choice under Ancestry choices when there's more than one), unarmed attack (choice when there's more than one), familiar weapons, Ancestral Cantrip (choose from the listed cantrips) and Ancestral Magic (choose from the listed spells up to the rank for the slot's level: 1st, 3rd at 9th, 5th at 13th, 7th at 17th). The table also lets some ancestries take Player Core feats such as Unconventional Weaponry. Galaxy Guide ancestries have no table, so they can't take universal feats.
- Weapon familiarity is now one table (FAMD): Player Core's four plus Ancestral Weapon Familiarity (ancestry trait + the ancestry's listed weapons), Dragonkin and Sarcesian Weapon Familiarity, Knight of Golarion and Space Pirate dedications, and Vali Maraquoi (weapon choice).
- Innate spells (91 heritages and feats) are parsed from the rules text (spell links, rank, tradition, uses per day; "choose X or Y" becomes one choice; a spell with no rank uses its base rank; "heightened to half your level" ranks like a cantrip but isn't one). Uses per hour or per 10 minutes are tracked as per day (noted on the card). Fixes in fixes.json: Tectonic Psychic, Furious Flap, Umber-Blooded Madrosarai.
- Feat roll chips: feat_rolls.py re-run over all feats; 240 new feats have skill/save chips; no Player Core feat changed.
- Natural attacks from ancestries now carry an "ancestry" tag on the Sheet (they were all labelled "augmentation"); augmentation gear keeps "augmentation".
- Feat picker: book tag and action tag sit beside the feat name; action codes read "reaction" / "free action" (they showed "R action").
- Print: innate spells are listed on page 2 for non-casters too (before, only casters' page 4 had them).

## Archetypes (added Dec 1 — expansion Phase 2; standard rules only, no Free Archetype, per Ben)
- Data: `src/tools/archetypes.py` reads the Foundry sf2e "Archetypes" journal → `src/data/archetypes.json` ({archetype: dedication, feats, additional feats with their level, multiclass class}); build.py keeps the ones whose dedication the sheet has: 13 (Player Core: Envoy, Mystic, Operative, Solarian, Soldier, Witchwarper multiclass + Starfinder Field Agent; Galaxy Guide: AbadarCorp Rep, Hellknight, Knight of Golarion, Space Pirate, Xenoarchaeologist, Xenodruid), 84 feats.
- Rules (Player Core p. 174), checked in slot order (level, then ancestry/class/skill/general):
  - Dedication rule: you can't take another dedication until you've taken two other feats from your current archetype. Starfinder Field Agent Dedication can follow Xenoarchaeologist Dedication at once, and those two archetypes' feats count for each other.
  - You can't take your own class's multiclass dedication.
  - An archetype feat needs its dedication in an earlier slot (unless it's also a feat of your own class).
  - Additional Feats (e.g. Space Pirate: 4th Menacing Laughter, 6th Twin Draw, 10th Opening Volley; Field Agent: 4th Danger Awareness) appear in class slots at the listed level once you have the dedication.
  - The feat picker greys feats that break a rule and shows why in red; a chosen feat that breaks one gets a warning on the Feats tab. Each archetype feat in the picker names its archetype.
  - Class feat slots now match the class trait exactly (same feats as before).
- Feats tab: an "Archetypes" card lists each dedication, how many feats from it you have, and whether it's complete.
- Choices under a feat (c.archOpt): Envoy Dedication (Deception / Diplomacy / Intimidation), Mystic Dedication (connection), Witchwarper Dedication (paradox, and Int or Cha), Specialized Operative (specialization).
- Feats that grant feats (c.featGrant[slot id]): Basic X (a 1st- or 2nd-level class feat), Advanced X (a class feat up to half your level) for every multiclass archetype, and Specialized Operative (a skill feat for its skill). A "Feat gained" picker sits under the feat; the gained feat counts as having it (prerequisites, effects) and shows on the Sheet ("from Basic Leadership"), in Print and in Word, but counts as one feat for the dedication.
- Effects (ARCHFX): trained skills (Envoy choice, connection/paradox skill, specialization skill, Soldier → Intimidation), skill ranks (Space Pirate: Piloting trained, or expert if already trained; Hellknight: Intimidation expert; Xenoarchaeologist: Society and Thievery expert; Field Agent: Society expert), armor (Soldier and Hellknight: light and medium, heavy if your class already trains both, and class expert+ armor carries over), Operative Dedication (simple and martial guns), Soldier Dedication (+2 encumbered and maximum Bulk), Master Spy (Perception master), Xenoarchaeologist (+1 circumstance Recall Knowledge in Effects). Everything else (other class DCs, Aim, solar weapon, Lores) is a note in the Effects card. Weapon familiarity for Knight of Golarion and Space Pirate was already in Phase 1.
- Archetype spellcasting (Mystic and Witchwarper dedications): a card on the Spells tab (for casters and non-casters) with its own spell attack and DC (Wis for mystic; Int or Cha for witchwarper; trained, expert with Expert Spellcasting, master with Master Spellcasting), tradition from the chosen connection/paradox, two cantrips (heightened to half level), and one slot per rank: 1st/2nd/3rd at 4/6/8 with Basic, 4th/5th/6th at 12/14/16 with Expert, 7th/8th at 18/20 with Master. Each rank has a repertoire spell, a "slot used" box and Cast (which uses the archetype's attack and DC). Full rest restores the slots. Data: c.archSp[class] = {cant, rep, used}. Signature spells are counted in the header line but not tracked separately.

## Feat effects auto-applied (Nov 29)
- Toughness: max HP + level. Fleet: Speed +5 ft. Incredible Initiative: +2 initiative (Initiative box shows "Perception +2"). Canny Acumen / Soldier's Toughness: save ranks (see Saving throws).

## Accounts and cloud sync (added Nov 30)
- Web app only (GitHub Pages). The Claude page keeps its own Claude-account sync; Firebase code is switched off there.
- Firebase project `starfinder-sheet-8d20d`, free Spark plan. Sign-in: Google (pop-up) or email/password, with password reset. Email-link sign-in is off (5 emails/day on Spark). Analytics is not used.
- Top bar: "Sign in" button (becomes "Account" when signed in) next to Save / Load; the status pill shows Saved in this browser / Syncing… / Saving… / Saved to your account / Offline or Not synced — saved on this device.
- Storage: Firestore `users/{uid}/characters/{charId}` = `{json, upd, name}`. A deleted character becomes `{deleted:true, upd}` so other devices drop it. Newest `upd` wins on conflicts.
- Security rules: a signed-in user can read and write only `users/{their uid}/characters/*`.
- Each account keeps its own copy in the browser (`sf2e-sheet:<uid>`); signed-out characters stay in `sf2e-sheet`. Signing out shows the browser's own characters again, so friends can share a device.
- First sign-in on a device offers to copy that browser's signed-out characters into the account (also available later from Account).
- Saving (changed Nov 30, per Ben): edits only mark the sheet changed (status "Unsaved changes — saving every 30 s"); every 30 s, if anything changed, the whole store is saved to this browser and, when signed in (Firebase or Claude account), each changed character is written to the account (one write per changed character). It also saves right away when the page is hidden or closed (visibilitychange/pagehide), when you switch characters, and before switching accounts. Before: browser save on every edit, account save 5 s after the last edit (1.2 s on the Claude page), at most every 15 s. The account is re-read on open, on sign-in, when the app comes back after a minute, and when the device comes back online. Edits made offline upload then.
- SDK: Firebase JS 13.4.0 from gstatic (app, auth, firestore-lite), cached by the service worker for offline use; sign-in and database requests always go to the network.
- Known limit: Google sign-in uses a pop-up, which may not open in an installed iPhone/iPad app; email/password works everywhere.

## Equipment grades (added Nov 24)
- Rule (Player Core p. 236): armor, weapons and shields come in seven grades — Commercial, Tactical, Advanced, Superior, Elite, Ultimate, Paragon. Each item has its own grade table (item level, total price, upgrade slots). Weapon grade sets damage dice and the tracking bonus to attack; armor grade sets AC bonus and resilient bonus to saves; shield grade sets Hardness/HP/BT. Other gear only has the grades its entry lists, each with its own level, price and effect. Paizo: an item never has upgrades and runes at the same time.
- Each weapon, armor, shield and graded gear item has a grade control (see Grade controls); stats come from the grade table.
- Compendium: each graded row has a grade selector; price, level, dice/AC/Hardness and the grade's effect update; Purchase buys that grade.
- Data: data/grades.json (70 weapons, 21 armors, 7 shields, 82 gear items with variants). "Weapon Potency" and "Striking" in gear are solarian crystals, not weapon runes.

## Calculations and dice
- Attribute boosts +1 each (half value at +4 or higher); proficiency = level + 2/4/6/8 by rank (untrained 0); AC = 10 + capped Dex + armor proficiency + armor grade AC (Dex cap still applied, just not displayed) − clumsy; class/spell DC = 10 + key attribute + proficiency; HP = ancestry HP + (class HP + Con) × level (+ level with Toughness); skills include the armor check penalty and clumsy where they apply; Strikes use tracking for attack, grade dice for damage, MAP −5/−10 (agile −4/−8).
- Using a consumable (Inventory → Use) shows the dice formula in a small box in the roll notification, e.g. "Medpatch (Tactical) healing [3d6 + 6]: [5,6,4] + 6 = 21", then the result: "HP 12 → 19 of 19" for healing, "Temporary HP 0 → 9" (or that you keep the higher amount) for serums; grenade damage shows its formula too (Nov 30). The formula comes from the item's grade text (Commercial Medpatch heals 1d6; its +1 is the item bonus to saves against diseases and poisons, not healing — the notice says so and Effects gets save roll buttons; see upgrades-and-gear-effects.md §2.5). rollExpr(label, expr, {f, fixed, after}) / rollPreview(expr).
- Rolls use the browser's random number generator; results show as notifications and aren't saved.
- Roll notifications (Nov 30, per Ben): a natural 20 on a d20 check turns the whole box green, a natural 1 the whole box red (the sheet doesn't know the DC, so nat 20/1 stand in for critical success/failure). Recovery checks, where the DC is known, color the box green on a critical success and red on a critical failure; plain successes/failures keep only the colored left edge.

## Descriptions
- One-to-two-sentence descriptions for every spell, feat, weapon, armor, shield and gear item, from each item's AoN page; stored in data/desc.json. (Spells tab uses the longer Foundry text instead — see Spells tab.)

## Feat coverage (checked Nov 24)
- 669 Player Core feats (29 previously missed ones added: "<Ancestry> Lore", darkvision adaptations, Predatory, Brutal Anatomy, weapon familiarities, etc.).
- Galactic Ancestries adds 13–19 more feats per core ancestry plus many new ancestries; Demiplane shows those if owned. Galactic Ancestries is Phase 1 of the expansion plan.
- The Feats tab lists only feats at or below each slot's level.

## Tech Core classes: Mechanic and Technomancer (added Dec 1 — expansion Phase 3)
- Data: `src/tools/import_book.py /tmp/pf2e/packs TC classes,spells` → `src/data/books/TC.json` (the third argument limits a book to some parts: origins, classes, spells; default all). Tech Core so far: 114 class feats + 19 multiclass archetype feats, 18 class actions (Add from List), 98 spells (82 regular/cantrip, 16 focus), subclass texts (exocortexes, programming languages) and the four programming languages parsed into `PLANG` (spell cache by rank, magic hacks, spellshape, firmware / overclock / jailbreak texts). Class features by level from `class_features.py PC TC`. Mechanic and Technomancer multiclass archetypes come from the Foundry feat folders (the archetypes journal has no page for them yet). Tech Core spells were pulled forward from Phase 5 because the spell cache and magic hacks need them.
- **Mechanic** (`CLS.Mechanic`, src TC): 8 HP, Int, trained Computers + Crafting + 2; Perception/Fort/Ref expert at 1; proficiency progression from the class features (Will expert 3, weapons expert 5 / master 13, Reflex master 7, class DC expert 9 / master 17, light+medium armor expert 11 / master 19, Perception master 11 / legendary 17, Fort master 13); specialization 7, greater 15. Subclass: exocortex (Drone, Mine, Turret).
  - Mechanic's Ingenuity: extra skill-feat slots at 3/7/15 that take only Computers or Crafting skill feats (`slot.sk`), and +1 skill increase at each of those levels (the increase isn't restricted to Computers/Crafting by the sheet — spend it there).
  - Sheet → **Exocortex** card: Mine (mines a day = 4 + Int + 2 per 5 levels, tracker; Detonate Mine damage dice, burst size and basic Reflex DC from class DC), Turret (AC = class DC, HP 10 + (2 + Int) × level, Hardness 5/10/15/20, Fort/Ref trained → expert 10 → master 15 with Int, HP field), Drone (note until the Companion tab, Phase 4). Mods known (Modify list, Damage Customizations at 5, exocortex mods, feats that add mods — names read from the rules text) as chips; enduring-mod field from 13th. Full rest refills mines and the turret's HP.
  - Prerequisites understood: "mine exocortex", "drone or turret exocortex" (Exocortex Experimenter's picks count), "<language> programming language", "administrator privileges", "spellcasting class feature" (any caster class).
- **Technomancer** (`CLS.Technomancer`, `prepared:true`): 6 HP, Int, trained Arcana + Computers + 1; arcane; spell attack/DC expert 7, master 15, legendary 19 (class DC stays trained — the features raise only spell proficiency); Reflex expert 5, Fort expert 9, Perception expert 11, simple weapons expert 11, light armor expert 13, Will master 17; specialization 13. Subclass: programming language (DPS++, FORTRUN, Servoshell, Viper).
  - Slots (Tech Core table): a new rank arrives with 2 slots, 3 from the next level; 5 cantrips; one 10th-rank slot at 19 (two with Root Access); Cache Caster adds one slot of the highest 1st–9th rank that takes spell cache spells only.
  - **Prepared Spells tab**: Spell Database (cantrips and spells, `c.spells.dbC` / `c.spells.db`, with the book's count shown), Spell Cache (the language's spell for each castable rank, plus Expanded Cache / Spell Library picks in `c.spells.cacheX`), Focus spells (magic hacks added automatically: initial at 1, Advanced/Greater Magic Hack, Cross-Platform Application, Black Hat Trick, Jury-Rigged Turbocharge, Liminal Hyperlink, Speedrun), 5 prepared cantrips, and a card per rank with one picker per slot (`c.spells.prep[rank][i]`; database + cache spells of that rank or lower). Cast expends that slot (`c.spells.px[rank][i]`, mirrored into `c.spells.used` so the Sheet, Print and Word slot boxes work unchanged); an expended slot shows "Expended" (tap to restore). Download Spell swaps an unexpended slot for a cache spell. Warnings: spell not in the database/cache, too high a rank, non-cache spell in the Cache Caster slot.
  - **Overclock** card (Spells tab and Sheet): Overclock Gear toggle + which item, the language's overclock boost, Overclock Pulse action, Jailbreak Spell with the language's spellshape and basic (3rd) / advanced (8th) jailbreak; Hardware Expansion's extra boost. Full rest ends the overclock. A prepared-slot cast's toast reminds you that you can Overclock Gear.
  - Firmware enhancements applied: DPS++ (martial tech weapons use your simple-weapon rank), FORTRUN (medium armor uses your light-armor rank). Servoshell's minibot and Viper's spell gems are text.
- **Multiclass archetypes**: Mechanic Dedication (exocortex choice; Computers + Crafting trained), Basic/Advanced Engineering (gained mechanic feat), Expert Mechanic (Computers or Crafting expert), Mechanic's Ingenuity (note); Technomancer Dedication (programming language choice; overclock), Basic/Advanced Technomancy (gained feat), Basic Magic Hack (initial hack), Firmware Enhancement, Jailbreak the System, Overclock Pulse Expert; Technomancer archetype spellcasting is the archetype spell card with prepared slots (Parallel Computing adds a second slot for every rank below your two highest).
- **Focus spells are now filtered by class**: the focus picker offers your class's focus spells and those of your archetypes' classes (`cl` on each focus spell; Player Core's from `src/tools/focus_classes.py` → `data/focuscls.json`).
- Fixed along the way: a spontaneous caster with another class's spellcasting dedication now gets the archetype spell card on the Spells tab; archetype spellcasting is ignored for your own class's dedication (an illegal pick).
- Print: page 2 lists exocortex/mods/programming-language lines; page 4 for a technomancer shows "Prepared today" with ☐/☒ per slot, the database and the cache. Word: a "Class Mechanics" section, database and cache rows, prepared spells by rank.
## Known simplifications
- Most other feat effects (conditional bonuses, new actions, etc.) are not auto-applied: use the manual bonus fields. Auto-applied: Toughness, Fleet, Incredible Initiative, Canny Acumen, Soldier's Toughness.
- Feat roll chips are text-detected (see Feat rolls); a feat whose roll depends on a choice the sheet doesn't track (e.g. "your connection skill", "a Recall Knowledge skill") gets no skill chip.
- Golarion Survivor Human's archaic-weapon familiarity isn't applied (Player Core has no weapons with the archaic trait); it stays a note. Same for Salvation's End Dwarf.
- Imported effects (Galactic Ancestries, Galaxy Guide) come from Foundry's rule elements; conditional parts are notes or situational entries, so read Details for the full ability. Heritage restrictions on standardized feat options ("nelentu only") are shown, not enforced. Clan Kindred's "counts as dwarf" isn't modeled.
- Feats that train a skill you already have ("…you instead become trained in a skill of your choice"): add the replacement in Extra trainings.
- Innate spells from Pathfinder spells that Starfinder Player Core doesn't print (e.g. Cairn Form, Regenerate, Dragon Form) show without a Details link or dice. Per-hour and per-10-minute innate spells are tracked as daily uses.
- New feats have no damage-dice chips (only skill/save chips).
- Archetypes: other classes' class DCs (Envoy, Operative, Solarian, Soldier dedications), solar weapon proficiency, Warp Reality/Aim and focus spells from Basic Warp Spell / Basic Epiphany are notes, not calculated; the "your X level is half your character level" rule for Advanced feats' prerequisites isn't checked; retraining limits aren't checked. Xenodruid and Hellknight membership prerequisites are judged by you.
- Armor check penalty isn't applied to skill DCs (only checks) and isn't removed for attack-trait actions (e.g., Grapple via Athletics) — the sheet shows the skill modifier only.
- Conditions picked in Defenses & Conditions are display-only; clumsy from encumbrance is the only status penalty applied, so non-stacking isn't checked.
- Selling always returns half price; GM-specific sale prices aren't modeled (edit Credits directly).
- Only one custom armor is stored per character (making a new one replaces the old definition).
- Typing a name into a custom gear row doesn't re-render the row right away, so its Invested/Equipped boxes update on the next re-render (e.g. switching tabs).
- Weapon/armor upgrades are tracked — see [upgrades-and-gear-effects.md](upgrades-and-gear-effects.md).
- Solarian solar weapon/flare proficiency is not modeled.
- Tech Core classes: drone, mine and turret stat blocks and companion rules wait for Phase 4 (only the key numbers are shown); mods are listed, not applied to items; the spell database count isn't enforced; Download Spell's once-per-10-minutes, Overclock's 1-minute duration and Jailbreak's "not again until your next turn" are not timed; Mechanic's Ingenuity skill increases aren't restricted to Computers/Crafting; Advanced Engineering/Technomancy's "half your level" prerequisite rule isn't checked; Viper spell gems, Servoshell's minibot and the Administrator Privileges limits are text.
- Whiskar Silverfang is a legal reconstruction, so HP is 16 rather than 15 on the original PDF.

## Full rules text in Details (Nov 30, per Ben)
- Every "Details for …" popup (spells, feats, actions, heritages, backgrounds, class choices like paradoxes/connections) shows the entry's full rules text instead of a one-line summary — including action-count versions, degrees of success and Heightened entries, with action icons. Spells also show Cast / Range / Area / Targets / Defense / Duration. The Archives of Nethys link stays at the bottom.
- Data: src/data/rules.json from src/tools/rules_text.py (Foundry VTT sf2e packs preferred, pf2e for shared entries; ORC). Foundry markup is turned into words at build time (@Damage → "2d6 fire", @Check → "basic Reflex save", @Template → "20-foot burst"), and only simple tags are kept (p, strong, em, lists, hr, tables). Coverage: all 399 spells, 669 feats, 103 actions, 45 heritages, 39 backgrounds, 27 class choices. The page grew from ~1.0 MB to ~1.8 MB.
- data/actions.json (the "Add from List" text) now uses the same conversion. Before, area sizes were dropped — e.g. Warp Reality read "a burst" instead of "a 20-foot burst", Cosmic Blast lost "120-foot" and its damage type, and some saves read "check save" (13 actions fixed).
- Feats tab: each chosen feat shows its longer rules text (clamped like spells) with "Details for …" below the description, as on the Spells tab.

## Actions card (Nov 30, per Ben)
- Sheet → Actions, Free Actions & Reactions (under Effects in the bottom-left column since Nov 30; before that on the Feats tab) shows each action like a spell card: action icon, name, cost and trait tags, Trigger, description (clamped), "Details for …", then Use (only when it has options), Edit and Remove — all the same 36px-tall outlined buttons sized to their text (the general `.row>.x` rule makes ✕ buttons 40×40 icons, so `.actbtns` overrides it; Nov 30). No text boxes on the card.
- Header lines (Nov 30, per Ben): Frequency, Trigger, Requirements and Cost sit above the description in the brighter text (.acttrig) and are taken out of the description so they show once (actParts()). Your own Trigger wins over the rules one; a leading "Requirements: …." in your own Effect text is lifted into the header too. Same on the Sheet list, Print and Word export.
- Description: your own Effect text if you wrote one; otherwise the action's rules text (Player Core action or a feat with an action cost). Text the list filled in when the action was added counts as "not your own", so older characters pick up the corrected rules text (actOwn()). The same text is used on the Sheet's Actions & Reactions list, Print and Word export.
- Edit opens a popup (name, traits, action type, trigger, Effect — "Your notes" for list actions). "Add Custom Action" opens the same popup empty; nothing is added until you save. Data is unchanged (c.actions [{name, act, traits, trigger, effect}]).

## Choosing between effects (Nov 30, per Ben)
- When a spell or ability has more than one effect, Cast / Use opens a popup with one button per effect (name + its text); the roll follows the choice. For slot and Focus spells the choice comes before the slot or Focus Point is spent; closing the popup spends nothing.
- Detected at build time (rules.json "o"): action-count versions (⟦1⟧⟦2⟧⟦3⟧ paragraphs — Heal, Harm, Infusion, Drive) and named options (<strong>Name</strong> paragraphs or list items — Warp Time, Earthquake, Telekinetic Tantrum, Vibe Check, Sift the Sphere, Prestidigitation, Commune With Tech, Discharge, One with Plants/Stone, Leap, Administer First Aid, Telepathic Conduit and the solarian Graviton-/Photon-Attuned feats and Nimbus Surge). Battle-form spells, proficiency-rank tables, affliction stages and counteract tiers are left out.
- Dice per option: the option's own dice (heightened like the spell's base dice when the damage type matches, e.g. Warp Time Fast Forward, Earthquake Collapse); an option without dice rolls nothing when another option has dice (Warp Time Rewind shows its temporary HP, +5 per heightening); otherwise the spell's base dice, plus a flat bonus the option names (Heal/Harm 2-action +8 healing, +8 per rank above 1st; Infusion +6) labeled "for healing only".
- Abilities: action cards and Feats-tab feats with options get a "Use" button that opens the same popup and rolls any dice the option lists.

## Sessions heading (Nov 30, per Ben)
- "Session Notes" on the Sessions tab is centered with the same glowing line under it as the card headings; "+ New session" sits right-aligned just below the line.

## Spells with choices — second pass (Nov 30, per Ben)
- Some spells have no damage data in the Foundry packs (the dice are only in the text) or have choices the paragraph detector can't see. data/spellfix.json fixes these by hand; build.py merges its dm/hg/dd/bs/ddt/table into the spell and its options into the effect popup:
  - Injury Echo (bludgeoning/piercing/slashing, 1d8 +1d8 per 2 ranks), Ricochet (bludgeoning/slashing, 2d4 +1d4/rank), Shadow Blast (10 damage types, 6d8 +1d8/rank, basic Reflex or Will — target's choice), Shifting Surge (5 types; 1d6 extra of the weapon's type +1d6 per 2 ranks), Supercharge Weapon (1d6 +1d6 per 2 ranks).
  - Blazing Bolt: 1/2/3 actions = 1/2/3 rays, each with its own attack and damage (2d6 +1d6/rank for 1 action; 4d6 +2d6/rank for 2–3).
  - Entropy Strike (not tech: 5d8 void; tech: 2d6 persistent acid + glitching, +1 die/rank), Root of All Pain (choose the target's save result: 2d8/4d8/6d8 mental), Telekinetic Tantrum (each effect has its own defense: Fortitude, basic Reflex, or spell attack), Resist Energy (5 types, no roll).
  - Warp World rolls its d6 table automatically and rolls that row's damage (4d12 of the row's type, plus 1d6 persistent where listed, +1d12/+1d6 per rank).
- Spells that grant Strikes rather than dealing damage when cast (battle forms, Skyfire Wings, Wild/Eldritch Bond, Elemental Weapon, Infuse Vitality, Illusory Creature, Carcinization) still roll nothing on Cast.
- Spell cards: cantrips' Cost shows just the actions (the "no slot" note was removed).

## Consumable bonuses on saves and skills (Nov 30, per Ben)
- Situational bonuses from consumables in use (Medpatch, Infiltrator/Shimmerstone serums — the Active effects chips) show as green tags on the saving throws or skills they help, e.g. "Medpatch (+2)" on Fortitude, Reflex and Will; "Shimmerstone Serum (+2)" on every skill for Recall Knowledge. The tag's tooltip says what the bonus is for; tapping it rolls that save or skill with the bonus (item bonuses don't stack with armor resilient or other item bonuses — the higher counts). The row's own number stays the normal modifier, since the bonus is situational.
- Effects card: those entries are descriptions only ("Shown in green on your saving throws — tap it there to roll with the bonus"); no roll buttons. Situational bonuses from worn gear and toolkits keep their roll buttons in Effects.
- Code: consName(), isConsSit(), sitModG(), sitTags().

## Action list check (Nov 30)
- Checked against Archives of Nethys (basic actions, Player Core pg. 408–411) and every Player Core action, class feature and ancestry feature with an action cost in the Foundry sf2e packs. Added Push Off (Foundry marks it passive; it's 1 action — COST_FIX in actions.py). Now 104 actions; all six classes' and every ancestry's actions are in.
- Not in the list on purpose: Cast a Spell (variable cost — spells are cast from the Spells tab), focus spells such as Warp Time (Spells tab → Focus Spells), and actions a spell grants while it lasts (Phasic Flurry, Burrowing Charge, Dragon Breath).

## Actions card on the Sheet (Nov 30, per Ben)
- The Actions, Free Actions & Reactions card (Add from List, Add Custom Action, Use / Edit / Remove) sits on the Sheet directly under Effects (bottom-left column). It was removed from the Feats tab, which is named "Feats" again. The Sheet's old compact read-only "Actions & Reactions" list in the right column was removed, since it would repeat the same actions. Print and Word export still list actions.

## Innate & Signature Spells (Nov 30, per Ben)
- One index, spellIndex(c), feeds the Spells tab's "Innate & Signature Spells" section (it replaced the "Innate Spells" card and its text boxes):
  - granted innate spells — from your heritage and feats (the INNATE table), with the spell picker where the grant lets you choose;
  - your own innate spells — "Add Innate Spell" opens a searchable list of every spell; each added spell has Rank (cantrip or 1–10), Uses (at will, 1–3 per day) and Tradition dropdowns and a Remove button. Stored in c.spells.innX [{n, r, d, tr}]; daily uses in c.spells.inn['x#i'] like the granted ones (reset by Full rest);
  - signature spells — the repertoire spells marked "Make signature" (Mystic, Witchwarper from 3rd level).
- Each entry is a spell card like the repertoire ones: name, Innate/Signature, rank and tradition tags, Range, Targets/Area, Cost, Defense (with DC or attack), Damage at that rank, Duration, description, Details, source.
- Cast: innate spells use the innate spell attack and DC and spend a daily use (at-will ones don't); signature spells open a rank picker (every rank you have slots for, from the spell's rank up, with slots left) and spend a slot of that rank, heightened to it. Spells with several effects then ask which one (as elsewhere).
- Text already typed in the old "Other innate spells" / "Signature spell notes" boxes still shows as "Older notes" at the bottom of the section (only when not empty). Print and Word list added innate spells with the granted ones.

## Actions: edit on Feats, view on Sheet (Nov 30, per Ben — replaces "Actions card on the Sheet" above)
- The editable Actions, Free Actions & Reactions card (Add from List, Add Custom Action, Use / Edit / Remove, edit popup) is back at the bottom of the Feats tab (tab still named "Feats").
- The Sheet shows a read-only "Actions & Reactions" list under Effects (actsView()), styled like Features & Feats: action icon, name (opens Details with the full rules), cost and trait tags, Frequency/Trigger/Requirements lines, the description (3 lines), and a Use button only for actions with several effects. No add/edit/remove there — a note points to the Feats tab.


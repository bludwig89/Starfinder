# Upgrades & gear effects — design and as-built notes (Nov 29)

Status: **built Nov 29** (repo commits b1277ed, b14ce26, 720663f, 2eaef03; live on the Claude page and GitHub Pages). The "as built" notes are at the end; Part 3's open questions were settled as: effects apply only while equipped (invested items need the box), each container makes the first 2 Bulk of its contents free, Force Field damage routes automatically, and timed buffs apply while active. Scope is Player Core only, as with the rest of the sheet.
Sources: AoN 2e rules pages (Armor Upgrades, Weapon Upgrades, Install Upgrade, Augmentations, Improving Equipment) and the Foundry VTT sf2e equipment pack (Player Core entries only).

---

## Part 1 — Upgrade system

### 1.1 Rules the sheet has to follow (Player Core)
- Armor and weapons have upgrade slots, and the number depends on grade (data/grades.json). Each upgrade takes **one slot**.
- **Shields have 0 slots** in Player Core, and Install Upgrade only targets armor or a weapon. No shield upgrade UI is needed.
- **Install Upgrade** (exploration, manipulate): 10 minutes, needs a **repair kit** (sheet item: Repair Toolkit) and a free hand. Uninstalling uses the same activity. You can't install more upgrades than the item has slots.
- Upgrades only work while the weapon is **wielded** or the armor is **worn properly**. For the sheet that means only the equipped weapon or worn armor applies effects. Weapon upgrades sit on weapons in the Strikes list, which are treated as wielded.
- **Part-limited weapon upgrades** allow one per weapon: anything "installed in a weapon (sight)" (Sniper's Scope, Truesight Sight) or "(grip)" (Smuggler's Grip tactical).
- **Mutual exclusions and requirements** come from each upgrade's Usage line:
  - Silencer needs a ranged weapon without a Loudener; Loudener needs a weapon without a Silencer.
  - Bipod needs a kickback weapon. Undermounted Grenade Launcher needs a two-handed weapon. Fireburst Chamber needs a grenade launcher or an undermounted one. Retrieval Boosters only matter on thrown Strikes.
  - Basic Environmental Protection needs armor with the exposed trait and removes that trait. Adaptive Energy Shielding needs armor that already has Energy Shielding.
  - Energy Shielding can be installed more than once, but each copy must use a different damage type.
- **Limited-use upgrades**: the "X per day" count belongs to the upgrade itself. Moving or reinstalling it doesn't reset the count; it resets at daily preparations.
- **Improving an item** (raising its grade) adds slots. The rules don't say installed upgrades are lost, so they stay.
- An item never has upgrades and runes at the same time. This doesn't matter here because the sheet has no runes.
- No level or grade limit on which upgrade goes in which item. The upgrade's own level and price are the only gate.
- Related slot sources: **Hardlight Handwraps** (magic item, 1–4 slots by grade) let unarmed attacks take weapon upgrades. **Orichalcum** gives a weapon one extra upgrade slot.

### 1.2 Upgrade list (Player Core: 38 upgrades)
Each upgrade gets an effect class that decides how the sheet handles it:

| Class | Meaning on the sheet | Upgrades |
|---|---|---|
| **A — auto stat** | Changes a number on the Sheet | Active Camouflage (+1/+2/+3 item Stealth), Load Lifter (encumbered at 6/7/8+Str, max 11/12/13+Str), Mobility Enhancer (armor Speed penalty −5/−10 ft), Energy Shielding (resist 5/10/15 to a chosen type), Explosive Defense Unit (resist 2 to area acid/cold/elec/fire), Radiation Buffer (resist 2/4/8/12 vs radiation poison + status Fort), Darkvision Visor (darkvision sense), Auto-CPR Unit (recovery check DC 8 + dying instead of 10), Basic Env. Protection (removes exposed) |
| **B — Strike change** | Changes a Strike's damage, traits or penalties | Flaming / Frost / Shock / Loudener (+1d6 typed damage), Entropic Destabilizer (+1d4 void), Holy Module (+1d4 spirit, 3d4 vs unholy), Merciful (gains nonlethal, no persistent), Smuggler's Grip (gains concealable), Bipod (cancels kickback −2 while set up), Ghost Killer (trait tag), Quicklock (quickened for Strikes only — note) |
| **C — crit / situational note** | Text chip on the Strike; nothing calculated | Crit riders on the damage modules (persistent fire, slowed DC, deafened DC, arc damage, frightened), Fear Projector, Tactical Silencer, Sniper's Scope / Truesight Sight Seek bonus, Filtered Rebreather (status Fort vs inhaled), Thermal Capacitor (temperature protection) |
| **D — activated / tracked** | Button + uses-per-day boxes | Force Field (HP pool, regen per turn, 3/day, crit flat check DC), Jetpack (fly 20/40 ft, 1 min), Jump Jets (1/round), Cloaking Device (1/day or 3/day), Adaptive Energy Shielding (reaction 1/10 min, switches resist type), Maneuvering Unit (zero-g Thrust), Sniper's Scope Adjust Sight (range boost to next turn), Fireburst Chamber (mode toggle), Undermounted Grenade Launcher (loaded grenade), Animated Intelligence (Autoattack), Explosive Defense Unit (stored grenade) |
| **E — flavor** | Name only | Glamer Projector, Uniclamp (attached item name), Commercial Silencer |

### 1.3 Data and storage
- Upgrade rules live in the UPG table in src/template.html (kind, part, req, excl, opt, fx(gradeIndex, option)). Per-grade level, price and effect text come from data/grades.json (`g` section).
- Effect vocabulary returned by fx(): `sk` (item bonus), `sit` (situational bonus), `res`, `sense`, `move`, `encB` / `maxB`, `armSpd`, `dyingDC`, `rmTr` / `addTr`, `dmg` (extra dice + type), `crit` (note), `note`, `noKick`, `ff` (Force Field), `act` (activated ability).
- Character storage (backward compatible; old saves load with no upgrades): `w.up = [{n, g, opt}]` on each weapon; `c.armorUp` for the worn armor (Inventory armor rows keep their own `up`, so upgrades move with the armor on Unequip/Wear); Hardlight Handwraps gear row `g.up`; Mod Fanatic Android personal slot `c.bodyUp`. Uninstalled upgrades are normal gear rows with their grade.

### 1.4 calc() / strike() hook points
- Skills: auto item bonus = max(manual `c.itemSk[s]`, best upgrade/gear item bonus) because item bonuses don't stack. The source shows as a tag on the skill row.
- Bulk: `R.enc = 5 + Str + lift.e`, `R.maxB = 10 + Str + lift.m`.
- Speed: armor penalty reduced by Mobility Enhancer before the Strength adjustment.
- Resistances: auto lines above the Resistances chips, each with a source tag.
- Senses: darkvision / low-light added to the vision line.
- Dying: recovery DC 8 + dying with Auto-CPR.
- strike(): extra damage dice, added/removed traits, Bipod cancels the kickback penalty.

---

## Part 2 — Gear audit (all 151 rows in gear.txt)

Every gear row was checked against its Player Core text. Findings, grouped by what the sheet does:

### 2.1 Rule fixes (done)
1. **Augmentations can't be resold** (coded to your body) — no Sell button.
2. **Implant limit**: 4 implanted augmentations. Apex augmentations and Autorecognition Lens, Hearing Aid, Moodskin, Prosthetic Limb don't count.
3. **Invested limit**: 10 invested items.
4. **Containers**: up to 4 Bulk, and the first 2 Bulk of contents don't count.
5. **Null Space Chamber**: items inside don't count toward Bulk (capacity 25/50/100/150 by grade).
6. **Grenade Launcher** moved from Gear to Weapons so it can hold Fireburst Chamber.
7. **Mobility Enhancer** added (it was missing).

### 2.2 Passive effects (auto-applied while equipped)
| Item | Effect |
|---|---|
| Shielding Skin | +1/+2/+3 item bonus to all saves (higher of this and armor resilient applies) |
| Speed Suspension | +5/+10/+15 ft item bonus to land Speed |
| Apex augmentations (Artificial Immortalizer – Con, Cognition Accelerator – Int, Cosmic Connector – Wis, Hypernerves – Dex, Muscle Invigorator – Str, Presence Intensifier – Cha) | Attribute +1 or to +4, whichever is higher (only one apex applies). Plus: Hypernerves +3 Acrobatics, Muscle Invigorator +3 Athletics, Presence +2 Diplomacy & Intimidation, Cognition +3 Recall Knowledge (situational) |
| Antigrav Harness | +1/+2/+3 Acrobatics (invested) |
| Programmer's Plushie | +1/+2/+3 Computers (invested) |
| Aeon Stone (Uplifting) | +1 Acrobatics; other types have their own effects |
| Retinal Reflectors / Darkvision Capacitors / Telepathy Node | low-light vision / darkvision / telepathy 30 ft |
| Gill Sheath | breathe water and air |
| Ultralight Wings | fly 30/30/40/60 ft while deployed; not in more than light armor or while encumbered |
| Venom Spur / Laser Eye | new unarmed Strikes |
| Hardlight Handwraps | unarmed attacks get the grade's dice/tracking and 1–4 upgrade slots |
| Duo-Enhancers | not modeled (note only) |
| Dermal Plating | note |

### 2.3 Situational bonuses and tool requirements
Shown as entries with their own roll button in the Effects card, not added to the base modifier.
- **Required tools**: Hacking Toolkit (Hack), Infiltrator's Toolkit (Pick a Lock, Disable a Device), Maker's Toolkit (Craft from UPBs), Repair Toolkit (Repair, Install Upgrade), Medkit (Administer First Aid, Treat Disease/Poison/Wounds).
- **Tactical-grade +1 item bonus**: Hacking, Infiltrator's, Maker's, Repair, Medkit, Climbing Kit (Climb), Field Scientist's Toolkit (Recall Knowledge with Nature/Lore), Holoskin (Impersonate), Musical Instrument (Performance with it).
- **Others**: Datajack, Chemalyzer, Microgoggles, Magboots, Sunshades (T), Hideaway Limb, Vocal Modulator, Voice Amplifier, Designer Container, Diva's Microphone, Pain Journal, Akashic Lens, Explorer's Canteen, Retinal Reflectors / Darkvision Capacitors (visual Seek), Autograppler.

### 2.4 Activated / limited-use items (Item actions in the Effects card)
Cardiac Accelerator, Cloaking Skin, Psychoactive Eyes, Regenerative Rune Splice, Dragon Gland (damage roll + basic Reflex DC), Artificial Immortalizer (50 temp HP button), Cognition Accelerator, Cosmic Connector, Hypernerves, Muscle Invigorator, Presence Intensifier, Akashic Lens, Antigrav Harness, Pain Journal, Diva's Microphone, Programmer's Plushie, Reusable Grenade Shell, Nano-Optics Node, Fire Extinguisher.

### 2.5 Consumables ("Use" button spends one) — rules pass Nov 30, per Ben
- **Grenades** (Electromag, Flash, Frag, Incendiary, Smoke): damage roll; targets save against your **class DC**. Flash shows its failure effect; Smoke says what the cloud does. Each grade's "Critical …" text is the grenade's critical specialization effect (it applies only to creatures that critically fail, and only if you have grenade critical specialization), so the notice says that in a separate line: Electromag → tech creatures/items become glitching N; Frag → persistent bleed; Incendiary → knocked N feet away from the grenade; Flash → the listed condition.
- **Medpatch**: rolls only the grade's healing dice (e.g. Commercial 1d6, Tactical 3d6+6) and adds it to HP. The grade's "bonus is +N" is **not** added to healing: it's an item bonus to saving throws against diseases and poisons for 10 minutes. The healing notice says so, and the bonus appears in Effects → Situational bonuses with Fortitude/Reflex/Will roll buttons (doesn't stack with armor resilient — the higher item bonus counts).
- **Commando Serum**: 1d10+5 temp HP and +5 ft Speed for 1 minute (both in the notice).
- **Timed buffs** (Active effects chips): Celebrity, Infiltrator, Shimmerstone (+2 Recall Knowledge picker, +1 to saves against mental effects with save roll buttons), Sharpshooter and Bone Serum.
- **Hypopen, Sprayflesh**: show the effect (they affect a target).
- **Spell Gem / Spell Ampoule / Spell Chip**: "Cast" uses the spell named in the item's Notes box; add the rank after a comma when it's higher than the spell's lowest rank ("Heal, rank 2", also "Heal (rank 2)" or "2nd-rank Heal"). Spell Gem and Chip use your spell attack and DC (the spell must be on your list and tradition). A Spell Ampoule is injected and uses the amp's own DC, so it rolls only the spell's dice. Gem and Ampoule are used up; a Chip isn't.

### 2.6 Later (needs its own design)
- **Precious materials** (Cold Iron, Silver, Abysium, Adamantine, Aucturnite, Siccatite, Djezet, Noqual, Shimmerstone, Orichalcum) are gear rows, but in the rules they're a property of a weapon/armor/shield. Proposal: a "Material" dropdown on each weapon/armor/shield, including Orichalcum's +1 weapon upgrade slot.
- **Solarian crystals** (Weapon Potency, Striking, Gluon, Graviton, Photon, Quasar, Cycling orbitals) depend on modeling the solar weapon, which the sheet doesn't do yet.

### 2.7 No mechanical effect (left as is)
Archaic Text, Cable Line, Camping Kit, Data Chip, Holospark, Hygiene Kit, Infinity Deck, Lock, Maker's App, Microphone, Wheelchair, Comm Unit, Emergency Beacon, Portable Amp, Datapad, Radiation Sweeper, Flashlight, Autorecognition Lens, Hearing Aid, Moodskin, Prosthetic Limb, Photosynthetic Skin, Wildwise Graft, Autodreamer, Cost of Living, Spellcasting (service).

---

## Implementation notes (as built)
- Code: the "upgrades & item effects" block in src/template.html (UPG, GFX, CONS tables; holder(), upFit(), itemFx(), strikeUps(), allStrikes(); UI in upCtl(), upDetailHTML(), installHTML(), targetHTML(), fxCard(), ffBox(), useItem()).
- Rules used (SF2e Player Core): one upgrade per slot; slots come from the weapon/armor grade (grades.json index 3); shields have none. Install Upgrade = 10 min, a repair kit and a free hand (the picker warns if there's no Repair Toolkit in Inventory but doesn't block). One sight and one grip per weapon; Silencer and Loudener can't share a weapon; Bipod needs kickback; Undermounted Grenade Launcher needs two-handed; Fireburst Chamber needs a grenade launcher; Retrieval Boosters need thrown; Basic Environmental Protection needs the exposed trait (and removes it); Adaptive Energy Shielding needs Energy Shielding; each Energy Shielding needs a different damage type.
- Upgrades move with armor on Unequip/Wear/buying new armor; selling or dropping a weapon, armor or handwraps puts its upgrades back in Inventory. Custom weapon and custom armor forms have an "Upgrade slots" field.
- Sheet UI (layout changed Nov 30, per Ben): the slot diamonds (filled = used, red = over) sit right after the item's name — weapon, worn armor, Mod Fanatic personal slot, and the Hardlight Handwraps name field in Inventory (e.g. "Artillery Laser ◆◇"). The installed upgrades are listed below the item's details (traits, range, crit and upgrade notes; for handwraps, after the grade effect): a chip per upgrade (grade initial; type dropdown for Energy Shielding; ✕ uninstalls to Inventory), "+ Install" while a slot is free. Install picker: "From your inventory" (fitting ones get Install, others greyed with the reason) and "Buy & install" (grade dropdown, price, pays from credits). Inventory upgrade rows have an Install button; Compendium → Gear upgrade rows have "Buy & install…". Lowering a grade below the installed count turns the extra chips red; they stop working.
- **Upgrade details popup (Nov 29, per Ben)**: an installed upgrade's name on its chip is a button (dotted underline) that opens a popup: kind and the item it's in, traits, the over-slot warning if it doesn't fit, description, the damage-type choice (Energy Shielding), "On your sheet" (what the sheet applies at this grade, from fx()), a Grades table (only when there's more than one grade) with each grade's level, price and effect, "Installed" on the current one and "Upgrade · N cr" on higher ones — pays the price difference, disabled when credits are short or the grade wouldn't fit — plus an AoN link and "Uninstall — back to Inventory". Handlers: data-upd (open), data-upgr (raise grade); window.__mod = {t:'upd', key, j}.
- Strike effects: extra damage dice listed under the damage (rolled with it; persistent damage isn't rolled), crit riders and notes under the weapon, added traits (Merciful → Nonlethal, Smuggler's Grip → Concealable). Kickback: +1 damage always, −2 circumstance to attack when Str < +2 unless a Bipod is installed. Hardlight Handwraps (invested) give unarmed Strikes its grade's dice/tracking and its own upgrade slots. Grenade Launcher is a weapon (martial ranged, grades Commercial/Tactical/Superior/Ultimate with 0–3 slots and tracking 0–3): its row shows "Area Fire — targets save against the grenade (your class DC)" instead of attack rolls.
- Force Field: tracker in the Hit Points card (HP by grade 6–42, regains 2–8 at start of turn, crit flat-check DC button, Raise uses 1 of 3/day, Deactivate). While it's up, Damage goes to it first, then temp HP, then HP; at 0 it drops (can't raise for 10 minutes).
- Gear effects apply only while equipped (per Ben): Inventory rows with effects get an "Equipped" checkbox ("Implanted" for augmentations); invested items use their Invested box. Applied automatically: apex augmentations, item bonuses to skills (highest wins over the manual Item field), Shielding Skin vs armor resilient, Speed Suspension and Commando Serum, Load Lifter, Mobility Enhancer (shown struck through), resistances, senses, Auto-CPR, Venom Spur / Laser Eye Strikes (tagged "augmentation", no Sell/✕), Ultralight Wings / Jetpack / Gill Sheath in Special movement. Upgrades work only while installed in the wielded weapon or worn armor (or Hardlight Handwraps, when invested).
- Upgrade effects are labeled with the upgrade's name only, no grade (e.g. "+1 Active Camouflage" on Stealth, not "Active Camouflage (Commercial)") — on skill tags, the Effects card, resistances and item actions (Nov 30, per Ben). The grade still shows as the initial on the upgrade's chip and in its details popup.
- Toolkit Use button (Dec 2, per Ben): every item with a tool skill (Hacking, Infiltrator's, Maker's, Repair Toolkit, Medkit…) has a Use button in its Gear row that rolls that skill with the toolkit's item bonus for its grade (only if higher than item bonuses already on the skill). Works whether or not Equipped is ticked, since using it means holding it. Helper: toolUse(c,R,g).
- Situational bonuses each have their own roll button in the Effects card (skill picker for any-skill bonuses; non-stacking item bonuses marked "no extra"). Toolkits only add at tactical grade.
- Effects card (Sheet, left column under Defenses): ancestry choices, unequipped-item notice, warnings (implants over 4, invested over 10, more than one apex, duplicate Energy Shielding types, too many upgrades), Active effects, Situational bonuses, Notes, Applied to your numbers, and Item actions (action icon, frequency, uses-per-day boxes, damage roll + target DC chips). Full rest resets daily uses, the force field and timed effects.
- Inventory: "Implants N/4" and "Invested N/10" counters; augmentations show "no resale" instead of Sell; choice dropdown for Dragon Gland / Pain Journal / Akashic Lens; "Use" on consumables; "Cast" on Spell Gem / Ampoule / Chip. Containers make the first 2 Bulk inside each free. With a Null Space Chamber, rows get a "Null space" box: no Bulk, no effects, capacity warning.
- Install window: up to 940px wide so nothing scrolls sideways; fit reasons wrap; on phones the rows stack.
- Print and Word export list installed upgrades with each Strike and the armor, add item actions to Actions & Reactions, and Word adds an "Item Effects" section.
- Not modeled (notes only): Duo-Enhancers, precious materials (incl. Orichalcum's extra slot), solarian crystals, conditional parts of upgrades (Sniper's Scope range boost, Undermounted Grenade Launcher firing), and whether installed upgrades add Bulk (the sheet counts their Bulk).

## Ancestry, heritage & ancestry-feat effects (built Nov 29; commit 720663f)
Source: Foundry sf2e ancestries/heritages/feats packs (Player Core entries). Code: ANCB / HERX / AFX / AOPT tables and ancList() in template.html, merged into itemFx().
- Ancestry: Barathu fly 20 ft and limited telepathy; Lashunta and Shirren limited telepathy; Kasatha Four-Armed and Skittermander Six-Armed (notes); Android Constructed (note).
- Heritages:
  - Movement: Winged Shirren fly 15; Scrabbler climb = land Speed; Briskwander +5 ft.
  - Senses: Gadraveech, Nightstalker and Deep Ysoki darkvision; Longsnout scent 30 ft (+2 circumstance chip); Networked shortwave 30 ft; Borai and Prismeni low-light vision, or darkvision if the ancestry already has low-light.
  - Defenses: Rime Walker cold, Sand Roamer fire and Early Stage precision resistance (half level, minimum 1).
  - Size and HP: Sand Roamer and Early Stage Small; Merged Barathu Large with ancestry HP 10; Korasha HP 8.
  - Attributes and skills: Damaya +Int/−Con with Diplomacy; Korasha +Str/−Wis with a Shove/Trip chip. Trained skills from Artificial Scion (Computers), Manufacturer and Akitonian Ysoki (Crafting), Tempering (Society), Shipborn Ysoki (Piloting).
  - Attacks: Swarm Exile bio-cannon (1d6 acid, range 20) and Everwhelp jaws as Strikes.
  - Armor: Plated Vesk scales work as medium armor while no armor is worn (+3 AC, +4 from 5th level, Dex cap +1, check −2, Str 3, comfort and exposed; no upgrades, no Sell or Unequip).
  - Mod Fanatic Android: one personal armor-upgrade slot under the armor table (c.bodyUp).
  - Everything else is a note.
- Ancestry feats:
  - Movement: Basic Insectile Flight fly 20 (25 for Winged Shirren); Adaptable Limbs land 20; Climbing Claws climb = land; Spectra Ascendant fly = land Speed plus darkvision.
  - Attacks: Tentacle Whip. Brutal Anatomy (claw/jaws/tail, two for Warblood Vesk) and Predatory (claw/jaws) attacks are chosen under "Ancestry choices" in the Effects card (c.featOpt).
  - Resistances: Molecular Modification (chosen types, half level), Void Blood, Harmonic Shielding, Electrical Shielding, Swarm Evolution, Perfectly Balanced.
  - Senses: Sensitive Antennae thoughtsense.
- Display: other Speeds show under the Speed box and in Special movement, as well as in print and Word. Senses drop low-light vision when darkvision is present. Size uses the heritage size.
- Not modeled: choice-based trainings (Skilled Human, Renewed Android), the rule that a heritage skill you already have becomes a free choice, conditional bonuses (shown as notes), and Damaya/Korasha's "free boost can't also be…" check.

## Tech Core gear (built Dec 1 — expansion Phase 5)
Book gear comes from `src/tools/import_gear.py` instead of hand tables: rule elements and "Activate" blocks give each grade's effect (`DATA.GX`), merged into UPG (armor/weapon upgrades, installable) and GFX (worn, implanted, invested items) only where no hand-written Player Core entry exists. Items whose effect is only in their text are hand-tabled in template.html (Extradimensional Cavity, Fins, Spinal Struts, Tremor Soles, Universal Translation App, Spell Server of the Streamer, plus notes). Grenades get CONS entries (save, basic, damage type) from Foundry; medical items with timed effects are hand-tabled. Details: sheet-build-notes.md → "Tech Core origins, archetypes and gear".

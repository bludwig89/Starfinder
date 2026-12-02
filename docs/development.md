# Development guide

How the sheet is built, published and maintained. Read this before changing anything.

## Layout
```
index.html, sw.js, manifest.webmanifest, icons/   ← the published web app (generated — don't edit by hand)
_config.yml                                       ← tells GitHub Pages to publish only the files above
src/template.html                                 ← the whole app: HTML, CSS and JavaScript
src/data/                                         ← game data merged in at build time (Player Core; other books as they're added)
src/build.py                                      ← template + data → src/index.html (single-file sheet, not committed)
src/build_pwa.py                                  ← src/index.html → root index.html, sw.js, manifest, icons
src/tools/feat_rolls.py                           ← rebuilds data/featx.json (feat roll chips) from the Foundry feat packs
src/tools/rules_text.py                           ← rebuilds data/rules.json (full rules text for Details, effect options)
src/tools/actions.py                              ← rebuilds data/actions.json (Add from List actions); uses rules_text.markup
src/tools/class_features.py                       ← rebuilds data/classfeat.json (class features by level)
src/tools/foundry_pub.py                          ← Foundry entries by book; writes docs/data-coverage.md
src/tools/regress.py                              ← regression check (see below)
src/tools/import_book.py                          ← imports one book's ancestries, heritages, backgrounds, feats… → data/books/<CODE>.json
src/tools/std_feats.py                            ← standardized ancestry feats → data/stdfeats.json
src/tools/archetypes.py                           ← archetypes (feats, additional feats) → data/archetypes.json
src/tools/import_gear.py                          ← one book's equipment (weapons, armor, shields, items, grades, effects) → data/gear/<CODE>.json
src/tools/focus_classes.py                        ← which class each Player Core focus spell belongs to → data/focuscls.json
docs/                                             ← documentation (not published to the site)
changelog/                                        ← changelog-YYYY-MM.md: every change, by month (not published)
```

## Build and publish
```
cd src
python3 build.py       # writes src/index.html
python3 build_pwa.py   # writes the site files to the repo root (needs Pillow: pip install pillow)
```
1. Edit `src/template.html` or `src/data/`.
2. Run both build scripts.
3. Test `src/index.html` in a browser (open the file directly; "Load example" adds Whiskar Silverfang).
4. Commit and push to `main`. GitHub Pages rebuilds automatically. The service-worker version is a hash of the page, so installed copies update the next time they're opened online.
5. Also publish `src/index.html` to the Claude page (https://claude.ai/artifact/LYvd4Q73u6kUvAPZXsSC95). Every sheet change goes to both places.
6. Update the notes in `docs/` for any rule, layout or data decision.
7. Add an entry to this month's changelog (`changelog/changelog-YYYY-MM.md`; see below) and commit it with the change.

## Changelog
Every change and addition is logged in `changelog/`, one file per month (`changelog-2026-12.md`, and so on). The first change of a new month starts a new file with a `# Changelog — <Month YYYY>` title. Inside a file:
- Each day has a `## YYYY-MM-DD` heading. Days are separated by a `--------` line, with blank lines around it.
- Each change is a bullet, `- **HH:MM** — summary` (US Central time), with sub-bullets for details. Plan decisions count as changes.
- New entries go at the bottom, so the file reads oldest to newest.

The log starts on 2026-11-30, when the repo was created; earlier work isn't listed.

## What GitHub Pages shows
Only the sheet. `_config.yml` excludes `README.md`, `docs/` and `src/` from the Pages build, so they stay in the repository but aren't served. If you add a new top-level file or folder that shouldn't be public on the site, add it to the `exclude` list. Files `build_pwa.py` writes (index.html, sw.js, manifest.webmanifest, icons/) have no front matter, so Jekyll copies them unchanged.

## Data sources
- Rules text, descriptions and stats: Archives of Nethys (Starfinder 2e Player Core), Nov 2026 → `data/*.txt`, `data/desc.json`, `data/grades.json`.
- Spell and feat details (ranges, damage formulas, roll detection): Foundry VTT sf2e/pf2e packs (ORC license) → `data/spellx.json`, `data/featx.json`.
- Actions for the Sheet's "Add from List" picker: Foundry VTT sf2e/pf2e action packs, list checked against Archives of Nethys → `data/actions.json` (`src/tools/actions.py`). Innate spells come from the Foundry sf2e heritage/feat packs and are written into `INNATE` in template.html.
- Full rules text for Details popups and the effect-choice popup: Foundry VTT sf2e/pf2e spells, feats, actions, heritages, backgrounds and class features (ORC) → `data/rules.json` (`src/tools/rules_text.py`).
- Class features by level: Foundry VTT sf2e class and class-feature packs → `data/classfeat.json` (`src/tools/class_features.py`).
- Other books' ancestry-side content (ancestries, heritages, backgrounds, feats, ancestry actions, languages, rules text, effects, innate spells): `src/tools/import_book.py <packs> <CODE>` → `data/books/<CODE>.json` (GA, GG; TC with `classes,spells` — an optional third argument picks the parts: origins, classes, spells). Imported books can also carry spells (`sp`) and programming languages (`plang`). Hand corrections: `data/books/fixes.json`. After importing, re-run `tools/feat_rolls.py` for roll chips.
- Other books' equipment: `src/tools/import_gear.py <packs> <CODE>` → `data/gear/<CODE>.json` (W/A/S/G rows with src, grade rows, item effects `gx` from rule elements and Activate blocks, grenade data). Hand-tabled extras for items whose effect is only in text: `Object.assign(GFX, …)` and the medical `CONS` block in template.html.
- Companions (Tech Core pp. 72-79): hand-entered from Archives of Nethys into `COMPT` / `CTIER` / `CSPEC` / `CUST` / `FAMAB` in template.html (the Foundry packs don't include the companion chapter).
- Standardized ancestry feats per ancestry: `src/tools/std_feats.py` → `data/stdfeats.json`.
- Which Foundry entries come from which book: `src/tools/foundry_pub.py` (also writes `docs/data-coverage.md`). Import tools use its `entries(kind, book)` helper.
- Scope: **Player Core**, with more books being added in phases (see [expansion-plan.md](expansion-plan.md)). Every data record can carry `src` (book code from `SOURCES` in template.html; missing = Player Core).

## Regression check (run after every change)
`src/tools/regress.py` loads `src/index.html` in headless Chrome (Playwright + Google Chrome) and builds 31 fixed test characters (Whiskar plus every class at levels 1, 3, 7, 12 and 20 with varied ancestries, gear and feats).
```
cd src && python3 build.py
python3 tools/regress.py snap /tmp/baseline.json   # before a change
python3 tools/regress.py diff /tmp/baseline.json   # after: every calculated number, the text of every tab, Print and the Word export
python3 tools/regress.py books                     # targeted checks (198): Books filter (with a fake second book), class features, weapon familiarity, ancestries, archetypes, Mechanic and Technomancer, companions, Tech Core origins/archetypes/gear, Absalom Station and adventures
```
Any difference must be one you meant to make. Regression characters are pure Player Core characters (other books turned off), so new books don't change them; `books` mode also builds every new ancestry and heritage at levels 1 and 5. The page exposes `window.__sheetEval` (end of template.html) so the script can reach the sheet's internal functions; it does nothing else.

## Conventions (agreed with Ben)
- One self-contained web page; tabs on screen, browser Print reproduces the 4-page ShadowR layout. Word export builds a .docx in the browser.
- Button labels are plain text — **no emojis**. The ⚠️ in encumbrance warnings is the one intentional exception.
- "Add …" buttons share one style: full-width outlined 40px button in a `.row.invadd`.
- Explanations go in click-to-open popovers or popups, not extra lines of text.
- Pick-lists open in a modal with toggle chips styled like the language buttons (+ name / ✓ name).
- Red marks something untrained or not working; no "Untrained" text labels.
- Old saved characters must keep loading: new character fields need defaults (see `norm()`).
- Characters are stored in browser storage on each device; Save / Load → Download/Upload moves them. On the web app, signing in syncs them through Firebase (see "Accounts and cloud sync" in sheet-build-notes.md). The Firebase config in template.html is public by design; Firestore security rules protect the data.

## Further reading
- [sheet-build-notes.md](sheet-build-notes.md) — every feature, rule interpretation and known simplification.
- [upgrades-and-gear-effects.md](upgrades-and-gear-effects.md) — upgrades, gear, augmentations, consumables, ancestry effects.

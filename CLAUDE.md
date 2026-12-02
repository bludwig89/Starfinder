# Starfinder 2e Character Sheet — working instructions

Read docs/development.md first (build, publish, conventions). Feature and rule decisions: docs/sheet-build-notes.md and docs/upgrades-and-gear-effects.md.

- Edit src/template.html and src/data/ only; the root site files are generated (`cd src && python3 build.py && python3 build_pwa.py`).
- Publish every change to both GitHub Pages (push to main) and the Claude page, then update docs/.
- Log every change and addition in changelog/changelog-YYYY-MM.md (one file per month; start a new file on the first change of a month). Add new entries at the bottom, oldest to newest, as `- **HH:MM** — what changed` (US Central time) under a `## YYYY-MM-DD` heading. Put a `--------` line, with blank lines around it, between days. Commit the entry with the change.
- No emojis on buttons; old saved characters must keep loading.
- Content beyond Player Core is being added book by book (docs/expansion-plan.md). Every record carries its book (`src`; missing = Player Core) and pickers respect the character's Books setting.
- After any change run the regression check (`cd src && python3 build.py && python3 tools/regress.py diff <baseline.json>` and `python3 tools/regress.py books`); see docs/development.md.

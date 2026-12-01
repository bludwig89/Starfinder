# Starfinder 2e Character Sheet — working instructions

Read docs/development.md first (build, publish, conventions). Feature and rule decisions: docs/sheet-build-notes.md and docs/upgrades-and-gear-effects.md.

- Edit src/template.html and src/data/ only; the root site files are generated (`cd src && python3 build.py && python3 build_pwa.py`).
- Publish every change to both GitHub Pages (push to main) and the Claude page, then update docs/.
- No emojis on buttons; old saved characters must keep loading.
- Content beyond Player Core is being added book by book (docs/expansion-plan.md). Every record carries its book (`src`; missing = Player Core) and pickers respect the character's Books setting.
- After any change run the regression check (`cd src && python3 build.py && python3 tools/regress.py diff <baseline.json>` and `python3 tools/regress.py books`); see docs/development.md.

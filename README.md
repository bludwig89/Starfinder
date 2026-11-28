# Starfinder 2e Character Sheet

An interactive Starfinder Second Edition (Player Core) character sheet that runs in any browser and installs like an app.

**Open it:** https://bludwig89.github.io/starfinder/

## What it does
- Build a character from ancestry, heritage, background and class dropdowns; boosts, HP, skills, saves, AC and proficiencies are calculated for you, levels 1–20.
- Feat pickers filtered by slot level, a spell repertoire with slot tracking and Cast buttons, and d20/damage roll buttons.
- Equipment grades (Commercial → Paragon) for weapons, armor, shields and gear, with Purchase and Upgrade buttons that spend credits.
- A searchable compendium of Player Core weapons, armor, shields, gear, spells and feats with short descriptions.
- Session notes, a printable sheet, and multiple characters.

## Install it
- **Computer (Chrome or Edge):** open the link, then click the install icon at the right end of the address bar.
- **iPhone / iPad (Safari):** Share → **Add to Home Screen**.
- **Android (Chrome):** menu ⋮ → **Install app** (or **Add to Home screen**).

After the first visit it works offline.

## Where characters are saved
Characters are saved on the device you use, inside that browser or installed app, and stay after you close it. They don't sync between devices. Use **Save / Load → Download** to keep a backup file or move a character to another device, and **Upload** to bring it back.

## Updating the site
Edit `src/template.html` or the files in `src/data/`, then:

```
cd src
python3 build.py       # builds src/index.html (single-file sheet)
python3 build_pwa.py   # writes index.html, sw.js, manifest and icons to the repo root
```

Commit and push; GitHub Pages republishes automatically, and installed copies pick up the new version the next time they're opened online. `build_pwa.py` needs Pillow (`pip install pillow`).

Game data © Paizo Inc., sourced from Archives of Nethys under the ORC license. This is an unofficial fan tool.

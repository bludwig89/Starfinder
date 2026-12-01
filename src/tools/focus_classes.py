"""Which class each Player Core focus spell belongs to → src/data/focuscls.json ({spell name: class}).

The Spells tab offers only your own class's focus spells (plus those of archetypes you have). Foundry keeps focus
spells in packs/sf2e/spells/focus/<class>/. Books imported later carry the class on the spell itself (cl).

    python3 src/tools/focus_classes.py /tmp/pf2e/packs
"""
import sys, json, glob, pathlib
PACKS = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else '/tmp/pf2e/packs')
D = pathlib.Path(__file__).resolve().parent.parent / 'data'
have = {l.split('|')[0] for f in ('spells1.txt', 'spells2.txt') for l in open(D / f, encoding='utf-8') if '|F|' in l}
out = {}
for f in glob.glob(str(PACKS / 'sf2e' / 'spells' / 'focus' / '*' / '**' / '*.json'), recursive=True):
    j = json.load(open(f, encoding='utf-8'))
    n = next((h for h in have if h.lower() == j['name'].lower()), None)
    if n:
        out[n] = pathlib.Path(f).relative_to(PACKS / 'sf2e' / 'spells' / 'focus').parts[0].title()
json.dump(dict(sorted(out.items())), open(D / 'focuscls.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
print(len(out), 'of', len(have), 'focus spells; missing:', sorted(have - set(out)))

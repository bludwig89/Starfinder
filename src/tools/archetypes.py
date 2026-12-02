"""Archetypes → src/data/archetypes.json.

The Foundry sf2e "Archetypes" journal has a page per archetype that embeds its feats (dedication first) and may list
"Additional Feats" from other sources with the level they're taken at (e.g. Space Pirate: 4th Menacing Laughter).
  {Archetype: {"ded": "Space Pirate Dedication", "feats": [names, dedication first], "add": [[level, name], ...],
               "mc": "Envoy" for a multiclass archetype (else "")}}
Multiclass archetypes with no journal page yet (Mechanic, Technomancer) are read from the feat folders.
build.py keeps only archetypes whose dedication the sheet has data for.

Run:  python3 src/tools/archetypes.py /tmp/pf2e/packs
"""
import sys, json, re, html, glob, pathlib
PACKS = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else '/tmp/pf2e/packs')
OUT = pathlib.Path(__file__).resolve().parent.parent / 'data' / 'archetypes.json'
CLASSES = ['Envoy', 'Mystic', 'Operative', 'Solarian', 'Soldier', 'Witchwarper', 'Mechanic', 'Technomancer']


def main():
    ids = {}
    for f in glob.glob(str(PACKS / 'sf2e' / 'feats' / '**' / '*.json'), recursive=True):
        try:
            j = json.load(open(f, encoding='utf-8'))
        except Exception:
            continue
        if isinstance(j, dict) and j.get('_id'): ids[j['_id']] = j['name']
    jr = json.load(open(PACKS / 'sf2e' / 'journals' / 'archetypes.json', encoding='utf-8'))
    out = {}
    for p in jr['pages']:
        t = (p.get('text') or {}).get('content') or ''
        emb = [ids[m] for m in re.findall(r'@Embed\[Compendium\.sf2e\.feats\.Item\.([A-Za-z0-9]+)', t) if m in ids]
        ded = next((n for n in emb if n.endswith('Dedication')), None)
        if not ded: continue
        add = []
        m = re.search(r'Additional Feats:?(.*?)(@Embed|$)', html.unescape(re.sub(r'<[^>]+>', ' ', t)), re.S)
        if m:
            for lv, nm, _lab in re.findall(r'(\d+)(?:st|nd|rd|th)\s*@UUID\[[^\]]*?Item\.([^\]]+)\](?:\{([^}]*)\})?', m.group(1)):
                add.append([int(lv), nm])
            # links written with an id instead of a name
            add = [[lv, ids.get(nm, nm)] for lv, nm in add]
        feats = [ded] + [n for n in emb if n != ded]
        out[p['name']] = {'ded': ded, 'feats': list(dict.fromkeys(feats)), 'add': add, 'mc': p['name'] if p['name'] in CLASSES else ''}
    # multiclass archetypes the journal doesn't have a page for yet (Tech Core's Mechanic and Technomancer): from the feat folders
    for d in sorted(glob.glob(str(PACKS / 'sf2e' / 'feats' / 'archetype' / 'multiclass-archetypes' / '*-archetype'))):
        cl = pathlib.Path(d).name.replace('-archetype', '').title()
        if cl in out: continue
        fs = []
        for f in glob.glob(d + '/*.json'):
            j = json.load(open(f, encoding='utf-8'))
            fs.append((j['system']['level']['value'], j['name']))
        fs.sort()
        ded = next(n for _, n in fs if n.endswith('Dedication'))
        out[cl] = {'ded': ded, 'feats': [ded] + [n for _, n in fs if n != ded], 'add': [], 'mc': cl if cl in CLASSES else ''}
    # other archetypes with no journal page yet (Tech Core: Augmented, Grenadier, Junkomancer, Nanocyte, Pharmacologist, Shield Ace, Vehicle Pilot)
    have = {v['ded'] for v in out.values()}
    for d in sorted(glob.glob(str(PACKS / 'sf2e' / 'feats' / 'archetype' / '*'))):
        if d.endswith('multiclass-archetypes'): continue
        fs = []
        for f in glob.glob(d + '/**/*.json', recursive=True):
            j = json.load(open(f, encoding='utf-8'))
            fs.append((j['system']['level']['value'], j['name']))
        ded = next((n for _, n in sorted(fs) if n.endswith(' Dedication')), None)
        if not ded or ded in have: continue
        fs.sort()
        out[ded[:-len(' Dedication')]] = {'ded': ded, 'feats': [ded] + [n for _, n in fs if n != ded], 'add': [], 'mc': ''}
    json.dump(out, open(OUT, 'w', encoding='utf-8'), ensure_ascii=False, indent=0, sort_keys=True)
    for k, v in out.items():
        print(f"{k}: {len(v['feats'])} feats, additional {v['add']}{' (multiclass)' if v['mc'] else ''}")


if __name__ == '__main__':
    main()

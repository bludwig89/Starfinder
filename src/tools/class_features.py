"""Class features by level → src/data/classfeat.json.

{"Soldier": [{"l": 1, "n": "Walking Armory", "s": "short summary", "h": "full rules HTML"}, ...], ...}
Each class item in the Foundry sf2e packs lists its features with the level gained (system.items). The text
comes from the class-features pack, cleaned the same way as rules.json (tools/rules_text.py).
Only classes from the books given are written (default: Player Core).

Run:  python3 src/tools/class_features.py /tmp/pf2e/packs [PC TC ...]
"""
import sys, json, re, html, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import foundry_pub as fp
from rules_text import clean, plain

BOOKS = sys.argv[2:] or ['PC']
OUT = pathlib.Path(__file__).resolve().parent.parent / 'data' / 'classfeat.json'


def short(h, n=220):
    t = plain(h)
    m = re.match(r'(.{20,}?[.!?])(\s|$)', t)
    s = m.group(1) if m else t
    return s if len(s) <= n else s[:n].rsplit(' ', 1)[0] + '…'


def for_class(raw, cls):
    """Shared features hold one paragraph per class group ("<strong>Soldier, Technomancer</strong> …"),
    separated by <hr>. Keep only this class's part, without the label."""
    parts = re.split(r'<hr\s*/?>', raw)
    lab = re.compile(r'^\s*<p>\s*<strong>([^<]+)</strong>\s*')
    if len(parts) < 2 or not all(lab.match(x) for x in parts):
        return raw
    for x in parts:
        names = [s.strip().lower() for s in lab.match(x).group(1).split(',')]
        if cls.lower() in names:
            return lab.sub('<p>', x, count=1)
    return raw


def main():
    feats = {}
    for j in fp.entries('class-features'):
        feats.setdefault(j['name'], []).append(j)
    out = {}
    for code in BOOKS:
        for cl in fp.entries('classes', code):
            name, rows = cl['name'], []
            for it in cl['system']['items'].values():
                cands = feats.get(it['name'], [])
                # prefer the feature that belongs to this class (same trait), else the shared one
                pick = next((f for f in cands if name.lower() in (f['system'].get('traits') or {}).get('value', [])), cands[0] if cands else None)
                h = clean(for_class(pick['system']['description']['value'], name)) if pick else ''
                rows.append({'l': it['level'], 'n': it['name'], 's': short(h) if h else '', 'h': h})
            rows.sort(key=lambda r: (r['l'], r['n']))
            out[name] = rows
            print(name, len(rows), 'features', sum(1 for r in rows if not r['h']), 'without text')
    json.dump(out, open(OUT, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    print('wrote', OUT, OUT.stat().st_size, 'bytes')


if __name__ == '__main__':
    main()

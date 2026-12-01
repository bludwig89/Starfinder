"""Standardized ancestry feats (Galactic Ancestries) → src/data/stdfeats.json.

Galactic Ancestries gives every ancestry a "Standardized Ancestry Feats" entry: which universal ancestry feats it can take
(Ancestral Skills, Ancestral Unarmed Attack, Flight Specialist, …, plus some named feats like Unconventional Weaponry)
and that ancestry's options for each. The Foundry sf2e journal "Ancestries" has these tables; this tool parses them into
  {Ancestry: {Feat: {"t": option text, "only": restriction text?, ...parsed fields}}}
Parsed fields: sk (Ancestral Skills), atk (Ancestral Unarmed Attack: [{n, dmg, tr, grp, range}]), w (Ancestral Weapon
Familiarity: weapon names, or "any <group/name>"), res (Ancestral Resistance types), ft (Swimming/Climbing/Burrowing/
Flight Specialist feet), tr + sp (Ancestral Cantrip: tradition and cantrips, or sp "any"), magic (Ancestral Magic:
[{tr, ranks: {rank: [spells]}}]).

Run:  python3 src/tools/std_feats.py /tmp/pf2e/packs
"""
import sys, json, re, html, pathlib
PACKS = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else '/tmp/pf2e/packs')
OUT = pathlib.Path(__file__).resolve().parent.parent / 'data' / 'stdfeats.json'
DTC = {'bludgeoning': 'B', 'piercing': 'P', 'slashing': 'S', 'acid': 'A', 'cold': 'C', 'electricity': 'E', 'fire': 'F', 'sonic': 'So', 'mental': 'M', 'void': 'V'}
TRAD = {'arcane': 'A', 'divine': 'D', 'occult': 'O', 'primal': 'P'}


def cap(s):
    return ' '.join(w[:1].upper() + w[1:] for w in s.split(' '))


def parse(feat, txt):
    t = re.sub(r'\s*\|\s*', ' ', txt).strip()
    t = re.sub(r'^\(|\)$', '', t).strip()
    o = {'t': t}
    only = re.search(r';\s*([^;]*\bonly)\s*$', t) or re.search(r'^([^;]*\bonly)$', t)
    if only: o['only'] = only.group(1).strip()
    body = t[:only.start()].strip(' ;') if only and only.start() > 0 else ('' if only else t)
    if feat == 'Ancestral Skills':
        o['sk'] = [s.strip() for s in body.split(',') if s.strip()]
    elif feat == 'Ancestral Unarmed Attack':
        atk = []
        for part in re.split(r';\s*or\s+|\s+or\s+(?=[a-z][a-z ]*, \d)', body):
            m = re.match(r'([a-z][a-z \-]*),\s*(\d+d\d+)\s+([a-z]+)\s*\[([^\]]*)\],?\s*([a-z]+) weapons? group', part.strip())
            if not m: continue
            trs = [x.strip() for x in m.group(4).split(',')]
            rng = next((re.search(r'\d+', x).group(0) for x in trs if 'range' in x), '')
            trs = [cap(x) for x in trs if 'range' not in x]
            atk.append({'n': cap(m.group(1)), 'dmg': f"{m.group(2)} {DTC.get(m.group(3), m.group(3))}", 'tr': ', '.join(trs), 'grp': cap(m.group(5)), 'range': rng})
        o['atk'] = atk
    elif feat == 'Ancestral Weapon Familiarity':
        o['w'] = [x.strip() for x in re.split(r',|\bor\b', body) if x.strip()]
    elif feat == 'Ancestral Resistance':
        o['res'] = [x.strip() for x in re.split(r',|\bor\b', body) if x.strip()]
    elif feat.endswith('Specialist'):
        m = re.search(r'(\d+)\s*feet', body)
        if m: o['ft'] = int(m.group(1))
    elif feat == 'Ancestral Cantrip':
        m = re.match(r'(arcane|divine|occult|primal);\s*(.*)$', body)
        if m:
            o['tr'] = TRAD[m.group(1)]
            o['sp'] = 'any' if m.group(2).startswith('any') else [cap(x.strip()) for x in m.group(2).split(',') if x.strip()]
    elif feat == 'Ancestral Magic':
        m = re.match(r'(arcane|divine|occult|primal);\s*(.*)$', body)
        if m:
            ranks = {}
            for rm in re.finditer(r'(\d+)(?:st|nd|rd|th)\s+([^;]*?)(?=;?\s*\d+(?:st|nd|rd|th)\s|$)', m.group(2)):
                ranks[int(rm.group(1))] = [cap(re.sub(r'\s*\*|\s*\[[^\]]*\]', '', x).strip()) for x in rm.group(2).strip(' ;').split(',') if x.strip()]
            o['magic'] = [{'tr': TRAD[m.group(1)], 'ranks': ranks}]
    return o


def main():
    j = json.load(open(PACKS / 'sf2e' / 'journals' / 'ancestries.json', encoding='utf-8'))
    out = {}
    for p in j['pages']:
        t = (p.get('text') or {}).get('content') or ''
        i = t.find('Standardized Ancestry Feats')
        if i < 0 or p['name'] == 'Standardized Ancestry Feats': continue
        s = html.unescape(re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' | ', t[i:])))
        ent = {}
        # (the source sometimes closes the bracket early, e.g. Novian's "…group); or solar flare, …group)", so take a trailing "; or …)" too)
        for m in re.finditer(r'@UUID\[Compendium\.sf2e\.feats\.Item\.([^\]]+)\]\s*(\*?)\s*(\((?:[^()]|\([^()]*\))*\)(?:;\s*or\s[^()@|]*\))?)?', s):
            f, star, opt = m.group(1), m.group(2), m.group(3) or ''
            o = parse(f, opt)
            if star: o['only'] = o.get('only') or 'some heritages only — see your ancestry entry'
            if f in ent and 'magic' in o and 'magic' in ent[f]:
                ent[f]['magic'] += o['magic']; ent[f]['t'] += ' / ' + o['t']
            else:
                ent[f] = o
        out[p['name']] = ent
    json.dump(out, open(OUT, 'w', encoding='utf-8'), ensure_ascii=False, indent=0, sort_keys=True)
    print(len(out), 'ancestries;', sum(len(v) for v in out.values()), 'entries')


if __name__ == '__main__':
    main()

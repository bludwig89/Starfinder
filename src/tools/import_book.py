"""Import one book's ancestry-side content from the Foundry VTT sf2e packs → src/data/books/<CODE>.json.

    python3 src/tools/import_book.py /tmp/pf2e/packs GA      (Galactic Ancestries)
    python3 src/tools/import_book.py /tmp/pf2e/packs GG      (Galaxy Guide)
    python3 src/tools/import_book.py /tmp/pf2e/packs TC classes,spells   (Tech Core, Phase 3 parts only)

Writes {"src", "anc", "he", "bg", "ft", "acts", "langs", "rules", "fx", "skipped"}:
  anc   new ancestries: {name: {hp, size, speed, boosts, flaw, lang, langX, vision, src}}
        boosts use the sheet's form: 'Con' fixed, 'Free' any, 'Int/Wis' one of those
  he    heritages: {anc (lower-case ancestry name or 'versatile'), n, sum, src, tr (versatile heritage trait)}
  bg    backgrounds: {n, boosts, skill, lore, feat, src}
  ft    feats: {n, l, tr, act, pre, sum, src}  — same fields as data/feats*.txt
  acts  ancestry actions for the "Add from List" picker (same fields as data/actions.json)
  langs languages new ancestries speak that the sheet doesn't list yet
  rules full rules text (Details popups): {f, h, b, a} name → HTML (see tools/rules_text.py)
  fx    effects translated from Foundry rule elements: {anc: {}, he: {}, ft: {}} name → effect spec
        (keys the sheet's itemFx() understands: afly swim climb burrow land sense res size hp train langs strike sit act note;
         res values may be formulas in L, e.g. "max(1,floor(L/2))")
  sp    spells: same fields as data/spells*.txt + spellx.json (focus spells carry cl, the class they belong to)
  skipped  names left out because Player Core (or an earlier book) already has an entry with that name
Hand corrections live in data/books/fixes.json and are applied by build.py, so re-running this tool never loses them.
"""
import sys, json, re, pathlib, collections
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import foundry_pub as fp
from rules_text import clean, plain, options

CODE = sys.argv[2]
# which parts to import: origins (ancestries, heritages, backgrounds, ancestry/general/skill feats and ancestry actions),
# classes (class feats, multiclass archetype feats, class actions, subclass texts), spells. Default: all of them.
PARTS = set((sys.argv[3] if len(sys.argv) > 3 else 'origins,classes,spells').split(','))
CLASSES = ['envoy', 'mystic', 'operative', 'solarian', 'soldier', 'witchwarper', 'mechanic', 'technomancer']
ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / 'data' / 'books' / f'{CODE}.json'
ATTR = {'str': 'Str', 'dex': 'Dex', 'con': 'Con', 'int': 'Int', 'wis': 'Wis', 'cha': 'Cha'}
SIZE = {'tiny': 'Tiny', 'sm': 'Small', 'small': 'Small', 'med': 'Medium', 'medium': 'Medium', 'lg': 'Large', 'large': 'Large', 'huge': 'Huge'}
SKILLS = ['acrobatics', 'arcana', 'athletics', 'computers', 'crafting', 'deception', 'diplomacy', 'intimidation', 'medicine',
          'nature', 'occultism', 'performance', 'piloting', 'religion', 'society', 'stealth', 'survival', 'thievery']
DTC = {'bludgeoning': 'B', 'piercing': 'P', 'slashing': 'S', 'acid': 'A', 'cold': 'C', 'electricity': 'E', 'fire': 'F', 'sonic': 'So', 'mental': 'M', 'void': 'V'}
LANGFIX = {'gfolian': "G'folian", 'sarcesian-signed': 'Sarcesian (signed)'}

# names the sheet already has (Player Core data files + earlier imported books)
def have():
    d = ROOT / 'data'
    ft = {l.split('|')[0] for f in ('feats1.txt', 'feats2.txt') for l in open(d / f, encoding='utf-8') if '|' in l}
    he, bg, cur = set(), set(), None
    for l in open(d / 'origins.txt', encoding='utf-8'):
        l = l.rstrip('\n')
        if l in ('B', 'H'): cur = l; continue
        if '|' not in l: continue
        p = l.split('|')
        (bg.add(p[0]) if cur == 'B' else he.add(p[1]))
    acts = {a['n'] for a in json.load(open(d / 'actions.json', encoding='utf-8'))}
    anc = {'Android', 'Barathu', 'Human', 'Kasatha', 'Lashunta', 'Pahtra', 'Shirren', 'Skittermander', 'Vesk', 'Ysoki'}
    for f in sorted((d / 'books').glob('*.json')):
        if f.stem in (CODE, 'fixes'): continue
        b = json.load(open(f, encoding='utf-8'))
        anc |= set(b['anc']); he |= {x['n'] for x in b['he']}; bg |= {x['n'] for x in b['bg']}
        ft |= {x['n'] for x in b['ft']}; acts |= {x['n'] for x in b['acts']}
    return dict(anc=anc, he=he, bg=bg, ft=ft, acts=acts)


HAVE = have()
# ancestry trait slug → ancestry name, across every book
ANCSLUG = {}
for j in fp.entries('ancestries'):
    ANCSLUG[(j['system'].get('slug') or re.sub(r'[^a-z0-9]+', '-', j['name'].lower()).strip('-'))] = j['name']
    for t in j['system']['traits']['value']:
        if re.sub(r'[^a-z]', '', t) == re.sub(r'[^a-z]', '', j['name'].lower()):
            ANCSLUG[t] = j['name']
FEATURES = {j['name']: j for j in fp.entries('ancestry-features')}
# extra movement printed in each ancestry's journal entry ("Speed 20 Feet (Hover). Fly 20 Feet"); Foundry's ancestry item has only the land Speed
JSPEED = {}
try:
    for _p in json.load(open(fp.PACKS / 'sf2e' / 'journals' / 'ancestries.json', encoding='utf-8'))['pages']:
        _t = re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', (_p.get('text') or {}).get('content') or ''))
        _m = re.search(r'Speed (\d+) Feet([^A]{0,80})Attribute', _t)
        if _m:
            JSPEED[_p['name']] = {'hover': 'Hover' in _m.group(2), **{k.lower(): int(v) for k, v in re.findall(r'(Fly|Swim|Climb|Burrow) (\d+) Feet', _m.group(2))}}
except FileNotFoundError:
    pass


def title(s):
    return ' '.join(w[:1].upper() + w[1:] for w in re.split(r'[-\s]+', str(s)) if w)


def trait_name(t):
    if t in ANCSLUG: return ANCSLUG[t]
    return title(t)


def short(h, n=200):
    # summary from the body, not the Trigger / Frequency / Requirements header lines
    h = re.sub(r'<p>\s*<strong>(Trigger|Frequency|Requirements?|Cost|Prerequisites?|Access)</strong>.*?</p>\s*(<hr>)?', '', h)
    t = plain(h)
    m = re.match(r'(.{20,}?[.!?])(\s|$)', t)
    s = m.group(1) if m else t
    return s if len(s) <= n else s[:n].rsplit(' ', 1)[0] + '…'


def longish(h, n=420):
    import html as H
    h = re.sub(r'<strong>Effect</strong>\s*', '', h)
    h = re.sub(r'<strong>(Frequency|Trigger|Requirements?|Cost)</strong>\s*(.*?)</p>', r'\1: \2. ', h)
    t = H.unescape(re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', h))).replace('..', '.').strip()
    if len(t) <= n: return t
    cut = t[:n]
    m = re.match(r'(?s)(.*[.!?])\s', cut)
    return m.group(1) if m and len(m.group(1)) > 120 else cut.rsplit(' ', 1)[0] + '…'


def act_code(s):
    t = (s.get('actionType') or {}).get('value')
    n = (s.get('actions') or {}).get('value')
    return {'action': str(n or 1), 'reaction': 'R', 'free': 'F'}.get(t, '')


def formula(v):
    if isinstance(v, (int, float)): return v
    v = str(v).replace('@actor.level', 'L').replace('@actor.system.details.level.value', 'L')
    return v if re.fullmatch(r'[0-9L+\-*/(),.\sa-z]*', v) else None


def strike_of(r, owner):
    lab = str(r.get('label') or '')
    nm = lab.rsplit('.', 1)[-1] if lab.startswith(('PF2E.', 'SF2E.')) else lab
    nm = re.sub(r'(?<=[a-z])(?=[A-Z])', ' ', nm)
    if not nm or nm in ('Label', 'Note', 'Name', 'Strike'): nm = owner['name']
    nm = re.sub(r'\s+Strike$', '', nm)
    nm = nm[:1].upper() + nm[1:]
    dm = ((r.get('damage') or {}).get('base') or {})
    dt = dm.get('damageType', '')
    tr = [trait_name(t) for t in r.get('traits', [])]
    rng = r.get('range')
    return {'n': nm, 'rng': 'R' if rng else 'M', 'cat': 'U' if r.get('category') == 'unarmed' else 'S', 'grp': title(r.get('group') or 'brawling'),
            'tr': ', '.join(sorted(set(tr + ['Unarmed'])) if r.get('category') == 'unarmed' else sorted(tr)),
            'dmg': f"{dm.get('dice', 1)}{dm.get('die', 'd4')} {DTC.get(dt, dt)}", 'hands': '', 'range': str((rng.get('increment') or rng.get('max') or '') if isinstance(rng, dict) else (rng or '')), 'bulk': ''}


SENSEN = {'darkvision': 'Darkvision', 'low-light-vision': 'Low-light vision', 'greater-darkvision': 'Greater darkvision'}


def sense_of(r, flags=None):
    if isinstance(r.get('range'), str) and r['range'].startswith('@actor.flags.'):
        r = dict(r, range=(flags or {}).get(r['range'][len('@actor.'):]))
    s = r.get('selector', '')
    if s in SENSEN: return SENSEN[s]
    t = title(s)
    if r.get('acuity'): t = f"{r['acuity'].capitalize()} {t.lower()}"
    if r.get('range'): t += f" {r['range']} ft"
    return t


def fx_of(item, depth=0):
    """Translate an item's rule elements into the sheet's effect spec. Returns (spec, fully_modeled)."""
    o = collections.defaultdict(list)
    full = True
    flags = {x['path']: x['value'] for x in item['system'].get('rules', []) if x.get('key') == 'ActiveEffectLike' and str(x.get('path', '')).startswith('flags.') and isinstance(x.get('value'), int)}
    for r in item['system'].get('rules', []):
        k, pred = r.get('key'), r.get('predicate')
        if k in ('TokenLight', 'RollOption', 'ItemAlteration', 'Note', 'EphemeralEffect', 'TokenEffectIcon'):
            continue
        if pred and k not in ('FlatModifier',):
            full = False; continue
        if k == 'BaseSpeed':
            sel = re.sub(r'-?speed$', '', r.get('selector', '')).replace('land-', 'land') or 'land'
            v = r.get('value')
            v = 'land' if isinstance(v, str) and 'speeds.land' in v else v
            if not isinstance(v, int) and v != 'land': full = False; continue
            o[{'fly': 'afly', 'land': 'land'}.get(sel, sel)] = v
        elif k == 'Sense':
            o['sense'].append(sense_of(r, flags))
        elif k == 'Resistance':
            f = formula(r.get('value'))
            if f is None or '{' in str(r.get('type')): full = False; continue
            for t in (r.get('type') if isinstance(r.get('type'), list) else [r.get('type')]):
                o['res'].append([t, f])
        elif k == 'CreatureSize':
            if '{' in str(r.get('value')): full = False; continue   # a choice (e.g. SRO size), left to the text
            o['size'] = SIZE.get(str(r.get('value')).lower(), title(r.get('value')))
        elif k == 'ActiveEffectLike':
            p, v = r.get('path', ''), r.get('value')
            m = re.match(r'system\.skills\.([a-z]+)\.rank$', p)
            if p == 'system.attributes.ancestryhp': o['hp'] = v
            elif m and m.group(1) in SKILLS and v == 1: o['train'].append(title(m.group(1)))
            elif p == 'system.build.languages.max' and str(v).isdigit(): o['langs'] = int(v)
            elif p.startswith('flags.'): pass
            else: full = False
        elif k == 'Strike':
            if r.get('fist') or not r.get('damage'): full = False; continue
            o['strikes'].append(strike_of(r, item))
        elif k == 'FlatModifier':
            sels = r.get('selector') if isinstance(r.get('selector'), list) else [r.get('selector')]
            names = []
            for s in sels:
                if s in SKILLS or s == 'perception': names.append(title(s))
                elif s in ('fortitude', 'reflex', 'will'): names.append(title(s))
                elif s == 'saving-throw': names += ['Fortitude', 'Reflex', 'Will']
            if not names or not isinstance(r.get('value'), int) or r['value'] < 0: full = False; continue
            why = f"{r.get('type', 'circumstance')}, in some situations — see {item['name']}" if pred else f"{r.get('type', 'circumstance')} — {item['name']}"
            for n in names: o['sit'].append([n, r['value'], why])
        elif k == 'GrantItem':
            u = r.get('uuid', '')
            nm = u.split('.Item.')[-1] if '.Item.' in u else ''
            if '.ancestry-features.' in u and nm in FEATURES and depth < 2:
                sub, f2 = fx_of(FEATURES[nm], depth + 1)
                for kk, vv in sub.items():
                    if isinstance(vv, list): o[kk] += vv
                    elif kk == 'note': o['notes'].append(vv)
                    else: o[kk] = vv
                if not f2: full = False
            elif '.feats.' in u and nm: o['notes'].append(f'Bonus feat: {nm}.')
            elif '.actions.' in u and nm: o['acts'].append(nm)
            elif '.conditions.' in u: pass
            else: full = False
        else:
            full = False
    txt = plain(clean(item['system']['description']['value']))
    for m in re.finditer(r"(?:^|[.!?] )You (?:become|are) trained in ((?:[A-Z][a-z]+(?:, | and |, and )?)+)", txt):
        for sname in re.split(r', and |, | and ', m.group(1)):
            if sname.lower() in SKILLS and sname not in o['train']: o['train'].append(sname)
    if not o['train']: o.pop('train', None)
    spec = {}
    for kk, vv in o.items():
        if kk == 'sense': spec['sense'] = vv[0] if len(vv) == 1 else '; '.join(vv)
        elif kk == 'strikes': spec['strikes'] = vv
        elif kk == 'train': spec['train'] = vv
        elif kk == 'notes': continue
        elif kk == 'acts': continue
        else: spec[kk] = vv
    notes = list(o.get('notes', []))
    for a in o.get('acts', []): spec.setdefault('acts', []).append(a)
    if notes: spec['note'] = ' '.join(notes)
    return spec, full


# base rank of every spell Foundry knows (Starfinder and Pathfinder packs), for innate spells whose rank isn't stated
SPELLRANK = {}
for _d in ('sf2e', 'pf2e'):
    import glob as _g
    for _f in _g.glob(str(fp.PACKS / _d / 'spells' / '**' / '*.json'), recursive=True):
        try:
            _j = json.load(open(_f, encoding='utf-8'))
            if isinstance(_j, dict) and 'system' in _j:
                SPELLRANK.setdefault(_j['name'].lower(), 'c' if 'cantrip' in _j['system']['traits']['value'] else _j['system']['level']['value'])
        except Exception:
            pass
TRAD = {'arcane': 'A', 'divine': 'D', 'occult': 'O', 'primal': 'P'}
USES = [('at will', 0), ('four times per day', 4), ('three times per day', 3), ('twice per day', 2), ('twice a day', 2), ('once per day', 1), ('once a day', 1),
        ('once per hour', 1), ('once every 10 minutes', 1)]


def innate_of(item):
    """Innate spells an item grants, parsed from its text: [{n|p, r ('c' = cantrip, heightened to half level), tr, d (uses/day, 0 = at will), note}]."""
    raw = item['system']['description']['value']
    raw = re.sub(r'@UUID\[[^\]]*?\.spells[^\]]*?\.Item\.([^\]]+)\](?:\{([^}]*)\})?', lambda m: '⟨' + (m.group(1)) + '⟩', raw)
    raw = re.sub(r'@UUID\[[^\]]*\]\{([^}]*)\}', r'\1', raw)
    paras = [re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', p_)) for p_ in re.split(r'</p>|<li>|<hr', raw)]
    every = list(dict.fromkeys(re.findall(r'⟨([^⟩]+)⟩', ' '.join(paras))))
    out = []
    for para in paras:
        lo = para.lower()
        if not re.search(r'innate (spell|cantrip)', lo) or not re.search(r'\b(cast|gain)', lo): continue
        if re.search(r'^\s*(whenever|if your class|when a creature|if the next action)', lo): continue
        names = list(dict.fromkeys(re.findall(r'⟨([^⟩]+)⟩', para)))
        if not names and 'each of these' in lo: names = every
        tr = next((v for k, v in TRAD.items() if re.search(k + r'(?= innate)', lo)), '') or next((v for k, v in TRAD.items() if k in lo), '')
        d, note = 1, ''
        for k, v in USES:
            if k in lo:
                d = v
                if 'hour' in k or 'minutes' in k: note = 'Usable ' + k + ' (the sheet tracks it as once per day).'
                break
        halfl = bool(re.search(r'(heightened to|rank equal to) half your level', lo))
        cant = 'cantrip' in lo and not re.search(r'\d+(?:st|nd|rd|th)-rank', lo)

        def rank_for(n):
            if halfl: return 'c' if cant else 'h'
            i = para.find('⟨' + n + '⟩')
            m = re.search(r'(\d+)(?:st|nd|rd|th)-rank', para[i:].lower()) if i >= 0 else None
            if m: return int(m.group(1))
            if cant: return 'c'
            return SPELLRANK.get(n.lower(), 'c')
        if cant: d = 0
        if len(names) > 1 and re.search(r'\b(choose|either)\b', lo):
            r0 = rank_for(names[0])
            out.append(dict(opts=names, r=r0, tr=tr, d=d, note=(note + ' ' if note else '') + 'Choose one — see ' + item['name'] + '.'))
        elif names:
            for n in names: out.append(dict(n=n, r=rank_for(n), tr=tr, d=d, **({'note': note} if note else {})))
        elif re.search(r'(this|that|one|the chosen|chosen) (cantrip|spell)', lo):
            rk = re.search(r'(\d+)(?:st|nd|rd|th)-rank', lo)
            r = 'c' if cant else 'h' if halfl else int(rk.group(1)) if rk else 'c'
            out.append(dict(p='c' if cant else (r if isinstance(r, int) else 'any'), r=r, tr=tr, d=d, note=(note + ' ' if note else '') + 'Choose the spell — see ' + item['name'] + '.'))
    return out


def subclasses(out):
    """Subclass option texts (exocortexes, programming languages…) → rules 'c', shown in the Build tab's Details."""
    for j in fp.entries('class-features', CODE):
        tags = (j['system'].get('traits') or {}).get('otherTags') or []
        if any(t.endswith('-exocortex') or t.endswith('-programming-language') for t in tags) or j['name'] in ('Drone', 'Mine', 'Turret'):
            h = clean(j['system']['description']['value'])
            out['rules'].setdefault('c', {})[j['name']] = h
            if any(t.endswith('-programming-language') for t in tags):
                # spell cache by rank, magic hacks, spellshape, and the named blocks (firmware, overclock boost/pulse, jailbreaks)
                t = plain(h)
                pl = dict(cache={m[0]: m[1].strip() for m in re.findall(r'(\d)(?:st|nd|rd|th): ([^:]+?)(?= \d(?:st|nd|rd|th):| Magic Hacks)', t)},
                          hacks=[x.strip() for x in re.findall(r'(?:initial|advanced|greater) ?: (.+?)(?= advanced| greater| Spellshape)', t)],
                          shape=(re.search(r'Spellshape (.+?) Firmware', t) or [None, ''])[1].strip(), blocks={})
                for m in re.finditer(r'<p><strong>((?:(?!</strong>).)+)</strong>(.*?)</p>', h):
                    k = re.sub(r'\s+\)', ')', re.sub(r'\(\s+', '(', plain(m.group(1))))
                    if k in ('Spell Cache', 'Magic Hacks', 'Spellshape') or k.endswith(':') or k in ('initial', 'advanced', 'greater'): continue
                    pl['blocks'][k] = plain(m.group(2))
                out.setdefault('plang', {})[j['name']] = pl


TRADL = {'arcane': 'A', 'divine': 'D', 'occult': 'O', 'primal': 'P'}


def spell_rec(j):
    s = j['system']
    tv = s['traits']['value']
    t = 'F' if 'focus' in tv else 'C' if 'cantrip' in tv else 'S'
    tm = str((s.get('time') or {}).get('value') or '')
    act = {'reaction': 'R', 'free': 'F'}.get(tm, re.sub(r'^(\d) to (\d)$', r'\1-\2', tm))
    rg = str((s.get('range') or {}).get('value') or '')
    rng = re.sub(r'^(\d+) feet$', r'\1', rg)
    ar = s.get('area') or {}
    area = f"{ar['value']}-foot {ar['type']}" if ar.get('value') and ar.get('type') else ''
    dfn = (s.get('defense') or {}) or {}
    sv = (dfn.get('save') or {})
    dd = sv.get('statistic') or ('ac' if 'attack' in tv else '')
    bs = bool(sv.get('basic'))
    df = {'ac': 'AC', '': ''}.get(dd, ('basic ' if bs else '') + dd.title())
    dm = []
    keys = list((s.get('damage') or {}).keys())
    for k in keys:
        d = s['damage'][k]
        kinds = d.get('kinds') or ['damage']
        h = 2 if ('healing' in kinds and 'damage' in kinds) else 1 if 'healing' in kinds else 0
        dm.append(dict(f=d['formula'], h=h, t=d.get('type') or 'untyped'))
    hg = None
    he = s.get('heightening') or {}
    if he.get('type') == 'interval' and he.get('damage'):
        hg = dict(add=[he['damage'].get(k, '0') for k in keys], iv=he.get('interval', 1))
    elif he.get('type') == 'fixed' and he.get('levels'):
        fx = {str(r): [((v.get('damage') or {}).get(k) or {}).get('formula', s['damage'][k]['formula']) if isinstance((v.get('damage') or {}).get(k), dict) else s['damage'][k]['formula'] for k in keys]
              for r, v in he['levels'].items() if v.get('damage')}
        hg = dict(fx=fx) if fx else None
    h = clean(s['description']['value'])
    du = (s.get('duration') or {})
    rec = dict(n=j['name'], t=t, r=s['level']['value'], trad=''.join(TRADL[x] for x in s['traits'].get('traditions', []) if x in TRADL),
               act=act, range=rng, area=area, df=df, sum=short(h, 90), src=CODE,
               tg=(s.get('target') or {}).get('value') or '', ar=area, rg=rg, tm=tm, co=(s.get('cost') or {}).get('value') or '',
               du=du.get('value') or '', su=bool(du.get('sustained')), dm=dm, hg=hg, dd=dd, bs=bs, ld=longish(h, 500))
    if t == 'F':
        m = re.search(r'spells/focus/([a-z-]+)/', j['_file'])
        if m: rec['cl'] = title(m.group(1))
        sub = re.search(r'spells/focus/[a-z-]+/([a-z+-]+)/', j['_file'])
        if sub: rec['sub'] = sub.group(1)
    return rec, h


def spells(out):
    d = ROOT / 'data'
    have = {l.split('|')[0] for f in ('spells1.txt', 'spells2.txt') for l in open(d / f, encoding='utf-8') if '|' in l}
    out['sp'] = []
    for j in fp.entries('spells', CODE):
        if j['name'] in have: out['skipped'].append('spell ' + j['name']); continue
        rec, h = spell_rec(j)
        out['sp'].append(rec)
        out['rules'].setdefault('s', {})[j['name']] = h


def main():
    src = CODE
    out = dict(src=src, anc={}, he=[], bg=[], ft=[], acts=[], langs=[], rules=dict(f={}, h={}, b={}, a={}), fx=dict(anc={}, he={}, ft={}), skipped=[], innate={})
    known_lang = set()
    O = 'origins' in PARTS
    # ancestries
    for j in (fp.entries('ancestries', src) if O else []):
        n, s = j['name'], j['system']
        if n in HAVE['anc']: out['skipped'].append('ancestry ' + n); continue
        bo = []
        for b in s['boosts'].values():
            v = b.get('value') or []
            if not v: continue
            bo.append('Free' if len(v) == 6 else ATTR[v[0]] if len(v) == 1 else '/'.join(ATTR[x] for x in v))
        fl = [ATTR[x] for f in s['flaws'].values() for x in (f.get('value') or [])]
        langs = [LANGFIX.get(x, title(x)) for x in s['languages']['value']]
        out['langs'] += [x for x in langs if x != 'Common']
        vis = {'darkvision': 'Darkvision', 'low-light-vision': 'Low-light vision'}.get(s.get('vision'), '')
        out['anc'][n] = dict(hp=s['hp'], size=SIZE[s['size']], speed=s['speed'], boosts=bo, flaw=fl, lang=', '.join(sorted(langs)),
                             langX=(s.get('additionalLanguages') or {}).get('count', 0), vision=vis, src=src)
        # ancestry features → base effects
        spec, notes = {}, []
        for it in s.get('items', {}).values():
            f = FEATURES.get(it['name'])
            if it['name'] == 'Limited Telepathy':
                spec['sense'] = (spec.get('sense', '') + '; ' if spec.get('sense') else '') + 'Limited telepathy 30 ft'
                if f: out['rules']['h'][it['name']] = clean(f['system']['description']['value'])
                continue
            if not f: notes.append(it['name'] + '.'); continue
            sp, full = fx_of(f)
            for kk, vv in sp.items():
                if kk == 'note': notes.append(vv)
                elif isinstance(vv, list): spec.setdefault(kk, []).extend(vv)
                else: spec[kk] = vv
            if not full or not sp: notes.append(f"{it['name']}: {short(clean(f['system']['description']['value']), 160)}")
            out['rules']['h'][it['name']] = clean(f['system']['description']['value'])
        js = JSPEED.get(n, {})
        for k, kk in (('fly', 'afly'), ('swim', 'swim'), ('climb', 'climb'), ('burrow', 'burrow')):
            if js.get(k): spec[kk] = js[k]
        if js.get('hover'): notes.insert(0, 'Your land Speed is a hover Speed.')
        if notes: spec['note'] = ' '.join(notes)
        if 'sense' in spec and isinstance(spec['sense'], list): spec['sense'] = '; '.join(spec['sense'])
        out['fx']['anc'][n] = spec
    # heritages
    for j in (fp.entries('heritages', src) if O else []):
        n, s = j['name'], j['system']
        if n in HAVE['he']: out['skipped'].append('heritage ' + n); continue
        h = clean(s['description']['value'])
        a = s.get('ancestry')
        rec = dict(anc=a['name'].lower() if a else 'versatile', n=n, sum=short(h), src=src)
        if not a: rec['tr'] = ', '.join(trait_name(t) for t in s['traits']['value'])
        out['he'].append(rec)
        out['rules']['h'][n] = h
        inn = innate_of(j)
        if inn: out['innate'][n] = inn
        spec, full = fx_of(j)
        if not full or not spec: spec['note'] = ((spec.get('note', '') + ' ') if spec.get('note') else '') + short(h, 220)
        out['fx']['he'][n] = spec
    # backgrounds
    for j in (fp.entries('backgrounds', src) if O else []):
        n, s = j['name'], j['system']
        if n in HAVE['bg']: out['skipped'].append('background ' + n); continue
        b0 = [(b.get('value') or []) for b in s['boosts'].values()]
        fixed = next((v for v in b0 if 0 < len(v) < 6), [])
        ts = s.get('trainedSkills') or {}
        sk = [title(x) for x in ts.get('value', [])]
        lore = [re.sub(r'\s*Lore$', '', x) for x in ts.get('lore', [])]
        feats = [it['name'] for it in (s.get('items') or {}).values()]
        out['bg'].append(dict(n=n, boosts=[ATTR[x] for x in fixed], skill=', '.join(sk), lore=lore[0] if lore else '', feat=', '.join(feats), src=src))
        out['rules']['b'][n] = clean(s['description']['value'])
    # feats
    for j in fp.entries('feats', src):
        n, s = j['name'], j['system']
        tv = s['traits']['value']
        mc = re.search(r'multiclass-archetypes/([a-z]+)-archetype', j['_file'])
        part = 'classes' if (set(tv) & set(CLASSES) or mc) else 'origins'
        if part not in PARTS: continue
        if n in HAVE['ft']:
            out['skipped'].append('feat ' + n)
            add = [ANCSLUG[t] for t in tv if t in ANCSLUG]
            if add: out.setdefault('trAdd', {})[n] = add
            continue
        tr = [trait_name(t) for t in tv if t not in ('general', 'skill')]
        if 'general' in tv and 'skill' in tv: tr = ['GS'] + tr
        elif 'general' in tv: tr = ['General'] + tr
        elif 'skill' in tv: tr = ['Skill'] + tr
        if s.get('category') == 'class' and 'archetype' in tv and 'Archetype' not in tr: tr.append('Archetype')
        h = clean(s['description']['value'])
        pre = '; '.join(p['value'] for p in (s.get('prerequisites') or {}).get('value', []) if p.get('value'))
        out['ft'].append(dict(n=n, l=s['level']['value'], tr=', '.join(tr), act=act_code(s), pre=pre, sum=short(h), src=src))
        out['rules']['f'][n] = h
        inn = innate_of(j)
        if inn: out['innate'][n] = inn
        spec, full = fx_of(j)
        spec.pop('note', None)
        if any(k in spec for k in ('afly', 'swim', 'climb', 'burrow', 'land', 'sense', 'res', 'size', 'hp', 'train', 'strikes', 'langs')):
            out['fx']['ft'][n] = spec
    # ancestry actions
    for j in fp.entries('actions', src):
        n, s = j['name'], j['system']
        if n in HAVE['acts']: out['skipped'].append('action ' + n); continue
        folder = pathlib.Path(j['_file']).parent.name
        if '/class/' in j['_file'] and folder in CLASSES:
            if 'classes' not in PARTS: continue
            h = clean(s['description']['value'])
            out['acts'].append(dict(n=n, a=act_code(s), tr=', '.join(title(t) for t in s['traits']['value']), g='Class:' + title(folder), sk='',
                                    trig=plain(re.sub(r'(?s).*?<strong>Trigger</strong>(.*?)</p>.*', r'\1', h)) if '<strong>Trigger</strong>' in h else '',
                                    d=longish(h), src=src))
            out['rules']['a'][n] = h
            continue
        if not O: continue
        anc = next((ANCSLUG[t] for t in s['traits']['value'] if t in ANCSLUG), None) or (ANCSLUG.get(folder) if '/ancestry/' in j['_file'] else None)
        a = act_code(s)
        if not anc or not a: continue
        h = clean(s['description']['value'])
        out['acts'].append(dict(n=n, a=a, tr=', '.join(title(t) for t in s['traits']['value'] if t not in ANCSLUG), g='Ancestry:' + anc, sk='',
                                trig=plain(re.sub(r'(?s).*?<strong>Trigger</strong>(.*?)</p>.*', r'\1', h)) if '<strong>Trigger</strong>' in h else '',
                                d=longish(h), src=src))
        out['rules']['a'][n] = h
    if 'classes' in PARTS: subclasses(out)
    if 'spells' in PARTS: spells(out)
    # effect choices for the Use / Cast popup (same detection as rules.json "o")
    out['opts'] = {k: {n: o for n, h in out['rules'][k].items() for o in [options(h)] if o} for k in ('f', 'a')}
    out['langs'] = sorted(set(out['langs']))
    OUT.parent.mkdir(exist_ok=True)
    json.dump(out, open(OUT, 'w', encoding='utf-8'), ensure_ascii=False, indent=0, sort_keys=True)
    print(CODE, {k: len(v) for k, v in out.items() if isinstance(v, (list, dict))}, 'fx:', {k: len(v) for k, v in out['fx'].items()}, 'skipped:', len(out['skipped']))


if __name__ == '__main__':
    main()

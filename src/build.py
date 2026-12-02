import json, re, pathlib
D = pathlib.Path(__file__).parent / 'data'

def rows(path):
    return [l.rstrip('\n').split('|') for l in open(path, encoding='utf-8') if l.strip()]

# gear_core: W / A / S sections
W, A, S = [], [], []
cur = None
for l in open(D/'gear_core.txt', encoding='utf-8'):
    l = l.rstrip('\n')
    if l in ('W', 'A', 'S'):
        cur = l; continue
    if not l: continue
    p = l.split('|')
    if cur == 'W':
        n, rng, cat, grp, tr, dmg, hands, rg, rel, mag, exp, bulk, price, lvl = p
        W.append(dict(n=n, rng=rng, cat=cat, grp=grp, tr=tr, dmg=dmg, hands=hands, range=rg, reload=rel, mag=mag, exp=exp, bulk=bulk, price=price, lvl=lvl))
    elif cur == 'A':
        n, tr, cat, ac, dex, chk, spd, st, upg, price, lvl, bulk, grp = p
        A.append(dict(n=n, tr=tr, cat=cat, ac=int(ac or 0), dex=dex, chk=chk, spd=spd, str=st, upg=upg, price=price, lvl=lvl, bulk=bulk, grp=grp))
    elif cur == 'S':
        n, tr, bulk, ac, spd, hard, hp, price, lvl = p
        S.append(dict(n=n, tr=tr, bulk=bulk, ac=int(ac or 0), spd=spd, hard=hard, hp=hp, price=price, lvl=lvl))

G = [dict(n=p[0], cat=p[1], sub=p[2], tr=p[3], use=p[4], bulk=p[5], price=p[6], lvl=p[7], sum=p[8]) for p in rows(D/'gear.txt')]
SP = []
for f in ('spells1.txt', 'spells2.txt'):
    for p in rows(D/f):
        n, t, r, trad, act, rg, area, de, sm = p
        SP.append(dict(n=n, t=t, r=int(r), trad=trad, act=act, range=rg, area=area, df=de, sum=sm))
FT = []
for f in ('feats1.txt', 'feats2.txt'):
    for p in rows(D/f):
        n, l, tr, act, pre, sm = p
        FT.append(dict(n=n, l=int(l), tr=tr, act=act, pre=pre, sum=sm))

BG, HE = [], []
cur = None
for l in open(D/'origins.txt', encoding='utf-8'):
    l = l.rstrip('\n')
    if l in ('B', 'H'): cur = l; continue
    if not l: continue
    p = l.split('|')
    if cur == 'B':
        n, bo, sk, ft = p
        sks = [s.strip() for s in sk.split(',') if s.strip()]
        BG.append(dict(n=n, boosts=[b for b in bo.split(',') if b], skill=sks[0] if sks else '', lore=re.sub(r' Lore$','',sks[1]) if len(sks) > 1 else '', feat=ft))
    else:
        anc, n, sm = p
        HE.append(dict(anc=anc, n=n, sum=sm))

SX = json.load(open(D/'spellx.json', encoding='utf-8'))
for sp in SP:
    x = SX.get(sp['n'])
    if x: sp.update(tg=x['tg'], ar=x['ar'], rg=x['rg'], tm=x['tm'], co=x['co'], du=x['du'], su=x['su'], dm=x['dm'], hg=x['hg'], dd=x['dd'], bs=x['bs'], ld=x.get('ld',''))
FX = json.load(open(D/'featx.json', encoding='utf-8'))
for ft in FT:
    x = FX.get(ft['n'])
    if x: ft['rl'] = x
RULES = json.load(open(D/'rules.json', encoding='utf-8'))
# hand-checked spell fixes (missing damage data, damage-type choices, per-effect dice) — see data/spellfix.json
FIXS = json.load(open(D/'spellfix.json', encoding='utf-8'))
for sp in SP:
    fx = FIXS.get(sp['n'])
    if not fx: continue
    for k in ('dm', 'hg', 'dd', 'bs', 'ddt', 'table', 'pick'):
        if k in fx: sp[k] = fx[k]
    if 'o' in fx: RULES.setdefault('o', {}).setdefault('s', {})[sp['n']] = fx['o']
# ---- other books (data/books/<CODE>.json from tools/import_book.py; hand corrections in data/books/fixes.json) ----
ANCX, FXD, LANGX, INNX, PLANG = {}, {'anc': {}, 'he': {}, 'ft': {}}, [], {}, {}
# focus spells: the class each belongs to (tools/focus_classes.py; imported books carry cl on the spell)
for sp, cl in ((sp, json.load(open(D/'focuscls.json', encoding='utf-8')).get(sp['n'])) for sp in SP):
    if cl: sp['cl'] = cl
ACTS = json.load(open(D/'actions.json', encoding='utf-8'))
FIX = json.load(open(D/'books'/'fixes.json', encoding='utf-8'))
for bf in sorted((D/'books').glob('*.json')):
    if bf.stem == 'fixes': continue
    bk = json.load(open(bf, encoding='utf-8'))
    ANCX.update(bk['anc']); HE += bk['he']; BG += bk['bg']; FT += bk['ft']; ACTS += bk['acts']; SP += bk.get('sp', [])
    PLANG.update(bk.get('plang', {}))
    for k in ('f', 'h', 'b', 'a', 's', 'c'): RULES.setdefault(k, {}).update(bk['rules'].get(k, {}))
    for k, v in (bk.get('opts') or {}).items(): RULES.setdefault('o', {}).setdefault(k, {}).update(v)
    for k in FXD: FXD[k].update(bk['fx'][k])
    LANGX += [[l, bk['src']] for l in bk['langs']]
    INNX.update(bk.get('innate', {}))
    for n, add in (bk.get('trAdd') or {}).items():
        f = next((x for x in FT if x['n'] == n), None)
        if f: f['tr'] = ', '.join(dict.fromkeys(f['tr'].split(', ') + add))
for k, recs in (('he', HE), ('ft', FT), ('bg', BG)):
    for r in recs:
        if r['n'] in FIX.get(k, {}): r.update(FIX[k][r['n']])
for n, v in FIX.get('anc', {}).items():
    if n in ANCX: ANCX[n].update(v)
for k in FXD:
    for n, v in FIX['fx'].get(k, {}).items():
        if v is None: FXD[k].pop(n, None)
        else: FXD[k][n] = v
INNX.update(FIX.get('innate', {}))
seen = set(); LANGX = [x for x in LANGX if not (x[0] in seen or seen.add(x[0]))]
for ft in FT:
    if 'rl' not in ft and FX.get(ft['n']): ft['rl'] = FX[ft['n']]
# standardized ancestry feats (tools/std_feats.py); spell names matched to the sheet's spell list where they exist
STDF = json.load(open(D/'stdfeats.json', encoding='utf-8'))
_spl = {s['n'].lower(): s['n'] for s in SP}
for anc in STDF.values():
    for o in anc.values():
        if isinstance(o.get('sp'), list): o['sp'] = [_spl.get(x.lower(), x) for x in o['sp']]
        for m in o.get('magic', []):
            m['ranks'] = {r: [_spl.get(x.lower(), x) for x in v] for r, v in m['ranks'].items()}
for v in INNX.values():
    for e in v:
        if e.get('n'): e['n'] = _spl.get(e['n'].lower(), e['n'])
        if e.get('opts'): e['opts'] = [_spl.get(x.lower(), x) for x in e['opts']]
# archetypes (tools/archetypes.py): keep those whose dedication the sheet has; drop additional feats it doesn't have
_ftn = {f['n'] for f in FT}
ARCH = {k: dict(v, feats=[n for n in v['feats'] if n in _ftn], add=[x for x in v['add'] if x[1] in _ftn])
        for k, v in json.load(open(D/'archetypes.json', encoding='utf-8')).items() if v['ded'] in _ftn}
# book gear (tools/import_gear.py → data/gear/<CODE>.json): weapons, armor, shields, items, grade rows, item effects
GRADESD = json.load(open(D/'grades.json', encoding='utf-8'))
GX, CONSX = {}, {}
for f in sorted((D/'gear').glob('*.json')):
    gb = json.load(open(f, encoding='utf-8'))
    W += gb['W']; A += gb['A']; S += gb['S']; G += gb['G']
    for k in ('w', 'a', 's', 'g'): GRADESD[k].update({n: rows for n, rows in gb['grades'][k] if n not in GRADESD[k]})
    GX.update(gb['gx']); CONSX.update(gb['cons'])
data = dict(W=W, A=A, S=S, G=G, GX=GX, CONSX=CONSX, SP=SP, FT=FT, BG=BG, HE=HE, ANCX=ANCX, FXD=FXD, LANGX=LANGX, INNX=INNX, STDF=STDF, ARCH=ARCH, PLANG=PLANG, DESC=json.load(open(D/'desc.json', encoding='utf-8')), GRADES=GRADESD, ACTS=ACTS, RULES=RULES, CF=json.load(open(D/'classfeat.json', encoding='utf-8')))
js = json.dumps(data, ensure_ascii=False, separators=(',', ':')).replace('<', '\\u003c')
tpl = open(pathlib.Path(__file__).parent/'template.html', encoding='utf-8').read()
out = tpl.replace('/*__DATA__*/null', js)
open(pathlib.Path(__file__).parent/'index.html', 'w', encoding='utf-8').write(out)
print({k: len(v) for k, v in data.items()}, len(out))

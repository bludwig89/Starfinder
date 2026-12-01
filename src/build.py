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
data = dict(W=W, A=A, S=S, G=G, SP=SP, FT=FT, BG=BG, HE=HE, DESC=json.load(open(D/'desc.json', encoding='utf-8')), GRADES=json.load(open(D/'grades.json', encoding='utf-8')), ACTS=json.load(open(D/'actions.json', encoding='utf-8')), RULES=RULES, CF=json.load(open(D/'classfeat.json', encoding='utf-8')))
js = json.dumps(data, ensure_ascii=False, separators=(',', ':')).replace('<', '\\u003c')
tpl = open(pathlib.Path(__file__).parent/'template.html', encoding='utf-8').read()
out = tpl.replace('/*__DATA__*/null', js)
open(pathlib.Path(__file__).parent/'index.html', 'w', encoding='utf-8').write(out)
print({k: len(v) for k, v in data.items()}, len(out))

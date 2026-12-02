"""Import one book's equipment from the Foundry sf2e packs → src/data/gear/<CODE>.json (expansion Phase 5).

    python3 src/tools/import_gear.py /tmp/pf2e/packs TC

Output (merged by build.py, every record carries src):
  W, A, S   weapons / armor / shields in the same fields as gear_core.txt
  G         other items in the same fields as gear.txt (n, cat, sub, tr, use, bulk, price, lvl, sum) + desc
  grades    {w, a, s, g: [[name, rows]]} like data/grades.json
  gx        item effects the sheet can apply, per grade: {name: {k: 'w'|'a'|'g', fx: [effect per grade]}}
            k 'w'/'a' = weapon/armor upgrade (installable), 'g' = worn or implanted item
  cons      grenade data for the Use button: {name: {save, basic, dmgT}}

Grades: Foundry keeps one record per grade for most items ("Medpatch (Tactical)"); those become one row with grade rows.
Weapons, armor and most shields have one record at their lowest grade; the higher grades follow the standard
Player Core improvement tables (same offsets as the Player Core rows in grades.json), keeping the item's own level
and price premium. Upgrade slots come from each item's 'Upgrades: N' line, read as the commercial-grade count like Player Core's.
"""
import sys, re, json, pathlib, collections
sys.argv = sys.argv[:3]
import import_book as ib          # noqa: E402  (shares the text helpers, trait names and the Strike translator)
fp = ib.fp

PACKS, CODE = sys.argv[1], sys.argv[2]
ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / 'data' / 'gear' / f'{CODE}.json'

GRADES = ['Commercial', 'Tactical', 'Advanced', 'Superior', 'Elite', 'Ultimate', 'Paragon']
W_LVL, W_PRICE = [0, 2, 4, 10, 12, 16, 19], [0, 350, 1000, 10000, 20000, 100000, 400000]
W_DICE, W_SLOT, W_TRK = [1, 1, 2, 2, 3, 3, 4], [1, 1, 2, 2, 3, 3, 4], [0, 1, 1, 2, 2, 3, 3]
A_LVL, A_PRICE = [0, 5, 8, 11, 14, 18, 20], [None, 1600, 5000, 14000, 45000, 240000, 700000]
A_ADD, A_RES = [0, 1, 1, 2, 2, 3, 3], [0, 0, 1, 1, 2, 2, 3]
S_LVL, S_PRICE = [0, 5, 8, 11, 14, 18, 20], [0, 750, 3000, 9000, 25000, 80000, 320000]
S_HARD, S_HP = [0, 3, 3, 3, 5, 6, 7], [0, 46, 56, 68, 80, 100, 120]
DT = {'acid': 'A', 'bludgeoning': 'B', 'cold': 'C', 'electricity': 'E', 'fire': 'F', 'piercing': 'P', 'slashing': 'S', 'sonic': 'So',
      'mental': 'M', 'void': 'V', 'poison': 'Po', 'spirit': 'Sp', 'force': 'Fo', 'vitality': 'Vi'}
FOLDER = {'adventuring-gear': ('Adventuring Gear', ''), 'armor-upgrades': ('Upgrades', 'Armor Upgrades'), 'weapon-upgrades': ('Upgrades', 'Weapon Upgrades'),
          'grenades': ('Grenades', ''), 'magic-items': ('Magic Items', ''), 'medical-items': ('Medical Items', ''), 'consumables': ('Consumables', ''),
          'locks-security-systems': ('Locks and Security', ''), 'virtual-items': ('Virtual Items', ''), 'augmentations': ('Augmentations', '')}
SKILLS = set(ib.SKILLS)


def price_of(s):
    p = (s.get('price') or {}).get('value') or {}
    return int(p.get('sp', 0) or 0) + 10 * int(p.get('gp', 0) or 0) + int(p.get('cp', 0) or 0) // 10 if p else 0


def bulk_of(s):
    b = (s.get('bulk') or {}).get('value', 0)
    return 'L' if b == 0.1 else '' if not b else str(int(b))


def trait(t):
    """Foundry trait slug → the sheet's trait text (same style as gear_core.txt)."""
    m = re.match(r'^area-(burst|emanation|cone|line)(?:-(\d+))?$', t)
    if m: return f"Area ({m.group(1)}{' ' + m.group(2) + ' ft.' if m.group(2) else ''})"
    for pre, fmt in (('thrown', 'Thrown {} ft.'), ('volley', 'Volley {} ft.'), ('reach', 'Reach {} ft.')):
        m = re.match(rf'^{pre}-(\d+)$', t)
        if m: return fmt.format(m.group(1))
    m = re.match(r'^(deadly|fatal|two-hand|boost|fatal-aim|jousting)-(\S+)$', t)
    if m: return f"{ib.title(m.group(1))} {m.group(2)}"
    m = re.match(r'^(critical|professional)-(.+)$', t)
    if m: return f"{ib.title(m.group(1))} ({m.group(2).replace('-', ' ') if m.group(1) == 'critical' else ib.title(m.group(2))})"
    m = re.match(r'^versatile-(\w+)$', t)
    if m: return 'Versatile ' + m.group(1).upper()[:1] + m.group(1)[1:]
    m = re.match(r'^(blocking|deflecting|fortifying)-(.+)$', t)
    if m: return f"{ib.title(m.group(1))} ({m.group(2).replace('-', ' ')})"
    m = re.match(r'^hefty-(\d+)$', t)
    if m: return 'Hefty ' + m.group(1)
    m = re.match(r'^battlement-(\d+d\d+)-(\w+)(?:-(.+))?$', t)
    if m: return f"Battlement ({m.group(1)} {DT.get(m.group(2), m.group(2).upper())}{', ' + m.group(3).replace('-', ' ') if m.group(3) else ''})"
    if t.startswith('installed-'): return 'Installed (' + t[10:].replace('-', ' ') + ')'
    return {'free-hand': 'Free-hand', 'ranged-trip': 'Ranged Trip', 'ranged-injection': 'Ranged Injection'}.get(t, ib.trait_name(t))


def traits(s, drop=()):
    tv = [t for t in s['traits']['value'] if t not in drop]
    r = s['traits'].get('rarity')
    out = [trait(t) for t in tv]
    if r and r != 'common': out.append(r.title())
    return ', '.join(sorted(out))


def base_name(n):
    m = re.match(r'^(.*) \((' + '|'.join(GRADES) + r')\)$', n)
    if m: return m.group(1), m.group(2)
    m = re.match(r'^(.*) \(([^,()]+), (' + '|'.join(GRADES) + r')\)$', n)
    return (f"{m.group(1)} ({m.group(2)})", m.group(3)) if m else (n, None)


def enr(h):
    """Foundry enrichers → readable text."""
    h = re.sub(r'@UUID\[[^\]]*\]\{([^}]*)\}', r'\1', h)
    h = re.sub(r'@UUID\[[^\]]*\.([^.\]]+)\]', r'\1', h)
    h = re.sub(r'@Damage\[\(?([^\[\]]+?)\)?\[([^\]]+)\]\](\{[^}]*\})?', lambda m: f"{m.group(1)} {m.group(2).replace(',', ' ')}", h)
    h = re.sub(r'@Template\[(?:type:)?(\w+)\|distance:(\d+)[^\]]*\](\{([^}]*)\})?', lambda m: m.group(4) or f"{m.group(2)}-foot {m.group(1)}", h)
    h = re.sub(r'@Check\[(?:type:)?(\w+)[^\]]*\](\{([^}]*)\})?', lambda m: m.group(3) or ('basic ' if 'basic' in m.group(0) else '') + m.group(1).title() + ' save', h)
    h = re.sub(r'@\w+\[[^\]]*\](\{([^}]*)\})?', lambda m: m.group(2) or '', h)
    return h


def upgrades_listed(h):
    m = re.search(r'<strong>Upgrades:?</strong>\s*(\d+)', h)
    return int(m.group(1)) if m else None


def desc_of(h):
    """First paragraphs before the activation block, plain text."""
    h = enr(re.sub(r'<p><strong>Upgrades:?</strong>[^<]*</p>\s*(<hr\s*/?>)?', '', h))
    first = re.split(r'<hr\s*/?>', h)[0]
    first = re.sub(r'<p><strong>(Activate|Frequency|Trigger|Effect|Critical|Requirements)[^<]*</strong>.*?</p>', '', first, flags=re.S)
    return tidy(ib.plain(first).strip() or ib.plain(h)[:300])


def tidy(t):
    return re.sub(r'\(\s+', '(', re.sub(r'\s+([.,;:)])', r'\1', t))


def sentences(t):
    return [x.strip() for x in re.split(r'(?<=[.!?])\s+', t) if x.strip()]


def grade_text(h, base_h):
    """What a higher grade changes: its sentences that the lowest grade doesn't have."""
    b = set(sentences(ib.plain(enr(base_h))))
    return tidy(' '.join(x for x in sentences(ib.plain(enr(h))) if x not in b)[:400])


USES = {'once': 1, 'twice': 2, 'three times': 3, 'four times': 4}


def acts_of(h, name):
    """Activation blocks: Activate—Name ⟨glyph⟩ (traits) / Frequency / Trigger / Effect."""
    out = []
    for m in re.finditer(r'<strong>Activate(?:—|-|&mdash;)?\s*([^<]*)</strong>\s*(?:<span class="action-glyph">([^<]+)</span>)?(.*?)(?=<strong>Activate|<hr|$)', h, re.S):
        nm, glyph, body = m.group(1).strip(), (m.group(2) or '').strip(), m.group(3)
        a = {'1': '1', '2': '2', '3': '3', 'r': 'R', 'f': 'F', 'R': 'R', 'F': 'F'}.get(glyph, '')
        fq = re.search(r'<strong>Frequency</strong>\s*(.*?)</p>', body, re.S)
        fq = ib.plain(fq.group(1)) if fq else ''
        eff = re.search(r'<strong>Effect</strong>\s*(.*?)(?=<p><strong>|$)', body, re.S)
        eff = ib.plain(eff.group(1)) if eff else ib.plain(re.sub(r'<p><strong>(Frequency|Trigger|Requirements)</strong>.*?</p>', '', body, flags=re.S))
        trg = re.search(r'<strong>Trigger</strong>\s*(.*?)</p>', body, re.S)
        o = {'a': a, 't': ((nm + ' — ') if nm else '') + (('Trigger: ' + ib.plain(trg.group(1)) + '. ') if trg else '') + eff[:260]}
        if fq:
            o['f'] = fq
            u = re.match(r'(once|twice|three times|four times) per day', fq)
            if u: o['uses'] = USES[u.group(1)]
        if not o['t'].strip(' —'): continue
        out.append(o)
    return out


def fx_of(j):
    """Rule elements + activations → the sheet's item-effect object (sk, sit, res, sense, strikes, speeds, dmg, crit, acts)."""
    s, o = j['system'], {}
    up = (s.get('usage') or {}).get('value', '')
    for r in s.get('rules', []):
        k, pred = r.get('key'), r.get('predicate')
        if k == 'FlatModifier':
            sels = r.get('selector') if isinstance(r.get('selector'), list) else [r.get('selector')]
            v = r.get('value')
            if not isinstance(v, int) or v <= 0: continue
            for sel in sels:
                n = ib.title(sel) if sel in SKILLS or sel == 'perception' else None
                if sel in ('fortitude', 'reflex', 'will'): n = ib.title(sel)
                if not n: continue
                if r.get('type') == 'item' and not pred and n not in ('Fortitude', 'Reflex', 'Will'):
                    o.setdefault('sk', {})[n] = max(v, o.get('sk', {}).get(n, 0))
                else:
                    o.setdefault('sit', []).append([n, v, f"{r.get('type', 'circumstance')}{', in some situations' if pred else ''} — {j['name']}"])
        elif k == 'Resistance' and not pred:
            f = ib.formula(r.get('value'))
            if isinstance(f, int):
                for t in (r.get('type') if isinstance(r.get('type'), list) else [r.get('type')]):
                    if t and '{' not in str(t): o.setdefault('res', []).append([t, f])
        elif k == 'Sense' and not pred:
            o['sense'] = ib.sense_of(r)
        elif k == 'Strike' and r.get('damage') and not r.get('fist'):
            st = ib.strike_of(r, j)
            st['n'] = st['n'] if st['n'] != j['name'] else base_name(j['name'])[0]
            o.setdefault('strikes', []).append(st)
        elif k == 'BaseSpeed' and not pred and isinstance(r.get('value'), int):
            sel = re.sub(r'-?speed$', '', r.get('selector', ''))
            key = {'fly': 'afly', 'climb': 'climb', 'swim': 'swim', 'burrow': 'burrow'}.get(sel)
            if key: o[key] = r['value']
        elif k == 'DamageDice' and 'installed-in' in up and not pred and r.get('damageType'):
            o['dmg'] = [f"{r.get('diceNumber', 1)}{r.get('dieSize', 'd6')}", r['damageType']]
    h = enr(s['description']['value'])
    crit = re.search(r'<strong>Critical</strong>\s*(.*?)</p>', h, re.S)
    if crit and 'installed-in-a-weapon' in up: o['crit'] = ib.plain(crit.group(1))[:200]
    acts = [] if 'consumable' in s['traits']['value'] else acts_of(h, j['name'])
    if acts:
        o['act'] = acts[0]
        if len(acts) > 1: o['acts2'] = acts[1:]
    return o


def main():
    items = list(fp.entries('equipment', CODE))
    have = {}
    D = ROOT / 'data'
    for l in open(D / 'gear_core.txt', encoding='utf-8'):
        if '|' in l: have[l.split('|')[0]] = 1
    for l in open(D / 'gear.txt', encoding='utf-8'):
        if '|' in l: have[l.split('|')[0]] = 1
    out = {'W': [], 'A': [], 'S': [], 'G': [], 'grades': {'w': [], 'a': [], 's': [], 'g': []}, 'gx': {}, 'cons': {}, 'rules': {}, 'skipped': []}
    groups = collections.defaultdict(list)
    for j in items:
        b, g = base_name(j['name'])
        groups[(j['type'], b)].append((GRADES.index(g) if g else -1, j))
    for (typ, b), lst in sorted(groups.items(), key=lambda x: x[0][1]):
        lst.sort(key=lambda x: (x[0], x[1]['system']['level']['value']))
        gi0, j0 = lst[0]
        s0 = j0['system']
        if b in have: out['skipped'].append(b); continue
        folder = j0['_file'].split('equipment/')[1].split('/')[0]
        h0 = s0['description']['value']
        out['rules'][b] = ib.clean(h0)
        if typ == 'weapon' and folder != 'grenades':
            gmin = GRADES.index((s0.get('grade') or 'commercial').title())
            lvl_x = s0['level']['value'] - W_LVL[gmin]
            base_price = price_of(s0) - W_PRICE[gmin]
            dm = s0.get('damage') or {}
            dmg = f"{dm.get('dice')}{dm.get('die')} {DT.get(dm.get('damageType'), dm.get('damageType', ''))}" if dm.get('die') else ''
            tvs = s0['traits']['value']
            thrown = any(t == 'thrown' or t.startswith('thrown-') for t in tvs)
            rng = ('R' if 'recovery' in tvs else 'M') if thrown else 'R' if s0.get('range') else 'M'
            ammo = s0.get('ammo') or {}
            cap = ammo.get('capacity')
            mag = f"{cap} {'charges' if 'battery' in str(ammo.get('baseType')) else 'projectiles'}" if cap else ''
            hands = '2' if 'two-hands' in (s0.get('usage') or {}).get('value', '') else '1'
            cat = {'simple': 'S', 'martial': 'M', 'advanced': 'A', 'unarmed': 'U'}.get(s0.get('category'), 'S')
            rel = (s0.get('reload') or {}).get('value')
            out['W'].append(dict(n=b, rng=rng, cat=cat, grp=ib.title(s0.get('group') or ''), tr=traits(s0), dmg=dmg, hands=hands,
                                 range=str(s0.get('range') or ''), reload='' if rel in (None, '-') else str(rel), mag=mag, exp=str(s0.get('expend') or '') if cap else '',
                                 bulk=bulk_of(s0), price=str(base_price), lvl=str(lvl_x), src=CODE, desc=desc_of(h0)))
            ul = upgrades_listed(h0)
            sl = (lambda i: max(0, ul + W_SLOT[i] - W_SLOT[0])) if ul is not None else (lambda i: W_SLOT[i])
            out['grades']['w'].append([b, [[GRADES[i], W_LVL[i] + lvl_x, base_price + W_PRICE[i], W_DICE[i], sl(i), W_TRK[i]] for i in range(gmin, 7)]])
        elif typ == 'armor':
            gmin = GRADES.index((s0.get('grade') or 'commercial').title())
            lvl_x = s0['level']['value'] - A_LVL[gmin]
            prem = price_of(s0) - (A_PRICE[gmin] or 0)
            ul = upgrades_listed(h0)
            ac, upg = s0.get('acBonus', 0), (ul if ul is not None else 1)
            cat = (s0.get('category') or 'light').title()
            out['A'].append(dict(n=b, tr=traits(s0), cat=cat, ac=ac, dex=('+' + str(s0['dexCap'])) if s0.get('dexCap') is not None and cat != 'Unarmored' else '',
                                 chk=str(s0['checkPenalty']) if s0.get('checkPenalty') else '', spd=f"{s0['speedPenalty']} ft." if s0.get('speedPenalty') else '',
                                 str=str(s0.get('strength') or 0), upg=str(upg), price=str(price_of(s0) if gmin == 0 else prem), lvl=str(lvl_x),
                                 bulk=bulk_of(s0), grp=ib.title(s0.get('group') or ''), src=CODE, desc=desc_of(h0)))
            rows = []
            for i in range(gmin, 7):
                p = price_of(s0) if i == gmin else (A_PRICE[i] + max(0, prem))
                rows.append([GRADES[i], min(20, A_LVL[i] + lvl_x), p, upg + A_ADD[i], ac + A_ADD[i], A_RES[i]])
            out['grades']['a'].append([b, rows])
        elif typ == 'shield':
            hp = s0['hp']['max']
            spd = f"{s0['speedPenalty']} ft." if s0.get('speedPenalty') else ''
            tr = traits(s0)
            out['S'].append(dict(n=b, tr=tr, bulk=bulk_of(s0), ac=s0.get('acBonus', 0) or 0, spd=spd, hard=str(s0.get('hardness', 0)), hp=f"{hp} ({hp // 2})",
                                 price=str(price_of(s0)), lvl=str(s0['level']['value']), src=CODE, desc=desc_of(h0)))
            if gi0 >= 0:
                rows = [[GRADES[gi], x['system']['level']['value'], price_of(x['system']), 0, x['system'].get('hardness', 0), x['system']['hp']['max'], x['system']['hp']['max'] // 2] for gi, x in lst]
            else:
                rows = [[GRADES[i], S_LVL[i] + s0['level']['value'] if i else s0['level']['value'], price_of(s0) + S_PRICE[i], 0, s0.get('hardness', 0) + S_HARD[i],
                         hp + S_HP[i], (hp + S_HP[i]) // 2] for i in range(0, 7)]
            out['grades']['s'].append([b, rows])
        elif folder != 'grenades':
            cat, sub = FOLDER.get(folder, ('Adventuring Gear', ''))
            if folder == 'augmentations':
                parts = j0['_file'].split('augmentations/')[1].split('/')
                sub = ib.title(parts[0]) if len(parts) > 1 else ''
            if folder == 'consumables' and typ == 'ammo': sub = 'Ammunition'
            use = ((s0.get('usage') or {}).get('value') or '').replace('-', ' ').replace('held in one hand', 'held in 1 hand').replace('held in two hands', 'held in 2 hands')
            out['G'].append(dict(n=b, cat=cat, sub=sub, tr=traits(s0), use=use, bulk=bulk_of(s0), price=str(price_of(s0)), lvl=str(s0['level']['value']),
                                 sum=ib.short(desc_of(h0), 90), src=CODE, desc=desc_of(h0)))
            if gi0 >= 0 and len(lst) > 1 or gi0 > 0:
                out['grades']['g'].append([b, [[GRADES[gi] if gi >= 0 else 'Commercial', x['system']['level']['value'], price_of(x['system']),
                                                '' if x is j0 else grade_text(x['system']['description']['value'], h0)] for gi, x in lst]])
            k = 'w' if 'installed-in-a-weapon' in use.replace(' ', '-') else 'a' if 'installed-in-armor' in use.replace(' ', '-') else 'g'
            fxs = [fx_of(x) for _, x in lst]
            if any(fxs) or k in ('w', 'a'):
                out['gx'][b] = {'k': k, 'fx': fxs}
            if folder == 'grenades':
                dfn = re.search(r'@Check\[(\w+)(?:\|[^\]]*?basic)?', h0)
                c = {}
                if dfn: c['save'] = ib.title(dfn.group(1)); c['basic'] = 1 if 'basic' in h0 else 0
                dt = (s0.get('damage') or {}).get('damageType')
                if (s0.get('damage') or {}).get('die') and dt: c['dmgT'] = dt
                if c: out['cons'][b] = c
        # grenades are weapons in Foundry but gear (with grade rows) on the sheet
        if typ == 'weapon' and folder == 'grenades':
            out['G'].append(dict(n=b, cat='Grenades', sub='', tr=traits(s0), use='held in 1 hand', bulk=bulk_of(s0), price=str(price_of(s0)),
                                 lvl=str(s0['level']['value']), sum=ib.short(desc_of(h0), 90), src=CODE, desc=desc_of(h0)))
            rows = []
            for gi, x in lst:
                xs = x['system']; dm = xs.get('damage') or {}
                hx = xs['description']['value']
                bm = re.search(r'@Template\[(\w+)\|distance:(\d+)\]', hx)
                cr = re.search(r'<strong>Critical</strong>\s*(.*?)</p>', hx, re.S)
                txt = ' '.join(filter(None, [('Critical ' + ib.plain(enr(cr.group(1)))) if cr else '',
                                             f"The {bm.group(1)} radius is {bm.group(2)} feet" + (f", and the {dm['damageType']} damage is {dm['dice']}{dm['die']}." if dm.get('die') else '.') if bm else '']))
                rows.append([GRADES[gi] if gi >= 0 else 'Commercial', xs['level']['value'], price_of(xs), txt or grade_text(hx, h0)])
            out['grades']['g'].append([b, rows])
            dfn = re.search(r'@Check\[(\w+)', h0)
            c = {}
            if dfn: c['save'] = ib.title(dfn.group(1)); c['basic'] = 1 if re.search(r'@Check\[[^\]]*basic', h0) else 0
            dt = (s0.get('damage') or {}).get('damageType')
            if (s0.get('damage') or {}).get('die') and dt: c['dmgT'] = dt
            out['cons'][b] = c
            fxs = [fx_of(x) for _, x in lst]
            if any(fxs): out['gx'][b] = {'k': 'g', 'fx': fxs}
    json.dump(out, open(OUT, 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
    print(CODE, {k: (len(v) if not isinstance(v, dict) else {kk: len(vv) for kk, vv in v.items()} if k == 'grades' else len(v)) for k, v in out.items()})


if __name__ == '__main__':
    main()

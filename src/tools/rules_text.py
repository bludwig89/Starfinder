"""Full rules text for the Details popups (spells, feats, actions, heritages, backgrounds, class choices).

Writes src/data/rules.json: {"s": spells, "f": feats, "a": actions, "h": heritages, "b": backgrounds,
"c": class choices (subclasses)} — each maps the sheet's name to the entry's full description as simple HTML.
Only these tags are kept, with no attributes: p, strong, em, ul, ol, li, hr, br, table, tr, th, td, h4.
Foundry markup is turned into plain words: @UUID[...]{Label} → Label, @Damage[2d6[fire]] → "2d6 fire",
@Check[reflex|basic] → "basic Reflex save", @Template[burst|distance:10] → "10-foot burst",
[[/r 1d4]] → "1d4". Action glyphs become ⟦1⟧ ⟦2⟦ ⟦3⟧ ⟦F⟧ ⟦R⟧, which the page swaps for its action icons.

Source: Foundry VTT pf2e repo packs (ORC license). Starfinder packs (packs/sf2e) are preferred, Player Core
first; packs/pf2e fills in basic and skill actions and spells/feats Starfinder shares with Pathfinder. Get them:
  git clone --depth 1 --filter=blob:none --no-checkout https://github.com/foundryvtt/pf2e.git /tmp/pf2e
  cd /tmp/pf2e && git sparse-checkout set --no-cone packs/sf2e/ packs/pf2e/actions/ packs/pf2e/spells/ packs/pf2e/feats/ packs/pf2e/backgrounds/ && git checkout
Run:  python3 src/tools/rules_text.py /tmp/pf2e/packs      (from the repo root, after src/build.py has run once)
"""
import sys, json, glob, re, html, pathlib
from html.parser import HTMLParser

PACKS = sys.argv[1] if len(sys.argv) > 1 else '/tmp/pf2e/packs'
ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / 'data' / 'rules.json'


def norm(n):
    return re.sub(r'[^a-z0-9]', '', n.lower().replace('’', "'"))


def load(dirs, types):
    """name → entry, best source wins: sf2e Player Core, other sf2e, then pf2e."""
    best = {}
    for rank, (pack, sub) in enumerate(dirs):
        for f in glob.glob(f'{PACKS}/{pack}/{sub}/**/*.json', recursive=True):
            if f.endswith('_folders.json'):
                continue
            try:
                d = json.load(open(f, encoding='utf-8'))
            except Exception:
                continue
            if not isinstance(d, dict) or d.get('type') not in types:
                continue
            pub = ((d.get('system') or {}).get('publication') or {}).get('title', '')
            score = (rank, 0 if pub == 'Starfinder Player Core' else 1)
            k = norm(d['name'])
            if k not in best or score < best[k][0]:
                best[k] = (score, d)
    return {k: v[1] for k, v in best.items()}


SAVES = {'fortitude': 'Fortitude', 'reflex': 'Reflex', 'will': 'Will'}


def words(s):
    return ' '.join(w.capitalize() if w not in ('a', 'an', 'of', 'in', 'through', 'the', 'to') else w for w in s.split('-'))


def damage(m):
    if m.group(2):
        return m.group(2)
    f = m.group(1).split('|')[0]  # drop "|options:area-damage" etc.
    parts = []
    # split "2d6[fire],1d6[persistent,fire]" on top-level commas
    depth, cur = 0, ''
    for ch in f:
        if ch in '([':
            depth += 1
        elif ch in ')]':
            depth -= 1
        if ch == ',' and depth == 0:
            parts.append(cur); cur = ''
        else:
            cur += ch
    parts.append(cur)
    out = []
    for p in parts:
        mm = re.match(r'^\s*(.*?)\[([^\]]*)\]\s*$', p)
        expr, typ = (mm.group(1), mm.group(2)) if mm else (p, '')
        expr = expr.strip()
        while expr.startswith('(') and expr.endswith(')') and expr.count('(') == 1:
            expr = expr[1:-1]
        expr = re.sub(r'@actor\.abilities\.(\w+)\.mod', lambda a: 'your ' + {'str': 'Strength', 'dex': 'Dexterity', 'con': 'Constitution', 'int': 'Intelligence', 'wis': 'Wisdom', 'cha': 'Charisma'}.get(a.group(1), a.group(1)) + ' modifier', expr)
        expr = re.sub(r'@(actor|item)\.(level|rank|system\.level\.value)', 'your level', expr)
        expr = re.sub(r'ceil\(your level/(\d)\)', lambda a: f'your level ÷ {a.group(1)} (rounded up)', expr)
        expr = re.sub(r'ceil\(your level/2\)', 'half your level (rounded up)', expr)
        expr = re.sub(r'floor\(your level/2\)', 'half your level', expr)
        expr = re.sub(r'\[[^\]]*\]', '', expr)
        typ = ' '.join(t for t in typ.split(',') if t)
        out.append((expr + ' ' + typ).strip())
    return ' plus '.join(out)


def check(m):
    if m.group(2):
        return m.group(2)
    parts = m.group(1).split('|')
    if parts and ':' not in parts[0]:  # "@Check[reflex|dc:20]" — first part is the type
        parts[0] = 'type:' + parts[0]
    opts = dict((kv.split(':', 1) + [''])[:2] for kv in parts)
    ty = opts.get('type', '').strip().lower()
    dc = opts.get('dc', '')
    dc = f'DC {dc} ' if re.fullmatch(r'\d+', dc or '') else ''
    basic = 'basic ' if 'basic' in opts and opts['basic'] in ('true', '') else ''
    if ty in SAVES:
        return f'{dc}{basic}{SAVES[ty]} save'
    if ty == 'flat':
        return f'{dc}flat check'
    name = ' '.join(w.capitalize() for w in ty.replace('-', ' ').split())
    return f'{dc}{name} check'


def template(m):
    if m.group(2):
        return m.group(2)
    opts = m.group(1).split('|')
    shape = opts[0].replace('type:', '')
    dist = next((o.split(':')[1] for o in opts if o.startswith('distance:')), '')
    return f'{dist}-foot {shape}' if dist else shape


def inline_roll(m):
    if m.group(3):
        return m.group(3)
    body = m.group(1)
    a = re.match(r'/act\s+([\w-]+)', body)
    if a:
        return words(a.group(1))
    r = re.match(r'/(?:r|br|gmr)\s+\{?([^}#]*)', body)
    if r:
        return re.sub(r'\[[^\]]*\]', '', r.group(1)).strip()
    return ''


GLYPH = {'1': '1', 'a': '1', '2': '2', 'd': '2', '3': '3', 't': '3', 'f': 'F', 'r': 'R'}


def markup(t):
    t = re.sub(r'<span[^>]*class="action-glyph"[^>]*>\s*([^<]*?)\s*</span>', lambda m: '⟦' + GLYPH.get(m.group(1).strip().lower()[:1], '1') + '⟧', t)
    t = re.sub(r'@UUID\[[^\]]*(?:spell|feat|equipment|other)-effects[^\]]*\](?:\{[^}]*\})?', '', t)  # links to Foundry effect items
    t = re.sub(r'@UUID\[[^\]]*\.Item\.(?:Spell|Effect|Stance)[^\]]*\](?:\{[^}]*\})?', '', t)
    t = re.sub(r'@UUID\[[^\]]*\]\{([^}]*)\}', r'\1', t)
    t = re.sub(r'@UUID\[[^\]]*?\.Item\.([^\]]+)\]', r'\1', t)
    t = re.sub(r'@UUID\[[^\]]*?\.([^.\]]+)\]', r'\1', t)
    t = re.sub(r'@Damage\[((?:[^\[\]]|\[[^\]]*\])*)\](?:\{([^}]*)\})?', damage, t)
    t = re.sub(r'@Check\[([^\]]*)\](?:\{([^}]*)\})?', check, t)
    t = re.sub(r'@Template\[([^\]]*)\](?:\{([^}]*)\})?', template, t)
    t = re.sub(r'@Localize\[[^\]]*\]', '', t)
    t = re.sub(r'@\w+\[[^\]]*\](?:\{([^}]*)\})?', lambda m: m.group(1) or '', t)
    t = re.sub(r'\[\[([^\]]*)\]\](\{([^}]*)\})?', inline_roll, t)
    t = re.sub(r'\b(save|check)(\s*</?\w+>\s*|\s+)\1s?\b', r'\1\2', t)  # "Reflex save save" → "Reflex save"
    t = re.sub(r'\b(save|check)\s+(</?\w+>)?\s*$', r'\1', t)
    return t


KEEP = {'p', 'strong', 'em', 'ul', 'ol', 'li', 'hr', 'br', 'table', 'tr', 'th', 'td', 'h4'}
MAP = {'b': 'strong', 'i': 'em', 'h1': 'h4', 'h2': 'h4', 'h3': 'h4', 'h5': 'h4', 'h6': 'h4', 'thead': None, 'tbody': None}
VOID = {'hr', 'br'}


class Clean(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.out, self.stack = [], []

    def handle_starttag(self, tag, attrs):
        tag = MAP.get(tag, tag)
        if tag in KEEP:
            self.out.append(f'<{tag}>')
            if tag not in VOID:
                self.stack.append(tag)

    def handle_startendtag(self, tag, attrs):
        tag = MAP.get(tag, tag)
        if tag in VOID:
            self.out.append(f'<{tag}>')

    def handle_endtag(self, tag):
        tag = MAP.get(tag, tag)
        if tag in KEEP and tag not in VOID and tag in self.stack:
            while self.stack:
                t = self.stack.pop()
                self.out.append(f'</{t}>')
                if t == tag:
                    break

    def handle_data(self, data):
        self.out.append(html.escape(data, quote=False))

    def result(self):
        while self.stack:
            self.out.append(f'</{self.stack.pop()}>')
        s = ''.join(self.out)
        s = re.sub(r'<p>\s*</p>', '', s)
        s = re.sub(r'[ \t\r\n]+', ' ', s)
        s = re.sub(r'\s*(</?(?:p|ul|ol|li|hr|br|table|tr|th|td|h4)>)\s*', r'\1', s)
        return s.strip()


def clean(raw):
    p = Clean()
    p.feed(markup(raw or ''))
    p.close()
    return p.result()


def desc(d):
    return clean(((d.get('system') or {}).get('description') or {}).get('value', ''))


OPT_SKIP = re.compile(r'^(Critical Success|Success|Failure|Critical Failure|Heightened|Requirements?|Trigger|Effect|Frequency|Cost|Special|Amp|Prerequisites?|Access|Activate|Note|Craft Requirements|Area|Range|Targets?|Duration|Defense|Saving Throw|Maximum Duration|Stage \d|Level \()', re.I)
BAD_OPT = re.compile(r'^(Melee|Ranged|Untrained|Trained|Expert|Master|Legendary|Order)$|or lower|or higher|\d+(st|nd|rd|th) to', re.I)
WORDN = {'1': '1 action', '2': '2 actions', '3': '3 actions'}


def plain(h):
    h = re.sub(r'⟦([123FR])⟧', '', h)
    h = re.sub(r'<hr>.*$', '', h)  # an option's own degrees of success stay in the Details text
    return html.unescape(re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', h))).strip()


def options(h):
    """Effects you choose between when you use it: action-count versions (⟦1⟧ ⟦2⟧ ⟦3⟧ paragraphs) or
    named options (<strong>Name</strong> at the start of a paragraph or list item). [] if fewer than 2."""
    hd = re.search(r'<strong>Heightened[^<]*</strong>(.*?)(?:</p>|$)', h)
    heig = plain(hd.group(1)) if hd else ''
    body = re.split(r'<hr><p><strong>Heightened', h)[0]
    out = []
    for m in re.finditer(r'<(p|li)>(⟦([123])⟧|<strong>([^<]{2,40})</strong>)(.*?)</\1>', body):
        name = WORDN[m.group(3)] if m.group(3) else m.group(4).strip()
        if not m.group(3) and OPT_SKIP.match(name):
            continue
        out.append({'n': name, 'a': m.group(3) or '', 't': plain(m.group(5))})
    if len(out) < 2 or any(BAD_OPT.search(o['n']) for o in out) or len({o['n'] for o in out}) < len(out):
        return []
    for o in out:
        t = o['t']
        m = re.search(r'increase (?:the )?(?:Hit Points restored|healing|amount of healing)[^.]*? by (\d+)', t, re.I)
        if m:
            o['add'] = int(m.group(1))
            m2 = re.search(r'extra healing[^.]*? increases by (\d+)', heig, re.I)
            if m2:
                o['hx'] = int(m2.group(1))
        m = re.search(r'(\d+) temporary Hit Points', t)
        if m:
            o['thp'] = int(m.group(1))
            m2 = re.search(r'temporary Hit Points by (\d+)', heig)
            if m2:
                o['thx'] = int(m2.group(1))
        dice = re.findall(r'\b(\d+d\d+(?:\s*[+-]\s*\d+)?)\s+([a-z]+)?\s*(?:damage|Hit Points|healing)', t)
        o['d'] = [{'f': f.replace(' ', ''), 't': ty or ''} for f, ty in dice]
    return out


def main():
    # names the sheet uses
    page = open(ROOT / 'index.html', encoding='utf-8').read()
    DATA = json.loads(re.search(r'const DATA=(\{.*?\});\n', page, re.S).group(1))
    tpl = open(ROOT / 'template.html', encoding='utf-8').read()
    SUBS = []
    for m in re.finditer(r"sub:\{label:'[^']*',opts:\{(.*?)\}\}", tpl):
        SUBS += re.findall(r"(?:'([^']+)'|(\w+)):\{", m.group(1))
    SUBS = [a or b for a, b in SUBS]

    SPELLS = load([('sf2e', 'spells'), ('pf2e', 'spells')], {'spell'})
    FEATS = load([('sf2e', 'feats'), ('pf2e', 'feats')], {'feat'})
    ACTS = load([('sf2e', 'actions'), ('pf2e', 'actions')], {'action'})
    HERS = load([('sf2e', 'heritages')], {'heritage'})
    BGS = load([('sf2e', 'backgrounds'), ('pf2e', 'backgrounds')], {'background'})
    CF = load([('sf2e', 'class-features')], {'feat'})


    ALIAS = {'Solar Weapon': 'Solar Manifestations', 'Solar Flare': 'Solar Manifestations'}


    def pick(names, idx, label):
        out, miss = {}, []
        for n in names:
            d = idx.get(norm(n))
            if not d:
                d = idx.get(norm(re.sub(r'\s*\(.*\)$', '', n)))
            if not d and ' ' in n:  # "Sand Roamer Pahtra" → "Sand Roamer"
                d = idx.get(norm(n.rsplit(' ', 1)[0]))
            if not d and n in ALIAS:
                d = idx.get(norm(ALIAS[n]))
            if d:
                out[n] = desc(d)
            else:
                miss.append(n)
        print(f'{label}: {len(out)} of {len(names)}' + (f' — missing: {", ".join(miss[:12])}{" …" if len(miss) > 12 else ""}' if miss else ''))
        return out


    res = {
        's': pick([x['n'] for x in DATA['SP']], SPELLS, 'spells'),
        'f': pick([x['n'] for x in DATA['FT']], FEATS, 'feats'),
        'a': pick([x['n'] for x in DATA['ACTS']], ACTS, 'actions'),
        'h': pick([x['n'] for x in DATA['HE']], HERS, 'heritages'),
        'b': pick([x['n'] for x in DATA['BG']], BGS, 'backgrounds'),
        'c': pick(SUBS, CF, 'class choices'),
    }
    res['o'] = {k: {n: o for n, h in res[k].items() for o in [options(h)] if o} for k in ('s', 'f', 'a')}
    print('options:', {k: sorted(v) for k, v in res['o'].items()})
    OUT.write_text(json.dumps(res, ensure_ascii=False, separators=(',', ':')), encoding='utf-8')
    print(OUT, OUT.stat().st_size, 'bytes')


if __name__ == '__main__':
    main()

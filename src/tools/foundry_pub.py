"""Foundry VTT sf2e packs, by book.

Every Foundry entry carries system.publication.title. This module maps those titles to the sheet's
book codes (SOURCES in template.html) so the import tools can pull one book at a time:

    from foundry_pub import entries
    for j in entries('feats', 'GA'): ...          # every Galactic Ancestries feat, as parsed JSON

Run directly for a coverage report (writes docs/data-coverage.md):
    python3 src/tools/foundry_pub.py /tmp/pf2e/packs
Get the packs (ORC license) with:
    git clone --depth 1 --filter=blob:none --no-checkout https://github.com/foundryvtt/pf2e.git /tmp/pf2e
    cd /tmp/pf2e && git sparse-checkout set --no-cone packs/sf2e/ && git checkout
"""
import sys, json, glob, re, pathlib, collections, datetime

PACKS = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 and not sys.argv[1].startswith('-') else '/tmp/pf2e/packs')
ROOT = pathlib.Path(__file__).resolve().parent.parent.parent

# book code -> how to recognise its Foundry publication title
BOOKS = [
    ('PC', 'Player Core', lambda t: t == 'Starfinder Player Core'),
    ('GG', 'Galaxy Guide', lambda t: t == 'Starfinder Galaxy Guide'),
    ('GA', 'Galactic Ancestries', lambda t: t == 'Starfinder Galactic Ancestries'),
    ('TC', 'Tech Core', lambda t: t == 'Starfinder Tech Core'),
    ('AS', 'Absalom Station', lambda t: t == 'Starfinder Absalom Station'),
    ('SFS', 'Society scenarios', lambda t: t.startswith('Starfinder Society')),
    ('ADV', "Adventures and player's guides", lambda t: bool(re.search(r"Adventure|Player's Guide|Guilt of the Grave World|Tales From the Vast", t))),
    ('GM', 'GM books (not character options)', lambda t: t in ('Starfinder GM Core', 'Starfinder Alien Core')),
]
KINDS = ['ancestries', 'heritages', 'backgrounds', 'classes', 'class-features', 'feats', 'spells', 'equipment', 'actions', 'ancestry-features']


def book_of(title):
    for code, _, test in BOOKS:
        if test(title or ''):
            return code
    return '?'


def entries(kind, code=None):
    """Parsed sf2e pack entries of one kind (a folder name in packs/sf2e), optionally only one book."""
    for f in sorted(glob.glob(str(PACKS / 'sf2e' / kind / '**' / '*.json'), recursive=True)):
        try:
            j = json.load(open(f, encoding='utf-8'))
        except Exception:
            continue
        if not isinstance(j, dict) or 'system' not in j:
            continue
        title = ((j.get('system') or {}).get('publication') or {}).get('title', '')
        j['_book'] = book_of(title)
        j['_file'] = f
        j['_title'] = title
        if code is None or j['_book'] == code:
            yield j


def report():
    cnt = collections.Counter()
    titles = collections.defaultdict(set)
    for k in KINDS:
        for j in entries(k):
            cnt[(j['_book'], k)] += 1
            titles[j['_book']].add(j['_title'] or '(none)')
    lines = ['# Data coverage — Foundry VTT sf2e packs by book', '',
             f'Generated {datetime.date.today()} by `src/tools/foundry_pub.py` from the foundryvtt/pf2e repo (packs/sf2e).', '',
             '| Book | ' + ' | '.join(KINDS) + ' |', '|---|' + '---|' * len(KINDS)]
    for code, name, _ in BOOKS + [('?', 'Unrecognised', None)]:
        if not any(cnt[(code, k)] for k in KINDS):
            continue
        lines.append(f'| **{name}** ({code}) | ' + ' | '.join(str(cnt[(code, k)] or '') for k in KINDS) + ' |')
    lines += ['', '## Publication titles in each group', '']
    for code, name, _ in BOOKS + [('?', 'Unrecognised', None)]:
        if titles.get(code):
            ts = sorted(titles[code])
            lines.append(f'- **{name}**: ' + ('; '.join(ts) if len(ts) <= 12 else '; '.join(ts[:12]) + f'; … ({len(ts)} titles)'))
    out = ROOT / 'docs' / 'data-coverage.md'
    out.write_text('\n'.join(lines) + '\n', encoding='utf-8')
    print('\n'.join(lines[:20]))
    print('wrote', out)


if __name__ == '__main__':
    report()

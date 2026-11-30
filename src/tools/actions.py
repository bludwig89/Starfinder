"""Player Core actions for the Notes tab "Add from list" picker.

Writes src/data/actions.json: every Starfinder Player Core basic action, skill action, and class/ancestry
action that costs an action, a free action or a reaction (exploration/downtime activities are left out).
  n: name  a: '1' '2' '3' 'F' 'R' (or '1-3' style ranges)  tr: traits  g: group  sk: skill (skill actions)
  trig: trigger  d: description (plain text, shortened)

Which actions exist in Starfinder Player Core comes from Archives of Nethys (2e.aonsrd.com/actions and each
skill page, Nov 2026). Their text comes from the Foundry VTT pf2e repo packs (packs/sf2e/actions preferred,
packs/pf2e/actions for the basic and skill actions Starfinder shares with Pathfinder; ORC license). Get them with:
  git clone --depth 1 --filter=blob:none --no-checkout https://github.com/foundryvtt/pf2e.git /tmp/pf2e
  cd /tmp/pf2e && git sparse-checkout set --no-cone packs/sf2e/actions/ packs/pf2e/actions/ && git checkout
Run:  python3 src/tools/actions.py /tmp/pf2e/packs      (from the repo root)
"""
import sys, json, glob, re, html, pathlib
PACKS = sys.argv[1] if len(sys.argv) > 1 else '/tmp/pf2e/packs'
OUT = pathlib.Path(__file__).resolve().parent.parent / 'data' / 'actions.json'

BASIC = ['Aid', 'Crawl', 'Delay', 'Drop Prone', 'Escape', 'Interact', 'Leap', 'Ready', 'Release', 'Seek', 'Sense Motive',
         'Stand', 'Step', 'Stride', 'Strike', 'Take Cover', 'Area Fire', 'Arrest a Fall', 'Auto-Fire', 'Avert Gaze', 'Burrow',
         'Dismiss', 'Fly', 'Grab an Edge', 'Mount', 'Point Out', 'Push Off', 'Raise a Shield', 'Sustain', 'Switch Hands']
SKILL = {'Acrobatics': ['Balance', 'Tumble Through', 'Maneuver in Flight', 'Squeeze'],
         'Athletics': ['Climb', 'Force Open', 'Grapple', 'High Jump', 'Long Jump', 'Reposition', 'Shove', 'Swim', 'Trip', 'Disarm'],
         'Computers': ['Access Infosphere', 'Operate Device', 'Disable a Device', 'Hack'],
         'Crafting': ['Repair'],
         'Deception': ['Create a Diversion', 'Impersonate', 'Lie', 'Feint'],
         'Diplomacy': ['Gather Information', 'Make an Impression', 'Request'],
         'Intimidation': ['Coerce', 'Demoralize'],
         'Medicine': ['Administer First Aid', 'Treat Disease', 'Treat Poison', 'Treat Wounds'],
         'Nature': ['Command an Animal'],
         'Performance': ['Perform'],
         'Piloting': ['Drive', 'Navigate', 'Plot Course', 'Run Over', 'Stop', 'Stunt', 'Take Control'],
         'Society': ['Create Forgery'],
         'Stealth': ['Conceal an Object', 'Hide', 'Sneak'],
         'Survival': ['Sense Direction', 'Cover Tracks', 'Track'],
         'Thievery': ['Palm an Object', 'Steal', 'Pick a Lock'],
         'Any': ['Recall Knowledge']}

def load(pack):
    out = {}
    for f in glob.glob(f'{PACKS}/{pack}/actions/**/*.json', recursive=True):
        if f.endswith('_folders.json'): continue
        try: d = json.load(open(f, encoding='utf-8'))
        except Exception: continue
        if not isinstance(d, dict) or 'system' not in d: continue
        d['_path'] = f
        out.setdefault(d['name'], d)
    return out
SF, PF = load('sf2e'), load('pf2e')

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from rules_text import markup  # same conversion as the Details text: keeps burst sizes, damage, DCs

def clean(t):
    t = markup(t)
    t = re.sub(r'⟦([123FR])⟧', lambda m: {'1': '[one action]', '2': '[two actions]', '3': '[three actions]', 'F': '[free action]', 'R': '[reaction]'}[m.group(1)], t)
    t = re.sub(r'</(p|li|h\d)>', ' ', t)
    t = html.unescape(re.sub(r'<[^>]+>', '', t))
    return re.sub(r'\s+', ' ', t).strip()

def short(t, n=420):
    if len(t) <= n: return t
    cut = t[:n]; i = cut.rfind('. ')
    return (cut[:i + 1] if i > 120 else cut.rstrip() + '…')

# Foundry marks a few actions "passive" that cost actions in the rules (Archives of Nethys, Player Core)
COST_FIX = {'Push Off': '1'}

def cost(sy, name=''):
    if name in COST_FIX: return COST_FIX[name]
    at = (sy.get('actionType') or {}).get('value')
    if at == 'reaction': return 'R'
    if at == 'free': return 'F'
    if at == 'action': return str((sy.get('actions') or {}).get('value') or 1)
    return None

def entry(d, group, sk=''):
    sy = d['system']; a = cost(sy, d['name'])
    if not a: return None
    tr = ', '.join(x.replace('-', ' ').title() for x in (sy.get('traits') or {}).get('value', []))
    raw = (sy.get('description') or {}).get('value', '')
    parts = re.split(r'<hr\s*/?>', raw)
    head, trig, req = '', '', ''
    if len(parts) > 1 and re.search(r'<strong>\s*(Trigger|Requirements?|Frequency)', parts[0]):
        head = parts.pop(0)
        m = re.search(r'<strong>\s*Trigger\s*</strong>(.*?)(?=<strong>|</p>|$)', head, re.S)
        if m: trig = clean(m.group(1))
        m = re.search(r'<strong>\s*Requirements?\s*</strong>(.*?)(?=<strong>|</p>|$)', head, re.S)
        if m: req = clean(m.group(1))
    body = clean(parts[0]) if parts else ''
    body = re.sub(r'^Effect\s+', '', body)
    d2 = (('Requirements: ' + req + ' ') if req else '') + body
    return {'n': d['name'], 'a': a, 'tr': tr, 'g': group, 'sk': sk, 'trig': trig, 'd': short(d2.strip())}

out, missing = [], []
def find(n):
    d = SF.get(n)
    if d and 'Player Core' in ((d['system'].get('publication') or {}).get('title', '')): return d
    return PF.get(n) or d
for n in BASIC:
    d = find(n)
    if not d: missing.append(n); continue
    e = entry(d, 'Basic')
    if e: out.append(e)
for sk, names in SKILL.items():
    for n in names:
        d = find(n)
        if not d: missing.append(n); continue
        e = entry(d, 'Skill', sk)
        if e: out.append(e)
# class and ancestry actions printed in Starfinder Player Core
for n, d in sorted(SF.items()):
    sy = d['system']
    if 'Player Core' not in (sy.get('publication') or {}).get('title', ''): continue
    p = d['_path'].replace('\\', '/')
    m = re.search(r'/actions/(class|ancestry)/([^/]+)/', p)
    if not m: continue
    grp = ('Class:' if m.group(1) == 'class' else 'Ancestry:') + m.group(2).replace('-', ' ').title()
    if any(x['n'] == n for x in out): continue
    e = entry(d, grp)
    if e: out.append(e)
for e in out:
    if e['n'] == 'Disable a Device': e['sk'] = 'Computers or Thievery'
OUT.write_text(json.dumps(out, ensure_ascii=False, indent=0), encoding='utf-8')
print(len(out), 'actions →', OUT, '| not found:', missing)

"""Feat roll chips: which checks and saves each Player Core feat actually calls for.

Writes src/data/featx.json (merged into the page by build.py as each feat's `rl`).
  sk: rolls you make (skills, Perception, Lore, your own saves); sv: saves targets make against your DC;
  dm / fl: damage dice and flat checks (kept from the previous featx.json).
Only checks the feat's own text tells you to make count: a skill named only in the prerequisite, a passive
bonus ("+1 to Diplomacy checks"), someone else's roll ("a creature must succeed at a Perception check"),
a DC reference ("same DC as Treat Wounds") or a redirected action ("use Performance to Demoralize") adds nothing.

Source: Foundry VTT pf2e repo packs (packs/sf2e/feats preferred over packs/pf2e/feats). Get them with:
  git clone --depth 1 --filter=blob:none --no-checkout https://github.com/foundryvtt/pf2e.git /tmp/pf2e
  cd /tmp/pf2e && git sparse-checkout set --no-cone packs/sf2e/feats/ packs/pf2e/feats/ && git checkout
Run:  python3 src/tools/feat_rolls.py /tmp/pf2e/packs      (from the repo root, after src/build.py has run once)
"""
import sys
PACKS=sys.argv[1] if len(sys.argv)>1 else '/tmp/pf2e/packs'
import json,glob,re,os
def load(pack):
  out={}
  for f in glob.glob(f'{PACKS}/{pack}/feats/**/*.json',recursive=True):
    if f.endswith('_folders.json'):continue
    try:d=json.load(open(f,encoding='utf-8'))
    except Exception:continue
    if d.get('type')!='feat':continue
    out[d['name']]=d
  return out
SF=load('sf2e');PF=load('pf2e')
def norm(n):return re.sub(r'[^a-z0-9]','',n.lower().replace('’',"'"))
IDX={}
for src in (PF,SF):
  for n,d in src.items():IDX[norm(n)]=d

import json,re,sys,html
SK=['Acrobatics','Arcana','Athletics','Computers','Crafting','Deception','Diplomacy','Intimidation','Medicine','Nature','Occultism','Performance','Piloting','Religion','Society','Stealth','Survival','Thievery']
ACT={'Make an Impression':'Diplomacy','Request':'Diplomacy','Gather Information':'Diplomacy','Demoralize':'Intimidation','Coerce':'Intimidation','Feint':'Deception','Lie':'Deception','Impersonate':'Deception','Create a Diversion':'Deception','Climb':'Athletics','Grapple':'Athletics','Trip':'Athletics','Shove':'Athletics','Disarm':'Athletics','Reposition':'Athletics','Force Open':'Athletics','High Jump':'Athletics','Long Jump':'Athletics','Swim':'Athletics','Escape':None,'Treat Wounds':'Medicine','Treat Poison':'Medicine','Treat Disease':'Medicine','Administer First Aid':'Medicine','Battle Medicine':None,'Hide':'Stealth','Sneak':'Stealth','Avoid Notice':'Stealth','Conceal an Object':'Stealth','Hack':'Computers','Drive':'Piloting','Pilot':'Piloting','Seek':'Perception','Sense Motive':'Perception','Balance':'Acrobatics','Tumble Through':'Acrobatics','Maneuver in Flight':'Acrobatics','Squeeze':'Acrobatics','Pick a Lock':'Thievery','Disable a Device':'Thievery','Palm an Object':'Thievery','Steal':'Thievery','Perform':'Performance','Repair':'Crafting','Craft':'Crafting','Identify Alchemy':'Crafting','Track':'Survival','Sense Direction':'Survival','Subsist':'Survival','Command an Animal':'Nature','Decipher Writing':None,'Identify Magic':None,'Recall Knowledge':None,'Learn a Spell':None}
SAVES=['Fortitude','Reflex','Will']
def clean(t):
  t=re.sub(r'@UUID\[[^\]]*\]\{([^}]*)\}',r'\1',t)
  t=re.sub(r'@UUID\[[^\]]*?\.([^.\]]+)\]',r'\1',t)
  t=re.sub(r'@Check\[([^\]]*)\](\{[^}]*\})?',lambda m:' CHK['+m.group(1)+'] ',t)
  t=re.sub(r'@Damage\[[^\]]*\](\{[^}]*\})?',' DMG ',t)
  t=re.sub(r'@\w+\[[^\]]*\](\{([^}]*)\})?',lambda m:m.group(2) or '',t)
  def act(m):
    if m.group(3): return m.group(3)
    a=re.match(r'/act\s+([\w-]+)(.*)',m.group(1) or '')
    if not a: return ''
    nm=' '.join(w.capitalize() if w not in('a','an','of','in','through') else w for w in a.group(1).split('-'))
    sk=re.search(r'skill=(\w+)',a.group(2));return nm+(' SKILLAS['+sk.group(1).capitalize()+']' if sk else '')
  t=re.sub(r'\[\[([^\]]*)\]\](\{([^}]*)\})?',act,t)
  t=re.sub(r'<[^>]+>',' ',t);t=html.unescape(t);t=re.sub(r'\ban yone\b','anyone',t)
  return re.sub(r'\s+',' ',t)
NEG=re.compile(r'(bonus|penalty)\s+(to|on)\s+(your\s+)?(\w+\s+){0,3}$|(DC|DCs)\s+(of|for|as for|as|equal to)\s+(a|an|the|your)?\s*(\w+\s+){0,2}$|same DC as( for)?\s*$|\bfrom\s+$|instead of\s+$|in place of\s+(a|an|your)?\s*$|aren[\'’]t\s+(\w+\s+){0,5}$|\bnot\s+(\w+\s+){0,5}$|as though\s+(\w+\s+){0,4}$|can[\'’]t\s+(\w+\s+){0,5}$|cannot\s+(\w+\s+){0,5}$|isn[\'’]t\s+$|without\s+(\w+\s+){0,2}$',re.I)
OTHER=re.compile(r'(\b(GM|creature|target|foe|enemy|observer|someone|anyone|it|ally)\s+(\w+\s+){0,3}(must|attempts|rolls|succeeds|makes|tries|can attempt)\b|\b(creatures|targets|foes|enemies|observers|they|allies|anyone)\s+(\w+\s+){0,3}(must|attempt|roll|succeed|make|can attempt)\b)[^.]{0,160}$',re.I)
LISTCK=re.compile(r'((?:(?:SKN)(?:,\s*|\s+or\s+|,\s*or\s+))+(?:SKN))\s+(check|checks)\b')
def rolls(d):
  t=clean(d['system']['description']['value'])
  sk=[];tgt=[]
  def add(s):
    if s and s not in sk: sk.append(s)
  # inline checks
  for m in re.finditer(r'CHK\[([^\]]*)\]',t):
    parts=m.group(1).split('|');ty=parts[0].replace('type:','').strip().lower();opts='|'.join(parts[1:]).lower()
    pre=t[max(0,m.start()-80):m.start()]
    if ty in ('fortitude','reflex','will'):
      if 'against:' in opts or 'basic' in opts or re.search(r'(target|creature|enemy|foe|ally|it|they|each)\b[^.]{0,40}$',pre,re.I) and not re.search(r'\byou\b[^.]{0,25}$',pre,re.I):
        tgt.append({'b':'basic' in opts,'s':ty})
      else: add(ty.capitalize())
    elif OTHER.search(t[max(t.rfind('.',0,m.start())+1,0):m.start()]): continue
    elif ty=='perception': add('Perception')
    elif ty=='flat': pass
    elif ty.capitalize() in SK: add(ty.capitalize())
    elif ty.endswith('lore') or 'lore' in ty: add('Lore')
  # written checks
  for s in SK+['Perception','Lore']:
    for m in re.finditer(r'\b'+s+r'\b(?=\s+(check|checks)\b)',t):
      pre=t[max(0,m.start()-60):m.start()]
      if NEG.search(pre): continue
      sent=t[max(t.rfind('.',0,m.start())+1,0):m.start()]
      if OTHER.search(sent): continue
      add(s)
    for m in re.finditer(r'\b(use|using|with)\s+(your\s+)?'+s+r'\b(?!\s+(DC|proficiency|modifier to determine))',t):
      add(s)
  trg=re.search(r'Trigger\b([^.]*)\.',t)
  if trg:
    tt=trg.group(1)
    if re.search(r'\b(you|You)\b[^.]{0,30}\b(roll|attempt|are about to)',tt):
      for x in SK+SAVES+['Perception']:
        if re.search(r'\b'+x+r'\b(?=[^.]{0,60}\b(check|save|saving throw))',tt): add(x)
  # target saves against your DC: '(basic) Reflex save using/against your … DC'
  for m in re.finditer(r'\b(basic\s+)?(Fortitude|Reflex|Will)\s+(save|saves|saving throw)\b[^.]{0,30}\b(using|against|with a DC equal to)\s+your\b',t):
    x=m.group(2).lower()
    if not any(y['s']==x for y in tgt): tgt.append({'b':bool(m.group(1)),'s':x})
  # own saves written out
  for s in SAVES:
    for m in re.finditer(r'\b(attempt|attempts|roll|rolls|succeed at|fail)\s+(a|an|your|the)?\s*(basic\s+)?'+s+r'\s+save',t,re.I):
      pre=t[max(0,m.start()-60):m.start()]
      if re.search(r'\b(you|You)\s+(must\s+|can\s+|then\s+)?$',pre): add(s)
      elif re.search(r'(target|creature|enemy|foe|it|they|each|that)\s+(must\s+|can\s+)?$',pre,re.I): 
        b=bool(m.group(3))
        if not any(x['s']==s.lower() for x in tgt): tgt.append({'b':b,'s':s.lower()})
  # skill actions you perform (not ones a 'use <Skill> to …' phrase or a 'can't' phrase redirects)
  skip=[(m.start(),t.find('.',m.end()) if t.find('.',m.end())>0 else len(t)) for m in re.finditer(r'\buse\s+(your\s+)?('+'|'.join(SK+['Perception'])+r')\b',t,re.I)]
  def sentence(i):
    a0=t.rfind('.',0,i)+1;b0=t.find('.',i);return t[a0:(b0 if b0>0 else len(t))]
  REDIR=re.compile(r'\b(instead of|in place of)\s+(a\s+|an\s+|your\s+)?('+'|'.join(SK+['Perception'])+r')\b|SKILLAS|\busing\s+(your\s+)?('+'|'.join(SK)+r')\b')
  redir=set()
  for a,s in ACT.items():
    for m in re.finditer(r'\b'+re.escape(a)+r'\b',t):
      if REDIR.search(sentence(m.start())): redir.add(a)
  for a,s in ACT.items():
    if not s or a in redir: continue
    forms=[a,a+'s']+([] if a in ('Craft','Pilot','Perform') else [a+'ing',a[:-1]+'ing' if a.endswith('e') else a,a+a[-1]+'ing'])
    for m in re.finditer(r'\b('+'|'.join(map(re.escape,forms))+r')\b(?!\s+(SKILLAS|Shot|Strike))',t):
      if a in ('Lie','Request','Track','Perform','Craft','Repair','Swim','Climb','Hide','Pilot','Drive','Trip','Steal','Balance','Seek','Escape','Squeeze') and not re.search(r'[A-Z]',t[m.start()]):continue
      if any(a0<=m.start()<=b0 for a0,b0 in skip):continue
      sent=t[max(t.rfind('.',0,m.start())+1,0):m.start()]
      if re.search(r'\b(bonus|penalty)\s+(to|on)\b',sent) or OTHER.search(sent) or re.match(r'\s+against you\b',t[m.end():m.end()+15]): continue
      pre=t[max(0,m.start()-60):m.start()]
      if NEG.search(pre): continue
      if re.search(r'(target|creature|enemy|foe|ally|someone)\s+(\w+\s+){0,2}$',pre,re.I) and not re.search(r'\byou\b',pre[-30:],re.I):continue
      add(s);break
  for m in re.finditer(r'SKILLAS\[(\w+)\]',t): add(m.group(1))
  if re.search(r'to (your )?initiative rolls?',t,re.I): add('Perception')
  seen=set();tgt=[x for x in tgt if not (x['s'] in seen or seen.add(x['s']))]
  OV={'Feign Death':[],'Swift Sneak':['Stealth'],'Charming Liar':['Deception'],'Unified Theory':['Arcana'],'Streetwise':['Society'],'Communal Crafting':['Crafting']}
  if d['name'] in OV: sk=OV[d['name']]
  return sk,tgt

# ---- compare with the current featx.json and write the new one ----
import json,re
s=open('src/index.html',encoding='utf-8').read()
i=s.find('"FT":');j=s.find('],"BG":',i);FT=json.loads(s[i+5:j+1])
old=json.load(open('src/data/featx.json'))
new={};miss=[];ch=[]
for f in FT:
  d=IDX.get(norm(f['n']))
  if not d: miss.append(f['n']);continue
  sk,tg=rolls(d)
  o=old.get(f['n'],{'dm':[],'fl':[],'sk':[],'sv':[]})
  if f['n']=='Canny Acumen': sk=o['sk']
  if f['n'] in ('Death Blossom','Scattering Fire') and not tg: tg=o['sv']
  n={'dm':o['dm'],'fl':o['fl'],'sk':sk,'sv':tg}
  if n['sk'] or n['sv'] or n['dm'] or n['fl']: new[f['n']]=n
  if set(o['sk'])!=set(sk) or sorted(map(str,o['sv']))!=sorted(map(str,tg)):
    ch.append((f['n'],o['sk'],sk,o['sv'],tg))
print('missing',len(miss),miss[:10]);print('changed',len(ch),'new total',len(new))
json.dump(new,open('src/data/featx.json','w',encoding='utf-8'),ensure_ascii=False,separators=(',',':'))
for c in ch: print(c[0],'|',c[1],'->',c[2], '| sv',[x['s'] for x in c[3]],'->',[x['s'] for x in c[4]])

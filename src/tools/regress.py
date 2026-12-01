"""Regression check for the sheet.

Loads src/index.html in headless Chrome, builds a fixed set of test characters
(Whiskar Silverfang plus several per class, levels 1-20, varied ancestries, gear
and feats), and records for each one:
  - calc() output (every number the sheet works out)
  - the visible text of every tab, Print, and the Word export's document.xml
Usage:
  python3 tools/regress.py snap  baseline.json   # save a snapshot
  python3 tools/regress.py diff  baseline.json   # compare the current build to it
Run from src/ after `python3 build.py`.
"""
import json, sys, pathlib, difflib
from playwright.sync_api import sync_playwright

ROOT = pathlib.Path(__file__).resolve().parent.parent
PAGE = (ROOT / 'index.html').as_uri()

JS = r"""
async () => {
  const out = {};
  let blob = null; const oc = URL.createObjectURL; URL.createObjectURL = b => { blob = b; return 'blob:x' };
  const oclick = HTMLAnchorElement.prototype.click; HTMLAnchorElement.prototype.click = function () {};
  const ANCS = Object.keys(ANC), CLASSES = Object.keys(CLS);
  const HES = a => HE.filter(h => h.anc === a).map(h => h.n);
  const mk = (i, cls, L) => {
    const c = blank(); c.id = 'T' + i; c.upd = 0;
    const a = ANCS[i % ANCS.length], subs = Object.keys(CLS[cls].sub.opts);
    Object.assign(c, {name: 'Test ' + i, level: L, ancestry: a, heritage: HES(a)[i % Math.max(1, HES(a).length)] || '',
      cls, sub: subs[i % subs.length], background: BG[(i * 7) % BG.length].n, credits: 5000 + i,
      l1: ['Str', 'Dex', 'Con', 'Int'].map((x, j) => ATTRS[(i + j) % 6])});
    c.bgPick = (BG[(i * 7) % BG.length].boosts || [])[0] || ''; c.bgFree = ATTRS[(i + 3) % 6];
    c.ancFree = [ATTRS[(i + 1) % 6]];
    [5, 10, 15, 20].forEach((lv, j) => { c.lv[lv] = [0, 1, 2, 3].map(k => ATTRS[(i + j + k) % 6]) });
    const arm = A[(i * 3) % A.length]; c.armor = arm.n;
    const ws = [W[(i * 5) % W.length], W[(i * 11 + 3) % W.length]];
    c.weapons = [{n: 'Fist', pot: 0, str: 0}].concat(ws.map(w => { const gt = grades('w', w.n); return {n: w.n, pot: 0, str: 0, grade: gt ? gt[Math.min(i % 3, gt.length - 1)][0] : ''} }));
    c.gear = [G[(i * 13) % G.length], G[(i * 17 + 5) % G.length], G[(i * 19 + 9) % G.length]].map(g => ({n: g.n, qty: 1 + (i % 3), bulk: g.bulk || '', note: '', eq: true, inv: true}));
    c.skills = {}; SKILLS.forEach(([s], j) => { if ((i + j) % 3 === 0) c.skills[s] = 1 + ((i + j) % (L >= 7 ? 3 : 2)) });
    // fill every feat slot with the first feat that fits (deterministic)
    const R = calc(c);
    featSlots(c).forEach((s, j) => { const fits = FT.filter(f => featFits(f, s, c)); if (fits.length) c.feats[s.id] = fits[(i + j) % fits.length].n });
    if (CLS[cls].caster) { const tr = (CLS[cls].sub.opts[c.sub].trad || '').charAt(0);
      const pool = SP.filter(s => (s.trad || '').includes(tr));
      c.spells.cantrips = pool.filter(s => s.t === 'C').slice(i % 3, i % 3 + 5).map(s => s.n);
      for (let r = 1; r <= Math.ceil(L / 2); r++) c.spells.rep[r] = pool.filter(s => s.t !== 'C' && s.r === r).slice(0, 3).map(s => s.n); }
    c.resList = [{k: 'Resistance', t: 'Fire', v: 5}]; c.condList = [{n: 'Frightened', v: 2}];
    return norm(c);
  };
  const chars = [whiskar()]; chars[0].id = 'W0'; chars[0].upd = 0;
  let i = 1;
  CLASSES.forEach(cl => [1, 3, 7, 12, 20].forEach(L => chars.push(mk(i++, cl, L))));
  const strip = o => JSON.parse(JSON.stringify(o, (k, v) => typeof v === 'function' ? undefined : v));
  const tabsList = ['build', 'sheet', 'feats', 'spells', 'sessions', 'comp'];
  chars.forEach(c => {
    store.chars[c.id] = c; store.cur = c.id;
    const rec = {calc: strip(calc(c)), tabs: {}};
    tabsList.forEach(t => { tab = t; ctab = 'weapons'; cq = ''; cf = ''; renderNow(); rec.tabs[t] = document.getElementById('main').innerText });
    rec.top = document.getElementById('top') ? document.getElementById('top').innerText : '';
    const pr = document.getElementById('print'); rec.print = pr ? pr.textContent : '';
    out[c.id] = rec;
  });
  for (const c of chars) { store.cur = c.id; blob = null; try { await exportDocx() } catch (e) { out[c.id].word = 'ERROR ' + e }
    if (blob) { const s = new TextDecoder().decode(await blob.arrayBuffer()); const m = s.match(/<w:body>[\s\S]*?<\/w:body>/); out[c.id].word = m ? m[0].replace(/<w:p[ >]/g, '\n$&').replace(/<[^>]+>/g, ' ').replace(/ +/g, ' ') : 'NO BODY' } }
  URL.createObjectURL = oc; HTMLAnchorElement.prototype.click = oclick;
  return out;
}
"""

def run():
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
        pg = b.new_page(viewport={'width': 1300, 'height': 900})
        errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        pg.goto(PAGE); pg.wait_for_timeout(800)
        res = pg.evaluate("src => window.__sheetEval(src)", JS)
        b.close()
    return res, errs

BOOKS_JS = r"""
() => {
  // inject a fake second book and check the Books filter end to end
  const R = [], ok = (n, v) => R.push((v ? 'PASS ' : 'FAIL ') + n);
  ANC.Testling = Object.assign({}, ANC.Human, {src: 'GA'});
  HE.push({anc: 'testling', n: 'Test Heritage', sum: 'x', src: 'GA'});
  BG.push({n: 'Test Background', boosts: ['Str'], skill: 'Athletics', lore: '', feat: '', src: 'GA'});
  FT.push({n: 'Test Feat', l: 1, tr: 'General', act: '', pre: '', sum: 'x', src: 'GA'});
  SP.push({n: 'Test Spell', t: 'C', r: 1, trad: 'ADOP', act: '2', range: '', area: '', df: '', sum: 'x', src: 'GA'});
  G.push({n: 'Test Gadget', cat: 'Adventuring Gear', sub: '', tr: '', use: '', bulk: 'L', price: '5', lvl: '0', sum: 'x', src: 'GA'});
  SRC_AV = null;
  const c = norm(blank()); c.id = 'BK'; c.level = 3; c.cls = 'Mystic'; c.sub = 'Akashic'; store.chars.BK = c; store.cur = 'BK';
  const txt = t => { tab = t; renderNow(); return document.getElementById('main').innerHTML };
  ok('Books row shows with 2 books', txt('build').includes('data-srcbk="GA"'));
  ok('Testling in ancestry list (on)', txt('build').includes('>Testling<'));
  ok('Test Background listed (on)', txt('build').includes('>Test Background<'));
  ctab = 'gear'; cq = 'test gadget'; ok('Compendium shows GA gear (on)', txt('comp').includes('Test Gadget') && txt('comp').includes('srct'));
  ok('Feat picker shows GA feat (on)', featPickHTML(c, featSlots(c).find(s => s.t === 'General').id).includes('Test Feat'));
  ok('Spells cantrip list has GA spell (on)', txt('spells').includes('Test Spell'));
  c.srcOff = ['GA'];
  ok('Testling hidden (off)', !txt('build').includes('>Testling<'));
  ok('Test Background hidden (off)', !txt('build').includes('>Test Background<'));
  ok('Compendium hides GA gear (off)', !txt('comp').includes('Test Gadget'));
  ok('Feat picker hides GA feat (off)', !featPickHTML(c, featSlots(c).find(s => s.t === 'General').id).includes('Test Feat'));
  ok('Spells list hides GA spell (off)', !txt('spells').includes('Test Spell'));
  c.ancestry = 'Testling'; c.background = 'Test Background';
  const gid = featSlots(c).find(s => s.t === 'General'); if (gid) c.feats[gid.id] = 'Test Feat';
  const b = txt('build');
  ok('Kept ancestry still selected + Source off tag', b.includes('>Testling<') && b.includes('Source off: Galactic Ancestries'));
  ok('Kept background still listed', b.includes('>Test Background<'));
  ok('Calc still works with off-book ancestry', calc(c).hpMax > 0);
  c.srcOff = []; ok('Tag gone when book back on', !txt('build').includes('class="srcoff"'));
  ok('Old save without srcOff loads', (() => { const o = JSON.parse(JSON.stringify(c)); delete o.srcOff; return Array.isArray(norm(o).srcOff) })());
  // class features
  const s = norm(blank()); s.id = 'CF'; s.cls = 'Soldier'; s.level = 7; store.chars.CF = s; store.cur = 'CF';
  ok('Soldier 7 lists Tough as Nails, not Armor Mastery', clsFeats(s).some(f => f.n === 'Tough as Nails') && !clsFeats(s).some(f => f.n === 'Armor Mastery'));
  ok('Sheet shows class feature with details link', txt('sheet').includes('data-info="cfeat" data-n="Tough as Nails"'));
  ok('Details popup has full text', infoHTML('cfeat', 'Tough as Nails').includes('master'));
  ok('Every class has features', Object.keys(CLS).every(k => (CF[k] || []).length > 10));
  // weapon familiarity: a mystic is trained in simple weapons only
  const v = norm(blank()); v.id = 'VF'; v.ancestry = 'Vesk'; v.cls = 'Mystic'; v.sub = 'Healing'; v.level = 1; store.chars.VF = v; store.cur = 'VF';
  const rOf = n => strike(v, calc(v), {n}).r;
  ok('Mystic untrained with Doshko (no feat)', rOf('Doshko') === 0);
  const aslot = featSlots(v).find(x => x.t === 'Ancestry'); v.feats[aslot.id] = 'Vesk Weapon Familiarity';
  ok('Vesk Weapon Familiarity: Doshko trained', rOf('Doshko') === 1);
  ok('Vesk Weapon Familiarity: Plasma Doshko trained', rOf('Plasma Doshko') === 1);
  ok('Vesk Weapon Familiarity: Plasma Sword still untrained', rOf('Plasma Sword') === 0);
  ok('Familiarity note on Strike', strike(v, calc(v), {n: 'Doshko'}).notes.some(x => /Familiar/.test(x.t)));
  v.ancestry = 'Kasatha'; v.feats[aslot.id] = 'Kasathan Weapon Familiarity';
  ok('Kasathan Weapon Familiarity: Dueling Sword trained', rOf('Dueling Sword') === 1);
  ok('Kasathan Weapon Familiarity: Doshko untrained', rOf('Doshko') === 0);
  v.ancestry = 'Human'; v.feats[aslot.id] = 'Unconventional Weaponry'; v.featOpt = {'Unconventional Weaponry': ['Plasma Sword']};
  ok('Unconventional Weaponry: chosen Plasma Sword trained', rOf('Plasma Sword') === 1 && rOf('Dueling Sword') === 0);
  tab = 'sheet'; renderNow(); ok('Unconventional Weaponry choice dropdown on Sheet', document.getElementById('main').innerHTML.includes('featOpt.Unconventional Weaponry.0'));
  return R;
}
"""

def books():
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
        pg = b.new_page(); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        pg.goto(PAGE); pg.wait_for_timeout(800)
        r = pg.evaluate("src => window.__sheetEval(src)", BOOKS_JS); b.close()
    print('\n'.join(r)); print('errors:', errs or 0)

def main():
    if sys.argv[1] == 'books': return books()
    mode, path = sys.argv[1], sys.argv[2]
    res, errs = run()
    if errs: print('PAGE ERRORS:', *errs, sep='\n  ')
    if mode == 'snap':
        json.dump(res, open(path, 'w'), indent=0, sort_keys=True); print('saved', len(res), 'characters'); return
    base = json.load(open(path)); bad = 0
    for cid, rec in base.items():
        cur = res.get(cid)
        if not cur: print(cid, 'MISSING'); bad += 1; continue
        a = json.dumps(rec['calc'], sort_keys=True, indent=0).splitlines(); b2 = json.dumps(cur['calc'], sort_keys=True, indent=0).splitlines()
        if a != b2:
            bad += 1; print(f'== {cid} calc differs'); print('\n'.join(list(difflib.unified_diff(a, b2, lineterm='', n=0))[:40]))
        for part in ['top', 'print', 'word'] + [f'tabs.{t}' for t in rec['tabs']]:
            g = lambda r: r['tabs'][part[5:]] if part.startswith('tabs.') else r.get(part, '')
            if g(rec) != g(cur):
                bad += 1; d = list(difflib.unified_diff(g(rec).splitlines(), g(cur).splitlines(), lineterm='', n=0))
                print(f'== {cid} {part} differs ({len(d)} diff lines)'); print('\n'.join(d[:30]))
    print('DIFFERENCES:', bad, '| errors:', len(errs))

if __name__ == '__main__':
    main()

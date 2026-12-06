"""Build the installable web app (PWA). Run build.py first; this reads src/index.html and writes the site to the repository root. _config.yml (repo root) limits what GitHub Pages publishes."""
import hashlib, json, pathlib, shutil
from PIL import Image, ImageDraw, ImageFont
import os
HERE = pathlib.Path(__file__).parent
SRC = pathlib.Path(os.environ.get('SF_SRC', HERE/'index.html')); OUT = pathlib.Path(os.environ.get('SF_OUT', HERE.parent))
OUT.mkdir(exist_ok=True); (OUT/'icons').mkdir(exist_ok=True)
html = SRC.read_text(encoding='utf-8')
ver = hashlib.sha1(html.encode()).hexdigest()[:10]
head = '''<link rel="manifest" href="manifest.webmanifest">
<meta name="theme-color" content="#0a1224">
<meta name="apple-mobile-web-app-capable" content="yes">
<meta name="mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-status-bar-style" content="black-translucent">
<meta name="apple-mobile-web-app-title" content="SF2e Sheet">
<link rel="icon" href="icons/icon-192.png">
<link rel="apple-touch-icon" href="icons/apple-touch-icon.png">
</head>'''
body = '''<script>
if('serviceWorker' in navigator){addEventListener('load',()=>navigator.serviceWorker.register('sw.js').catch(()=>{}))}
if(navigator.storage&&navigator.storage.persist){navigator.storage.persisted().then(p=>p||navigator.storage.persist()).catch(()=>{})}
</script>
</body>'''
html = html.replace('</head>', head, 1)
i = html.rfind('</body>'); html = html[:i] + body + html[i+7:]
(OUT/'index.html').write_text(html, encoding='utf-8')
(OUT/'manifest.webmanifest').write_text(json.dumps({
  "name": "Starfinder 2e Character Sheet", "short_name": "SF2e Sheet",
  "description": "Build, track and roll Starfinder Second Edition characters. Works offline.",
  "start_url": "./", "scope": "./", "display": "standalone",
  "background_color": "#0a1224", "theme_color": "#0a1224",
  "icons": [{"src": "icons/icon-192.png", "sizes": "192x192", "type": "image/png"},
            {"src": "icons/icon-512.png", "sizes": "512x512", "type": "image/png"},
            {"src": "icons/icon-maskable-512.png", "sizes": "512x512", "type": "image/png", "purpose": "maskable"}]
}, indent=2), encoding='utf-8')
(OUT/'sw.js').write_text(f'''// Offline cache for the SF2e sheet. Bumping VERSION ships an update.
const VERSION='sf2e-{ver}';
const FILES=['./','index.html','manifest.webmanifest','icons/icon-192.png','icons/icon-512.png','icons/apple-touch-icon.png'];
self.addEventListener('install',e=>{{e.waitUntil(caches.open(VERSION).then(c=>c.addAll(FILES)).then(()=>self.skipWaiting()))}});
self.addEventListener('activate',e=>{{e.waitUntil(caches.keys().then(ks=>Promise.all(ks.filter(k=>k!==VERSION).map(k=>caches.delete(k)))).then(()=>self.clients.claim()))}});
self.addEventListener('fetch',e=>{{const r=e.request;if(r.method!=='GET')return;
 if(r.mode==='navigate'){{e.respondWith(fetch(r).then(res=>{{const cp=res.clone();caches.open(VERSION).then(c=>c.put('index.html',cp));return res}}).catch(()=>caches.match('index.html')));return}}
 const u=new URL(r.url);
 // Firebase SDK files are versioned, so cache them for offline use; never touch sign-in or database traffic
 if(u.origin!==location.origin){{if((u.hostname==='www.gstatic.com'&&u.pathname.startsWith('/firebasejs/'))||(u.hostname==='cdnjs.cloudflare.com'&&u.pathname.startsWith('/ajax/libs/pdf-lib/'))||(u.hostname==='cdn.jsdelivr.net'&&(u.pathname.startsWith('/npm/html2canvas-pro@')||u.pathname.startsWith('/npm/pdf-lib@')))||(u.hostname==='unpkg.com'&&u.pathname.startsWith('/html2canvas-pro@')))e.respondWith(caches.match(r).then(m=>m||fetch(r).then(res=>{{const cp=res.clone();caches.open(VERSION).then(c=>c.put(r,cp));return res}})));return}}
 e.respondWith(caches.match(r).then(m=>m||fetch(r)))}});
''', encoding='utf-8')
# icons: dark disc, cyan orbit ring, "SF" monogram
def icon(size, pad=0.0, path=None):
    S=size*4; im=Image.new('RGBA',(S,S),(10,18,36,255)); d=ImageDraw.Draw(im)
    m=int(S*(0.12+pad)); d.ellipse([m,m,S-m,S-m],outline=(56,212,255,255),width=int(S*0.035))
    d.ellipse([int(S*(0.70-pad/2)),int(S*(0.18+pad)),int(S*(0.82-pad/2)),int(S*(0.30+pad))],fill=(255,170,60,255))
    try: f=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',int(S*(0.30-pad*0.6)))
    except Exception: f=ImageFont.load_default()
    t='SF'; b=d.textbbox((0,0),t,font=f); d.text(((S-b[2]-b[0])/2,(S-b[3]-b[1])/2-b[1]*0.1),t,font=f,fill=(230,244,255,255))
    im.resize((size,size),Image.LANCZOS).save(path)
icon(192,path=OUT/'icons/icon-192.png'); icon(512,path=OUT/'icons/icon-512.png')
icon(512,pad=0.08,path=OUT/'icons/icon-maskable-512.png'); icon(180,path=OUT/'icons/apple-touch-icon.png')
# GitHub Pages runs Jekyll so _config.yml can keep README, docs/ and src/ off the site
if (OUT/'.nojekyll').exists(): (OUT/'.nojekyll').unlink()
print('built', ver, sorted(p.name for p in OUT.rglob('*') if p.is_file()))

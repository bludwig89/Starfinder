// Offline cache for the SF2e sheet. Bumping VERSION ships an update.
const VERSION='sf2e-80b20e4d1f';
const FILES=['./','index.html','manifest.webmanifest','icons/icon-192.png','icons/icon-512.png','icons/apple-touch-icon.png'];
self.addEventListener('install',e=>{e.waitUntil(caches.open(VERSION).then(c=>c.addAll(FILES)).then(()=>self.skipWaiting()))});
self.addEventListener('activate',e=>{e.waitUntil(caches.keys().then(ks=>Promise.all(ks.filter(k=>k!==VERSION).map(k=>caches.delete(k)))).then(()=>self.clients.claim()))});
self.addEventListener('fetch',e=>{const r=e.request;if(r.method!=='GET')return;
 if(r.mode==='navigate'){e.respondWith(fetch(r).then(res=>{const cp=res.clone();caches.open(VERSION).then(c=>c.put('index.html',cp));return res}).catch(()=>caches.match('index.html')));return}
 const u=new URL(r.url);
 // Firebase SDK files are versioned, so cache them for offline use; never touch sign-in or database traffic
 if(u.origin!==location.origin){if((u.hostname==='www.gstatic.com'&&u.pathname.startsWith('/firebasejs/'))||(u.hostname==='cdnjs.cloudflare.com'&&u.pathname.startsWith('/ajax/libs/pdf-lib/'))||(u.hostname==='cdn.jsdelivr.net'&&(u.pathname.startsWith('/npm/html2canvas-pro@')||u.pathname.startsWith('/npm/pdf-lib@')))||(u.hostname==='unpkg.com'&&u.pathname.startsWith('/html2canvas-pro@')))e.respondWith(caches.match(r).then(m=>m||fetch(r).then(res=>{const cp=res.clone();caches.open(VERSION).then(c=>c.put(r,cp));return res})));return}
 e.respondWith(caches.match(r).then(m=>m||fetch(r)))});

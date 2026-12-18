// Mafo — mode hors-ligne. Changer VERSION à chaque mise à jour de l'appli.
const VERSION = 'mafo-2026-12-18j';
const CORE = [
  './', 'index.html', 'manifest.webmanifest',
  'images/icon-180.png', 'images/icon-192.png', 'images/icon-512.png', 'images/mafo-logo.webp', 'images/mussima-symbole.webp',
  'fonts/lora-latin-500-normal.woff2', 'fonts/lora-latin-600-normal.woff2', 'fonts/lora-latin-700-normal.woff2',
  'fonts/nunito-sans-latin-400-normal.woff2', 'fonts/nunito-sans-latin-600-normal.woff2', 'fonts/nunito-sans-latin-700-normal.woff2',
  'images/R02.jpg','images/R03.jpg','images/R04.jpg',
  'images/sj/bouffees.webp','images/sj/sommeil.webp','images/sj/humeur.webp','images/sj/fatigue.webp','images/sj/poids.webp','images/sj/intimite.webp','images/sj/douleurs.webp','images/sj/regles.webp',
  'images/R07.jpg','images/R08.jpg','images/R09.jpg','images/R10.jpg','images/R11.jpg'
];
const AUDIO = 'mafo-audio-v2';

self.addEventListener('install', e => {
  e.waitUntil(caches.open(VERSION).then(c => c.addAll(CORE)).then(() => self.skipWaiting()));
});
self.addEventListener('activate', e => {
  e.waitUntil(caches.keys().then(keys => Promise.all(keys.filter(k => k !== VERSION && k !== AUDIO).map(k => caches.delete(k)))).then(() => self.clients.claim()));
});
self.addEventListener('fetch', e => {
  const req = e.request;
  if (req.method !== 'GET') return;
  const url = new URL(req.url);
  if (url.origin !== location.origin) return;
  // Audios : gardés après la première écoute (les lectures par plage sont servies depuis la copie complète)
  if (url.pathname.includes('/audio/')) {
    e.respondWith(caches.open(AUDIO).then(async c => {
      const hit = await c.match(url.pathname);
      if (hit) {
        const range = req.headers.get('range');
        if (!range) return hit;
        const buf = await hit.arrayBuffer();
        const m = /bytes=(\d+)-(\d*)/.exec(range);
        const start = +m[1], end = m[2] ? +m[2] : buf.byteLength - 1;
        return new Response(buf.slice(start, end + 1), {status: 206, headers: {
          'Content-Type': 'audio/mpeg', 'Content-Range': `bytes ${start}-${end}/${buf.byteLength}`, 'Content-Length': String(end - start + 1), 'Accept-Ranges': 'bytes'}});
      }
      fetch(url.pathname).then(r => { if (r.ok && r.status === 200) c.put(url.pathname, r); }).catch(() => {});
      return fetch(req);
    }));
    return;
  }
  // Page : réseau d'abord (pour recevoir les mises à jour), copie hors-ligne sinon
  if (req.mode === 'navigate') {
    const page = /\/index(-[a-z]{2})?\.html$/.test(url.pathname) ? url.pathname.split('/').pop() : 'index.html';
    e.respondWith(fetch(req).then(r => { const cp = r.clone(); caches.open(VERSION).then(c => c.put(page, cp)); return r; })
      .catch(() => caches.match(page).then(h => h || caches.match('index.html'))));
    return;
  }
  // Agenda : toujours depuis le réseau (l'appli garde sa propre copie)
  if (url.pathname.endsWith('/agenda.json')) return;
  // Le reste : copie hors-ligne d'abord
  e.respondWith(caches.match(req).then(hit => hit || fetch(req).then(r => {
    if (r.ok) { const cp = r.clone(); caches.open(VERSION).then(c => c.put(req, cp)); }
    return r;
  })));
});

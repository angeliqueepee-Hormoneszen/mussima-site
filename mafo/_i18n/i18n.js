// Mafo multilingue
//   node i18n.js extract           -> liste les textes français à traduire (strings.json)
//   node i18n.js check <lang>      -> liste les traductions manquantes ou dont les balises HTML diffèrent
//   node i18n.js build [lang ...]  -> génère ../app/index-<lang>.html et ../app/manifest-<lang>.webmanifest
// Source : ../app/index.html (français). Traductions : <lang>.json  { "texte français": "traduction" }
// Prérequis : npm install (acorn, acorn-walk)
const fs = require('fs'), path = require('path');
const acorn = require('acorn'), walk = require('acorn-walk');
const DIR = __dirname, APP = path.join(DIR, '..', 'app');
const SRC = path.join(APP, 'index.html');

const LANGS = {
  fr: { name: 'Français', locale: 'fr-FR' },
  en: { name: 'English', locale: 'en-GB' },
  pt: { name: 'Português', locale: 'pt-PT' },
  es: { name: 'Español', locale: 'es-ES' },
  sw: { name: 'Kiswahili', locale: 'sw-KE' },
  ha: { name: 'Hausa', locale: 'ha-NG' },
  mg: { name: 'Malagasy', locale: 'mg-MG' },
  am: { name: 'አማርኛ', locale: 'am-ET' },
  so: { name: 'Soomaali', locale: 'so-SO' },
  ar: { name: 'العربية', locale: 'ar-u-nu-latn', dir: 'rtl' },
};

// property keys whose values are codes, not text
const SKIPKEYS = new Set(['id', 'c', 'ch', 'w', 'x', 'k', 'pic', 'ph', 'lvl', 'type', 'kw', 'img', 'src', 'href', 'lien', 'url', 'col', 'th', 'ic', 'icon', 'min', 'tz', 'key']);
const RTL_CSS = [
  'body,button,input,textarea,select{font-family:"Noto Naskh Arabic","Noto Sans Arabic","Geeza Pro","Segoe UI",Tahoma,sans-serif}',
  'h1,h2,h3,.gstm,.day b{font-family:"Noto Naskh Arabic","Noto Sans Arabic","Geeza Pro",Tahoma,serif}',
  'body{line-height:1.7}',
  '.ep,.opt,.fi,.dom button,.rc,.lgm button,.rd td,.rd th{text-align:right}',
  '.rd .call{border-left:1px solid var(--line);border-right:4px solid var(--o)}',
  '.rd blockquote{padding:0 14px 0 0;border-left:0;border-right:3px solid var(--sage)}',
  '.rd ul,.src ul{padding-left:0;padding-right:20px}',
  '.legend i{margin-right:0;margin-left:4px}',
  'details.ess small{margin-left:0;margin-right:36px}',
  '.mini{padding:8px 14px 8px 10px}',
  '.renm{float:left;margin:0 10px 6px 0}',
  '.lgbtn,.lgm{right:auto;left:14px}',
  'input[type=email],input[type=tel],a[href^="mailto:"],a[href^="tel:"]{direction:ltr;unicode-bidi:plaintext}'
].join('');
const PROTECT = new Set(['Consulter', 'Surveiller', 'Optionnel']);

const stripTags = s => s.replace(/<[^>]*>/g, ' ');
function isText(v) {
  if (!v || !/[A-Za-zÀ-ÿ]/.test(v)) return false;
  const t = stripTags(v).replace(/&[a-z]+;/g, ' ').trim();
  if (!/[A-Za-zÀ-ÿ]{2,}/.test(t)) return false;
  if (/^\s+[a-zà-ÿ]{2,}[a-zà-ÿ ]*$/.test(v)) return true;                // ' jours', ' fiche' : words glued to numbers
  if (/^(https?:|mailto:|tel:|data:|#|\.\/|images\/|audio\/|fonts\/)/.test(t)) return false;
  if (/^[a-z0-9_\-\.\/:]+$/.test(t)) return false;                 // identifiers, paths
  if (/^[\w\-]+(\s+[\w\-]+)*$/.test(t) && !/[A-ZÀ-ÿ]/.test(t) && !/\s/.test(t)) return false;
  if (/^[MmLlHhVvCcSsQqTtAaZz0-9\s,.\-]+$/.test(t) && /\d/.test(t)) return false;      // svg path data
  if (/^(var\(|[a-z\-]+:\s*[^ ]+;?)+$/.test(t)) return false;           // css
  if (/^[a-z]+(\s[a-z\-]+)*$/.test(t) && t.split(/\s+/).every(w => /^[a-z]+(-[a-z0-9]+)*$/.test(w)) && !/[éèêàâùûôîïç]/.test(t)) {
    // lowercase words only: class lists like "btn btn-p" vs real lowercase text
    const fr = /\b(le|la|les|des|une?|et|de|du|pour|avec|vos?|votre|dans|sur|pas|plus|en)\b/;
    if (!fr.test(t)) return false;
  }
  return true;
}

function scripts(html) {
  const out = [], re = /<script\b[^>]*>([\s\S]*?)<\/script>/g; let m;
  while ((m = re.exec(html))) out.push({ start: m.index + m[0].indexOf('>') + 1, code: m[1], tag: m[0].slice(0, m[0].indexOf('>') + 1) });
  return out;
}

function collect(html) {
  const segs = [];
  // ---- JS
  for (const sc of scripts(html)) {
    if (/type="application\/ld\+json"/.test(sc.tag) || !sc.code.trim()) continue;
    let ast;
    try { ast = acorn.parse(sc.code, { ecmaVersion: 'latest', sourceType: 'script' }); } catch (e) { console.error('parse error', e.message); continue; }
    walk.fullAncestor(ast, (node, st, anc) => {
      const parent = anc[anc.length - 2];
      if (node.type === 'Literal' && typeof node.value === 'string') {
        if (parent && parent.type === 'Property' && parent.key === node) return;            // object key
        if (parent && parent.type === 'Property' && parent.value === node) {
          const k = parent.key.name || parent.key.value;
          if (SKIPKEYS.has(k)) return;
        }
        if (parent && parent.type === 'BinaryExpression' && /^[!=]==?$/.test(parent.operator)) return;
        if (parent && parent.type === 'SwitchCase') return;
        if (PROTECT.has(node.value) && parent && parent.type === 'ArrayExpression') return;
        if (parent && parent.type === 'CallExpression' && parent.callee && parent.callee.property &&
            /^(getElementById|querySelector|querySelectorAll|getItem|setItem|removeItem|addEventListener|toggle|add|remove|contains|setAttribute|getAttribute|closest|matchMedia|toLocaleDateString|toLocaleString|toLocaleTimeString)$/.test(parent.callee.property.name)) return;
        if (!isText(node.value)) return;
        segs.push({ kind: 'js', start: sc.start + node.start, end: sc.start + node.end, value: node.value, quote: sc.code[node.start] });
      } else if (node.type === 'TemplateElement') {
        const v = node.value.cooked;
        if (!isText(v)) return;
        segs.push({ kind: 'tpl', start: sc.start + node.start, end: sc.start + node.end, value: v });
      }
    });
  }
  // ---- HTML outside scripts/styles
  const mask = html.replace(/<script\b[\s\S]*?<\/script>|<style\b[\s\S]*?<\/style>|<!--[\s\S]*?-->/g, m => ' '.repeat(m.length));
  const tagRe = /<[^>]+>/g; let pos = 0, m;
  const pushText = (a, b) => {
    const raw = html.slice(a, b);
    if (!raw.trim() || mask.slice(a, b) !== raw) return;
    const lead = raw.length - raw.trimStart().length, trail = raw.length - raw.trimEnd().length;
    const val = decode(raw.trim());
    if (!isText(val)) return;
    segs.push({ kind: 'html', start: a + lead, end: b - trail, value: val });
  };
  while ((m = tagRe.exec(mask))) {
    pushText(pos, m.index);
    const tag = html.slice(m.index, m.index + m[0].length);
    const ar = /\b(alt|title|aria-label|placeholder|content|data-tip)="([^"]*)"/g; let a;
    while ((a = ar.exec(tag))) {
      if (a[1] === 'content' && !/name="(description|apple-mobile-web-app-title)"|property="og:(title|description)"/.test(tag)) continue;
      const val = decode(a[2]);
      if (!isText(val)) continue;
      const s = m.index + a.index + a[0].indexOf('"') + 1;
      segs.push({ kind: 'attr', start: s, end: s + a[2].length, value: val });
    }
    pos = m.index + m[0].length;
  }
  return segs.sort((x, y) => x.start - y.start);
}

const decode = s => s.replace(/&nbsp;/g, ' ').replace(/&amp;/g, '&').replace(/&lt;/g, '<').replace(/&gt;/g, '>').replace(/&quot;/g, '"').replace(/&#39;/g, "'").replace(/&rsquo;/g, '’');
const encText = s => s.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
const encAttr = s => encText(s).replace(/"/g, '&quot;');
function encJs(v, q) {
  let s = v.replace(/\\/g, '\\\\').replace(/\n/g, '\\n').replace(/\r/g, '\\r').replace(/\u2028/g, '\\u2028').replace(/\u2029/g, '\\u2029');
  s = s.split(q).join('\\' + q);
  if (q !== '"' ) s = s.replace(/<\/script/gi, '<\\/script');
  return q + s + q;
}
const encTpl = v => v.replace(/\\/g, '\\\\').replace(/`/g, '\\`').replace(/\$\{/g, '\\${');

const tags = s => (s.match(/<\/?[a-zA-Z][^>]*>/g) || []).map(t => t.replace(/\s(alt|title|aria-label|placeholder)="[^"]*"/g, ''));

function load(lang) {
  const f = path.join(DIR, lang + '.json');
  return fs.existsSync(f) ? JSON.parse(fs.readFileSync(f, 'utf8')) : {};
}

const cmd = process.argv[2];
const html = fs.readFileSync(SRC, 'utf8');
const segs = collect(html);
const uniq = [...new Set(segs.map(s => s.value))];

if (cmd === 'extract') {
  fs.writeFileSync(path.join(DIR, 'strings.json'), JSON.stringify(uniq, null, 1));
  const chars = uniq.reduce((a, s) => a + stripTags(s).length, 0);
  console.log(segs.length, 'segments,', uniq.length, 'unique strings,', chars, 'chars of text');
} else if (cmd === 'check') {
  const lang = process.argv[3], T = load(lang);
  let miss = 0, bad = 0;
  for (const s of uniq) {
    if (!(s in T)) { miss++; continue; }
    const t = T[s] === '=' ? s : T[s];
    if (tags(s).join('') !== tags(t).join('')) { bad++; console.log('TAGS DIFFER:', s.slice(0, 80)); }
  }
  console.log(lang, 'missing', miss, '/', uniq.length, 'tag mismatches', bad);
} else if (cmd === 'build') {
  const langs = process.argv.slice(3).length ? process.argv.slice(3) : Object.keys(LANGS).filter(l => l !== 'fr' && fs.existsSync(path.join(DIR, l + '.json')));
  for (const lang of langs) build(lang);
  // languages offered in the menu = French + every language that has a built page
  const ACTIVE = ['fr', 'en']; // langues proposées pour l'instant ; les autres restent en sourdine
  const live = Object.keys(LANGS).filter(l => ACTIVE.includes(l) && (l === 'fr' || fs.existsSync(path.join(APP, `index-${l}.html`))));
  const list = `window.MAFO_LANGS=${JSON.stringify(live).replace(/"/g, "'")};`;
  for (const f of ['index.html', ...Object.keys(LANGS).filter(l => l !== 'fr' && fs.existsSync(path.join(APP, `index-${l}.html`))).map(l => `index-${l}.html`)]) {
    const p = path.join(APP, f), t = fs.readFileSync(p, 'utf8').replace(/window\.MAFO_LANGS=\[[^\]]*\];/, list);
    fs.writeFileSync(p, t);
  }
  console.log('menu:', live.join(' '));
} else {
  console.log('usage: node i18n.js extract | check <lang> | build [lang...]');
}

function build(lang) {
  const T = load(lang), L = LANGS[lang];
  const tr = v => {
    const t = T[v]; if (t === undefined || t === '=') return null;
    const lead = v.match(/^\s*/)[0], trail = v.match(/\s*$/)[0];   // keep the French spacing around glued fragments
    const core = t.replace(/^[ \t]+|[ \t]+$/g, '');
    return (/^[!?.,;:]/.test(core) && !/^[!?:;]/.test(v.trim()) ? '' : lead) + core + trail;
  };
  let out = html, missing = 0;
  for (const s of [...segs].sort((a, b) => b.start - a.start)) {
    const t = tr(s.value);
    if (t === null) { if (!(s.value in T)) missing++; continue; }
    let rep;
    if (s.kind === 'js') rep = encJs(t, s.quote);
    else if (s.kind === 'tpl') rep = encTpl(t);
    else if (s.kind === 'attr') rep = encAttr(t);
    else rep = encText(t);
    out = out.slice(0, s.start) + rep + out.slice(s.end);
  }
  out = out.replace('<html lang="fr"', `<html lang="${lang}"${L.dir ? ` dir="${L.dir}"` : ''}`);
  if (L.dir === 'rtl') out = out.replace('</head>', `<style>${RTL_CSS}</style>\n</head>`);
  // extra cards that exist only in this language (e.g. Ramadan in Arabic)
  const xf = path.join(DIR, `extra-${lang}.json`);
  if (fs.existsSync(xf)) {
    const X = JSON.parse(fs.readFileSync(xf, 'utf8'));
    const a = out.indexOf('const FD=') + 9, b = out.indexOf(';const QZ=', a);
    const FD = JSON.parse(out.slice(a, b));
    for (const it of X.L) {
      const like = FD.L.filter(f => f.c === it.c);
      const ref = like[like.length - 1];
      const card = Object.assign({ chap: ref ? ref.chap : '', w: Math.round(it.h.replace(/<[^>]+>/g, ' ').split(/\s+/).length / 1) }, it);
      FD.L.splice(ref ? FD.L.indexOf(ref) + 1 : FD.L.length, 0, card);
    }
    out = out.slice(0, a) + JSON.stringify(FD).replace(/<\//g, '<\\/') + out.slice(b);
  }
  out = out.split("'fr-FR'").join(lang === 'fr' || lang === 'en' ? `'${L.locale}'` : `['${L.locale}','en-GB']`);
  out = out.replace('href="manifest.webmanifest"', `href="manifest-${lang}.webmanifest"`);
  // spice ↔ recipe links are computed from French ingredient names: freeze them
  const spr = JSON.parse(fs.readFileSync(path.join(DIR, 'spr.json'), 'utf8'));
  out = out.replace(/SPR=Object\.fromEntries\(SP\.map\(s=>\[s\.id,RC\.filter\(r=>s\.kw\.some\(k=>RGX\(k\)\.test\(r\.i\.join\(' \| '\)\)\)\)\]\)\);/,
    `SPR=Object.fromEntries(Object.entries(${JSON.stringify(spr)}).map(([k,v])=>[k,v.map(id=>RC.find(r=>r.id===id)).filter(Boolean)]));`);
  // search excerpt of each card = start of its translated text
  out = out.replace(/const L=FD\.L,/, `FD.L.concat(FD.S).forEach(f=>{if(f.h){const t=f.h.replace(/<[^>]+>/g,' ').replace(/\\s+/g,' ').trim();f.x=t.length>200?t.slice(0,t.lastIndexOf(' ',200))+'…':t}});const L=FD.L,`);
  out = out.replace("window.MAFO_LANG='fr'", `window.MAFO_LANG='${lang}'`);
  fs.writeFileSync(path.join(APP, `index-${lang}.html`), out);
  const man = JSON.parse(fs.readFileSync(path.join(APP, 'manifest.webmanifest'), 'utf8'));
  man.lang = lang; man.start_url = `./index-${lang}.html`;
  if (L.dir) man.dir = L.dir;
  if (T[man.name]) man.name = T[man.name];
  if (T[man.description]) man.description = T[man.description];
  fs.writeFileSync(path.join(APP, `manifest-${lang}.webmanifest`), JSON.stringify(man, null, 1));
  console.log('built', lang, missing ? `(${missing} untranslated segments)` : '');
}
module.exports = { collect, isText };

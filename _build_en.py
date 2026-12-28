# English version of mussima.fr
# python3 _build_en.py
#  1. adds the FR | EN switcher and hreflang links to the French pages (only once)
#  2. writes the English pages into en/, from the French pages and the translations in _i18n/en.tsv
# After changing a French page, run it again: any sentence without a translation is listed,
# add it to _i18n/en.tsv and run it again.
import glob, html, json, os, re, sys, urllib.parse as up

ROOT = os.path.dirname(os.path.abspath(__file__))
os.chdir(ROOT)
SITE = 'https://mussima.fr/'
PAGES = sorted(p for p in glob.glob('*.html') if p not in ('nyango.html', 'agenda.html'))  # nyango.html : simple redirection
norm = lambda s: re.sub(r'\s+', ' ', s).strip()

# ---- translations: "French<TAB>English" per line ("=" means unchanged)
T = {}
for line in open('_i18n/en.tsv', encoding='utf-8'):
    line = line.rstrip('\n')
    if not line or line.startswith('#'):
        continue
    fr, en = line.split('\t', 1)
    T[fr] = fr if en == '=' else en

missing = []
def tr(s, page):
    k = norm(html.unescape(s))
    if not re.search(r'[A-Za-zÀ-ÿ]', k):
        return None
    if k not in T:
        missing.append((page, k))
        return None
    return T[k]

# ---- 1. switcher + hreflang on the French pages
def switch(fname, lang):
    fr_href = fname if lang == 'fr' else '../' + fname
    en_href = 'en/' + fname if lang == 'fr' else fname
    cur_fr = ' aria-current="true"' if lang == 'fr' else ''
    cur_en = ' aria-current="true"' if lang == 'en' else ''
    return (f'<div class="lang" role="group" aria-label="Langue / Language">'
            f'<a href="{fr_href}"{cur_fr} lang="fr" hreflang="fr">FR</a>'
            f'<a href="{en_href}"{cur_en} lang="en" hreflang="en">EN</a></div>')

def alternates(fname):
    fr = SITE + ('' if fname == 'index.html' else fname)
    en = SITE + 'en/' + ('' if fname == 'index.html' else fname)
    return (f'<link rel="alternate" hreflang="fr" href="{fr}">\n'
            f'<link rel="alternate" hreflang="en" href="{en}">\n'
            f'<link rel="alternate" hreflang="x-default" href="{fr}">\n')

for p in PAGES:
    s = open(p, encoding='utf-8').read()
    if 'hreflang="en"' in s:
        continue
    s = s.replace('</head>', alternates(p) + '</head>', 1)
    s = re.sub(r'(</nav>)', r'\1\n  ' + switch(p, 'fr'), s, count=1)
    open(p, 'w', encoding='utf-8').write(s)

# ---- 2. English pages
TAG = re.compile(r'<!--.*?-->|<script\b.*?</script>|<style\b.*?</style>|<[^>]+>', re.S)
ATTR = re.compile(r'\b(alt|title|aria-label|placeholder|content)="([^"]*)"')
URLATTR = re.compile(r'\b(href|src|srcset|action)="([^"]*)"')
esc_text = lambda s: s.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')
esc_attr = lambda s: esc_text(s).replace('"', '&quot;')

def fix_url(u, page):
    if u.startswith(('mailto:', 'tel:', '#', 'data:', 'javascript:')):
        return u
    if u.startswith(SITE):
        rest = u[len(SITE):]
        path = rest.split('#')[0].split('?')[0]
        if path == '' or path in PAGES:
            return SITE + 'en/' + rest
        return u
    if re.match(r'^[a-z]+:', u) or u.startswith('//'):
        return u
    path = u.split('#')[0].split('?')[0]
    if path in PAGES:
        return u
    return '../' + u

def fix_mailto(u, page):
    base, _, q = u.partition('?')
    if not q:
        return u
    params = up.parse_qsl(q, keep_blank_values=True)
    subj = dict(params).get('subject', '')
    out = []
    for k, v in params:
        if k == 'subject':
            t = tr(v, page)
            out.append((k, t or v))
        elif k == 'body' and v.startswith('Bonjour Angélique'):
            t = tr(subj, page) or subj
            out.append((k, f"Hello Angélique,\n\nI would like to book: {t}.\nMy availability: \n\nThank you!\n(Sent from the English website)"))
        else:
            t = tr(v, page)
            out.append((k, t or v))
    return base + '?' + '&'.join(f'{k}={up.quote(v)}' for k, v in out)

def do_tag(tag, page):
    if tag.startswith(('<!--', '<script', '<style')):
        return tag
    def a(m):
        name, val = m.group(1), m.group(2)
        if name == 'content' and not re.search(r'name="description"|property="og:(title|description)"', tag):
            return m.group(0)
        t = tr(val, page)
        return f'{name}="{esc_attr(t)}"' if t is not None else m.group(0)
    tag = ATTR.sub(a, tag)
    def u(m):
        name, val = m.group(1), html.unescape(m.group(2))
        if name == 'action':
            return m.group(0)
        if name == 'srcset':
            parts = [fix_url(x.strip().split(' ')[0], page) + (' ' + ' '.join(x.strip().split(' ')[1:]) if ' ' in x.strip() else '') for x in val.split(',')]
            return f'srcset="{esc_attr(", ".join(parts))}"'
        if val.startswith('mailto:'):
            return f'{name}="{esc_attr(fix_mailto(val, page))}"'
        return f'{name}="{esc_attr(fix_url(val, page))}"'
    tag = URLATTR.sub(u, tag)
    return tag

JS = [  # contact form messages
    ("'(nécessaire pour vous rappeler)'", "'(needed to call you back)'"),
    ("'(facultatif)'", "'(optional)'"),
    ("'Merci d’indiquer votre prénom.'", "'Please enter your first name.'"),
    ("'Merci de vérifier votre adresse e-mail.'", "'Please check your email address.'"),
    ("'Pour être rappelée, indiquez votre numéro de téléphone ou WhatsApp.'", "'To get a call back, please enter your phone or WhatsApp number.'"),
    ("'Merci de cocher la case sur la confidentialité.'", "'Please tick the privacy box.'"),
    ("'Le formulaire est en cours d’activation. En attendant, écrivez-nous sur Facebook : nous vous répondrons avec plaisir.'", "'The form is being activated. In the meantime, write to us on Facebook: we will be happy to reply.'"),
    ("'Merci '+p+' ! Votre message est bien parti. Je vous réponds très vite.'", "'Thank you '+p+'! Your message has been sent. I will reply very soon.'"),
    ("'L’envoi n’a pas fonctionné. Vérifiez votre connexion et réessayez.'", "'Sending failed. Please check your connection and try again.'"),
    ("var lignes=[];", "var lignes=['Langue du site : anglais'];"),
    ("d.append('locale','fr')", "d.append('locale','en')"),
    # structured data
    ('"Santé hormonale féminine, de l’adolescence à la ménopause : consultations de naturopathie, ateliers, livres Hormones Zen et application Mafo."', '"Women’s hormonal health, from adolescence to menopause: naturopathy consultations, workshops, Hormones Zen books and the Mafo app."'),
    ('"Naturopathe spécialisée en santé hormonale féminine"', '"Naturopath specialising in women’s hormonal health"'),
    ('"Application d’accompagnement de la périménopause et de la ménopause, gratuite : plus de 100 fiches, une série audio, suivi des symptômes, bilan, plan de 90 jours, recettes et séances guidées."', '"Free app supporting perimenopause and menopause: over 100 cards, an audio series, symptom tracking, review, 90-day plan, recipes and guided sessions."'),
    ('"Application gratuite de suivi de grossesse en audio, utilisable sans internet : 88 réponses audio, calendrier de grossesse illustré et signes d’alerte."', '"Free audio pregnancy app that works without internet: 88 audio answers (in French), illustrated pregnancy calendar and warning signs."'),
    ('"inLanguage": "fr", "publisher": {"@id": "https://mussima.fr/#mussima"}', '"inLanguage": "en", "publisher": {"@id": "https://mussima.fr/#mussima"}'),
]

os.makedirs('en', exist_ok=True)
for p in PAGES:
    s = open(p, encoding='utf-8').read()
    out, pos = [], 0
    for m in TAG.finditer(s):
        t = s[pos:m.start()]
        if t.strip():
            r = tr(t, p)
            if r is not None:
                lead = t[:len(t) - len(t.lstrip())]
                trail = t[len(t.rstrip()):]
                t = lead + esc_text(r) + trail
        out.append(t)
        out.append(do_tag(m.group(0), p))
        pos = m.end()
    out.append(s[pos:])
    e = ''.join(out)
    e = e.replace('<html lang="fr">', '<html lang="en">', 1)
    e = e.replace('content="fr_FR"', 'content="en_GB"')
    e = re.sub(r'(property="og:url" content=")https://mussima\.fr/', r'\1https://mussima.fr/en/', e)
    e = e.replace(switch(p, 'fr').replace('href="en/', 'href="../en/'), switch(p, 'en'))
    # alternates were rewritten by fix_url: restore them
    e = re.sub(r'<link rel="alternate" hreflang="fr"[^>]*>\n<link rel="alternate" hreflang="en"[^>]*>\n<link rel="alternate" hreflang="x-default"[^>]*>\n', alternates(p), e)
    for a, b in JS:
        e = e.replace(a, b)
    # Mafo exists in English: point to the English app and offline file
    e = e.replace('href="../mafo/app/index.html"', 'href="../mafo/app/index-en.html"')
    e = e.replace('href="../mafo/app/index.html#', 'href="../mafo/app/index-en.html#')
    e = e.replace('href="https://mussima.fr/mafo/app/#', 'href="https://mussima.fr/mafo/app/index-en.html#')
    e = e.replace('href="../telechargements/Mafo.html"', 'href="../telechargements/Mafo-EN.html"')
    e = re.sub(r'assets/img/mf(\d)\.webp', r'assets/img/mf\1-en.webp', e)
    open(os.path.join('en', p), 'w', encoding='utf-8').write(e)

if missing:
    seen = set()
    print('Missing translations:')
    for pg, k in missing:
        if k not in seen:
            seen.add(k); print(f'  [{pg}] {k}')
    sys.exit(1)
print('ok', len(PAGES), 'pages')

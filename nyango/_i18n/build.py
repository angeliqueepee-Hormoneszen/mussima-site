# Nyango : versions dans les autres langues (texte ; avec audio quand audio-XX/ et dur-XX.json existent)
#   python3 build.py en pt ...  ->  nyango/app/index-XX.html + manifest-XX.webmanifest
import json, re, sys, os, glob
HERE = os.path.dirname(os.path.abspath(__file__))
APP = os.path.join(HERE, '..', 'app')
SRC = open(os.path.join(APP, 'index.html'), encoding='utf-8').read()
src_keys = [l.split('\t', 1)[0] for l in open(os.path.join(HERE, 'src.tsv'), encoding='utf-8').read().split('\n') if l]
# Langues validées (à garder en accord avec NY_PUBLIC dans app/index.html)
PUBLIC = ['fr']
# Langues avec audio : textes d'interface en plus
AUDIO_UI = {'en': {'soon': 'soon', 'avail': 'available', 'play': 'Play', 'pause': 'Pause', 'test1': 'Test version: ', 'test2': ' audios out of ', 'test3': 'The others are coming soon.', 'test4': 'The last one is coming soon.'}}
JSK = ['mois', 'nsp', 'nais', 'res', 'nq', 'none']

def load(lang):
    tr = {}
    for f in sorted(glob.glob(os.path.join(HERE, 'tr', lang + '.*.tsv'))):
        for l in open(f, encoding='utf-8').read().split('\n'):
            if l.strip():
                k, v = l.split('\t', 1); tr[k] = v.strip()
    for f in sorted(glob.glob(os.path.join(HERE, 'tr', 'ui*.tsv'))):
        for l in open(f, encoding='utf-8').read().split('\n'):
            if l.strip():
                lg, k, v = l.split('\t', 2)
                if lg == lang: tr[k] = v.strip()
    return tr

def build(lang):
    tr = load(lang)
    need = [k for k in src_keys if not (lang != 'en' and k in ('u.hz', 'u.hzsub'))]
    miss = [k for k in need if k not in tr]
    extra = [k for k in tr if k not in src_keys]
    assert not miss, (lang, 'manque', miss)
    assert not extra, (lang, 'en trop', extra)
    s = SRC
    # bloc de données
    cal = []
    i = 0
    while 'c.%d.l' % i in tr:
        acts = []; j = 0
        while 'c.%d.%d' % (i, j) in tr:
            acts.append(tr['c.%d.%d' % (i, j)]); j += 1
        cal.append([tr['c.%d.l' % i], tr['c.%d.s' % i], tr['c.%d.h' % i], acts]); i += 1
    S = {'lang': lang, 'audio': False,
         'ui': {k: tr['u.' + k] for k in JSK},
         'th': [tr['t.%d' % k] for k in range(12)], 'cal': cal,
         'q': {k[2:]: v for k, v in tr.items() if k.startswith('q.')},
         'a': {k[2:]: v for k, v in tr.items() if k.startswith('a.')}}
    if lang in AUDIO_UI:
        S['audio'] = True; S['dir'] = 'audio-' + lang; S['ui'].update(AUDIO_UI[lang])
        S['dur'] = json.load(open(os.path.join(HERE, 'dur-%s.json' % lang)))
    s, n = re.subn(r'/\*S\*/.*?/\*/S\*/', lambda m: '/*S*/' + json.dumps(S, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/') + '/*/S*/', s, flags=re.S)
    assert n == 1
    # textes de la page
    def span(m):
        k = m.group(1)
        if 'u.' + k not in tr: return m.group(0)
        return '<span data-s="%s">%s</span>' % (k, tr['u.' + k])
    s = re.sub(r'<span data-s="(\w+)">(.*?)</span>', span, s)
    left = re.findall(r'<span data-s="(\w+)">', s)
    rep = [('<html lang="fr">', '<html lang="%s">' % lang),
           ("window.NY_LANG='fr'", "window.NY_LANG='%s'" % lang),
           ('<span id="lgcur">FR</span>', '<span id="lgcur">%s</span>' % lang.upper()),
           ('<title>Nyango – Ma grossesse</title>', '<title>%s</title>' % tr['u.title']),
           ('href="manifest.webmanifest"', 'href="manifest-%s.webmanifest"' % lang),
           ('placeholder="Chercher : fièvre, lait, paludisme…" aria-label="Chercher une question"', 'placeholder="%s" aria-label="%s"' % (tr['u.search'], tr['u.searcha'])),
           ('aria-label="Mois de grossesse"', 'aria-label="%s"' % tr['u.monthsa']),
           ('aria-label="Thèmes"', 'aria-label="%s"' % tr['u.themesa']),
           ('https://mussima.fr/confidentialite.html', 'https://mussima.fr/en/confidentialite.html')]
    for a, b in rep:
        assert s.count(a) == 1, (a, s.count(a)); s = s.replace(a, b)
    if lang == 'en':
        s = s.replace('https://hormoneszen.com/nyango.html', 'https://hormoneszen.com/en/nyango.html')
    else:  # pas de lien vers l'association / contact hors fr et en
        s, n = re.subn(r'<!--HZ-->.*?<!--/HZ-->', '', s, flags=re.S); assert n == 1
    if lang not in PUBLIC:  # version en test : pas de référencement
        s = s.replace('<meta charset="utf-8">', '<meta charset="utf-8">\n<meta name="robots" content="noindex">', 1)
    open(os.path.join(APP, 'index-%s.html' % lang), 'w', encoding='utf-8').write(s)
    man = json.load(open(os.path.join(APP, 'manifest.webmanifest'), encoding='utf-8'))
    man.update(name=tr['u.mname'], description=tr['u.mdesc'], lang=lang, start_url='index-%s.html' % lang)
    open(os.path.join(APP, 'manifest-%s.webmanifest' % lang), 'w', encoding='utf-8').write(json.dumps(man, ensure_ascii=False, indent=1) + '\n')
    words = sum(len(v.split()) for k, v in tr.items() if k[0] in 'qa')
    print(lang, 'ok', len(s) // 1024, 'Ko', words, 'mots', 'spans FR restants:', [k for k in left if k not in ('hz', 'hzsub')])

for l in sys.argv[1:]:
    build(l)

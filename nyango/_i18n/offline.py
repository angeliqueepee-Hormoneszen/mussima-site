# Fichiers hors ligne de Nyango (un seul fichier HTML, à partager par WhatsApp)
#   python3 offline.py fr en ...  ->  telechargements/Nyango.html (fr, avec audios), Nyango-EN.html (texte)…
import base64, os, re, sys, json
HERE = os.path.dirname(os.path.abspath(__file__))
APP = os.path.join(HERE, '..', 'app')
OUT = os.path.join(HERE, '..', '..', 'telechargements')
b64 = lambda p: base64.b64encode(open(os.path.join(APP, p), 'rb').read()).decode()

def build(lang):
    src = 'index.html' if lang == 'fr' else 'index-%s.html' % lang
    s = open(os.path.join(APP, src), encoding='utf-8').read()
    s = s.replace('<head>', '<head>\n<script>window.NY_OFFLINE=true;</script>', 1)
    s = re.sub(r'<link rel="manifest"[^>]*>', '', s)
    s = re.sub(r'url\((fonts/[\w.-]+\.woff2)\)', lambda m: 'url(data:font/woff2;base64,%s)' % b64(m.group(1)), s)
    s = s.replace('href="images/icon-180.png"', 'href="data:image/png;base64,%s"' % b64('images/icon-180.png'))
    s = s.replace('src="images/nyango-embleme.webp"', 'src="data:image/webp;base64,%s"' % b64('images/nyango-embleme.webp'))
    assert 'images/' not in re.sub(r'<script>.*?</script>', '', s, flags=re.S).replace('images/icon', ''), 'image non intégrée'
    d = 'audio' if lang == 'fr' else 'audio-' + lang
    if os.path.isdir(os.path.join(APP, d)):
        A = {'%02d' % i: b64('%s/%02d.mp3' % (d, i)) for i in range(89)}
        old = "au.src=(S.dir||'audio')+'/'+x[0]+'.mp3';"
        assert s.count(old) == 1
        s = s.replace(old, "au.src='data:audio/mpeg;base64,'+A[x[0]];")
        s = s.replace('<script>\n{\nconst S=', '<script>const A=%s;</script>\n<script>\n{\nconst S=' % json.dumps(A), 1)
        assert 'const A=' in s
    name = 'Nyango.html' if lang == 'fr' else 'Nyango-%s.html' % lang.upper()
    open(os.path.join(OUT, name), 'w', encoding='utf-8').write(s)
    print(name, round(len(s) / 1e6, 2), 'Mo')

for lang in sys.argv[1:] or ['fr']:
    build(lang)

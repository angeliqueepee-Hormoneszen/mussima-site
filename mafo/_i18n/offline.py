# Fichiers hors ligne de Mafo (un seul fichier HTML, à partager par WhatsApp)
#   python3 offline.py fr en ...   ->  ../../telechargements/Mafo.html (fr), Mafo-EN.html, Mafo-PT.html…
import base64, os, re, sys, json
HERE = os.path.dirname(os.path.abspath(__file__))
APP = os.path.join(HERE, '..', 'app')
OUT = os.path.join(HERE, '..', '..', 'telechargements')
b64 = lambda p: base64.b64encode(open(os.path.join(APP, p), 'rb').read()).decode()

FONTS = [('Lora', 500), ('Lora', 600), ('Lora', 700), ('Nunito Sans', 400), ('Nunito Sans', 600), ('Nunito Sans', 700)]
font_css = ''.join(
    "@font-face{font-family:'%s';font-weight:%d;font-style:normal;font-display:swap;src:url(data:font/woff2;base64,%s) format('woff2')}"
    % (f, w, b64('fonts/%s-latin-%d-normal.woff2' % (f.lower().replace(' ', '-'), w))) for f, w in FONTS)
photos = {os.path.splitext(n)[0]: b64('images/' + n) for n in sorted(os.listdir(os.path.join(APP, 'images'))) if n.endswith('.jpg')}
audio = ['data:audio/mpeg;base64,' + b64('audio/ep%02d.mp3' % i) for i in range(1, 11)]

def build(lang):
    src = 'index.html' if lang == 'fr' else 'index-%s.html' % lang
    s = open(os.path.join(APP, src), encoding='utf-8').read()
    s = s.replace('<head>', '<head>\n<script>window.MAFO_OFFLINE=true;</script>', 1)
    s = re.sub(r'<link rel="preconnect"[^>]*>', '', s)
    s = re.sub(r'<link href="https://fonts\.googleapis\.com[^>]*>', '', s)
    s = re.sub(r'<link rel="manifest"[^>]*>', '', s)
    s = s.replace('href="images/icon-48.png"', 'href="data:image/png;base64,%s"' % b64('images/icon-192.png'))
    s = s.replace('href="images/icon-180.png"', 'href="data:image/png;base64,%s"' % b64('images/icon-180.png'))
    s = s.replace('src="images/mafo-logo.webp"', 'src="data:image/webp;base64,%s"' % b64('images/mafo-logo.webp'))
    i = s.index('<script>\n{\nconst FD')
    s = s[:i] + '<style>%s</style>\n<script>const AU=%s;</script>\n<script>const PH=%s;</script>\n' % (font_css, json.dumps(audio), json.dumps(photos)) + s[i:]
    old = "const IMG=id=>'images/'+id+'.jpg';"
    assert old in s, 'IMG not found'
    s = s.replace(old, "const IMG=id=>'data:image/jpeg;base64,'+PH[id];")
    # Nouvelle version (déc. 2026) : photos des exercices et des sujets
    if "const exImg=" in s:
        exi = {os.path.splitext(n)[0]: ('data:image/svg+xml;base64,' if n.endswith('.svg') else 'data:image/webp;base64,') + b64('images/ex/' + n) for n in sorted(os.listdir(os.path.join(APP, 'images', 'ex')))}
        sji = {os.path.splitext(n)[0]: 'data:image/webp;base64,' + b64('images/sj/' + n) for n in sorted(os.listdir(os.path.join(APP, 'images', 'sj'))) if n.endswith('.webp')}
        s = s.replace("const exImg=x=>'images/ex/'+x+(x==='ouverture'?'.svg':'.webp');", "const EXI=%s;const exImg=x=>EXI[x]||'';" % json.dumps(exi))
        s = s.replace("const sjImg=k=>'images/sj/'+k+'.webp';", "const SJI=%s;const sjImg=k=>SJI[k]||'';" % json.dumps(sji))
        assert 'const EXI=' in s and 'const SJI=' in s
    name = 'Mafo.html' if lang == 'fr' else 'Mafo-%s.html' % lang.upper()
    open(os.path.join(OUT, name), 'w', encoding='utf-8').write(s)
    print(name, round(len(s) / 1e6, 1), 'Mo')

for lang in sys.argv[1:] or ['fr']:
    build(lang)

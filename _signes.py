# Page « Les principaux signes de la ménopause », à partir de _signes.txt
# python3 _signes.py puis python3 _build_en.py
import html, re
L = {'R': ('Bien reconnu', 'Well recognised'), 'P': ('Possible, causes variables', 'Possible, various causes'), 'I': ('Lien encore incertain', 'Link still uncertain')}
cats = []
for l in open('_signes.txt', encoding='utf-8'):
    l = l.rstrip('\n')
    if not l: continue
    f = l.split('|')
    if l[0] == '@': cats.append((f[0][1:], f[1:], []))
    else: cats[-1][2].append(f)
# signes montrés en premier (les autres sont repliés) ; catégories de 7 signes ou moins : tout est montré
TOP = {
 'cycle': ['Cycles irréguliers', 'Absence de règles', 'Règles plus abondantes', 'Règles moins abondantes', 'Syndrome prémenstruel', 'Seins ou mamelons'],
 'memoire': ['Brouillard mental', 'Trous de mémoire', 'Difficulté à se concentrer', 'Difficulté à trouver', 'Maux de tête', 'Vertiges'],
 'humeur': ['Irritabilité', 'Sautes d’humeur', 'Anxiété', 'Tristesse', 'Baisse de l’estime', 'Sentiment de ne plus'],
 'sommeil': ['Difficulté à s’endormir', 'Réveils nocturnes', 'Difficulté à se rendormir', 'Réveil trop précoce', 'Sommeil non réparateur', 'Somnolence'],
 'intime': ['Sécheresse vaginale', 'Irritation', 'Douleurs pendant', 'Envies pressantes', 'Fuites urinaires', 'Infections urinaires'],
 'peau': ['Peau sèche', 'Démangeaisons', 'Peau plus fine', 'Chute de cheveux', 'Cheveux plus fins', 'Ongles cassants'],
 'digestion': ['Ballonnements', 'Constipation', 'Remontées acides', 'Digestion lente', 'Diarrhée', 'Aliments moins'],
 'bouche': ['Bouche sèche', 'Bouche ou langue', 'Yeux secs', 'Gencives qui saignent', 'Fatigue visuelle', 'Acouphènes'],
 'quotidien': ['Travail ou rythme', 'Difficulté à gérer', 'Retrait social', 'Vie de couple', 'Difficulté à exprimer', 'Besoin accru'],
}
def split(i, sg):
    if i not in TOP: return sg, []
    top = []
    for a in TOP[i]:
        m = [x for x in sg if x[0].startswith(a)]; assert len(m) == 1, (i, a, m); top += m
    return top, [x for x in sg if x not in top]
N = sum(len(c[2]) for c in cats)
T = {}
def t(fr, en): T[fr] = en; return html.escape(fr, quote=False)
for c in L.values(): T[c[0]] = c[1]

tiles = ''.join(f'<a class="sg" href="#{i}"><b>{t(c[0], c[1])}</b><span>{t(c[7], c[8])}</span></a>\n  ' for i, c, s in cats)

# ---- page détaillée
body = ''
for k, (i, c, sg) in enumerate(cats):
    li2 = lambda xs: ''.join(f'<li><b>{t(x[0], x[2])}</b><span>{t(x[1], x[3])}</span></li>' for x in xs)
    top, more = split(i, sg)
    more = f'''
 <details class="sig-more"><summary>{t(f'Voir les {len(more)} autres signes', f'See the {len(more)} other signs')}</summary><ul class="sig-list">{li2(more)}</ul></details>''' if more else ''
    body += f'''<section id="{i}" class="sig"><div class="wrap">
 <div class="sig-head"><h2>{t(c[0], c[1])}</h2><span class="tag lv-{c[2]}">{t(*L[c[2]])}</span></div>
 <p class="lead">{t(c[3], c[4])}</p>
 <ul class="sig-list">{li2(top)}</ul>{more}
 <p class="notice"><b>{t('Quand en parler :', 'When to talk about it:')}</b> {t(c[5], c[6])}</p>
 <p class="sig-up"><a href="#categories">{t('↑ Toutes les catégories', '↑ All categories')}</a></p>
</div></section>

'''
li = lambda xs: ''.join(f'<li>{t(a, b)}</li>' for a, b in xs)
urg = [('Douleur ou oppression dans la poitrine, essoufflement brutal, perte de connaissance', 'Chest pain or tightness, sudden breathlessness, loss of consciousness'),
 ('Faiblesse ou engourdissement soudain d’un côté, trouble brutal de la parole, de la vue ou de l’équilibre', 'Sudden weakness or numbness on one side, sudden trouble with speech, sight or balance'),
 ('Jambe soudain gonflée et douloureuse', 'Leg suddenly swollen and painful'),
 ('Hémorragie importante, avec malaise, pâleur ou grande faiblesse', 'Heavy bleeding with faintness, paleness or great weakness'),
 ('Douleur intense et soudaine dans le ventre, surtout avec fièvre ou vomissements', 'Sudden, severe belly pain, especially with fever or vomiting')]
med = [('Tout saignement après 12 mois sans règles, même minime', 'Any bleeding after 12 months without a period, even very light'),
 ('Saignements très abondants, prolongés, entre les règles ou après les rapports', 'Bleeding that is very heavy, prolonged, between periods or after sex'),
 ('Boule dans le sein, mamelon qui se rétracte, écoulement de sang ou changement de la peau du sein', 'Breast lump, nipple turning inwards, bloody discharge or change in the skin of the breast'),
 ('Ventre gonflé de façon persistante, vite rassasiée, douleur du bas-ventre qui dure', 'Persistently swollen belly, feeling full quickly, lasting lower belly pain'),
 ('Sang dans les urines ou les selles, perte de poids involontaire, fièvre prolongée', 'Blood in urine or stools, unintended weight loss, prolonged fever'),
 ('Mal de tête nouveau et inhabituel, douleur osseuse qui persiste, fracture après un petit choc', 'New and unusual headache, lasting bone pain, fracture after a minor knock'),
 ('Dépression, anxiété ou insomnie qui vous empêche de vivre normalement', 'Depression, anxiety or insomnia that stops you living normally')]
X = 'target="_blank" rel="noopener"'
main = f'''<main id="contenu">

<section class="hero" style="padding-bottom:80px"><div class="wrap" style="grid-template-columns:1fr">
 <div class="narrow"><span class="eyebrow">{t('Périménopause et ménopause', 'Perimenopause and menopause')}</span><h1>{t('Les principaux signes de la ménopause', 'The main signs of menopause')}</h1>
 <p class="lead">{t(f'{N} signes possibles, en {len(cats)} catégories, expliqués simplement. Aucune femme ne les vit tous, et certaines sont peu gênées.', f'{N} possible signs, in {len(cats)} categories, simply explained. No woman has them all, and some are barely affected.')}</p></div>
</div></section>

<section class="alt" id="categories" style="padding-top:40px"><div class="wrap">
 <h2 class="center" style="margin:0 0 26px">{t('Choisissez une catégorie pour voir ses signes', 'Choose a category to see its signs')}</h2>
 <nav class="sg-grid" aria-label="{t('Catégories de signes', 'Categories of signs')}">
  {tiles}<a class="sg sg-all" href="#alerte"><b>{t('Signes d’alerte', 'Warning signs')}</b><span>{t('Quand appeler les secours ou consulter vite', 'When to call for help or see a doctor quickly')}</span></a>
 </nav>
</div></section>

{body}<section class="mist"><div class="wrap">
 <div class="grid g2">
  <div class="card"><h3>{t('Bon à savoir', 'Good to know')}</h3><ul class="checks">{li([
   ('La périménopause commence quand les cycles se dérèglent, en moyenne vers 47 ans.', 'Perimenopause begins when cycles become irregular, at around 47 on average.'),
   ('La ménopause est confirmée après 12 mois sans règles, en moyenne vers 51 ans.', 'Menopause is confirmed after 12 months without a period, at around 51 on average.'),
   ('Un signe pris seul ne prouve pas la ménopause : il peut avoir une autre cause.', 'One sign alone does not prove menopause: it can have another cause.'),
   ('Vous n’avez pas à subir une gêne au quotidien : des solutions existent.', 'You do not have to put up with daily discomfort: solutions exist.')])}</ul></div>
  <div class="card"><h3>{t('Trois repères de lecture', 'Three reading guides')}</h3>
   <p><span class="tag lv-R">{t(*L['R'])}</span><br>{t('Signes décrits par les référentiels de santé.', 'Signs described in health guidelines.')}</p>
   <p><span class="tag lv-P">{t(*L['P'])}</span><br>{t('Signes rapportés par des femmes, avec plusieurs causes possibles.', 'Signs reported by women, with several possible causes.')}</p>
   <p><span class="tag lv-I">{t(*L['I'])}</span><br>{t('Le lien avec les hormones est encore étudié.', 'The link with hormones is still being studied.')}</p></div>
 </div>
</div></section>

<section id="alerte" class="mist"><div class="wrap">
 <div class="sec-head"><span class="eyebrow">{t('À ne pas laisser passer', 'Not to be ignored')}</span><h2>{t('Les signes d’alerte', 'Warning signs')}</h2></div>
 <div class="grid g2">
  <div class="card"><h3>{t('Urgence : appelez le 15 ou le 112', 'Emergency: call 15 (France) or 112')}</h3><ul class="dots">{li(urg)}</ul><p><b>{t('Idées suicidaires :', 'Suicidal thoughts:')}</b> {t('appelez le 3114, gratuit, 24 h/24. En danger immédiat, appelez le 15.', 'in France call 3114, free, 24/7. In immediate danger, call 15.')}</p></div>
  <div class="card"><h3>{t('Consultez rapidement un médecin', 'See a doctor quickly')}</h3><ul class="dots">{li(med)}</ul></div>
 </div>
</div></section>

<section class="alt" id="sources-signes"><div class="wrap narrow">
 <span class="eyebrow">{t('Sources et limites', 'Sources and limits')}</span><h2>{t('D’où viennent ces informations', 'Where this information comes from')}</h2>
 <p>{t('Cette liste vient de la cartographie des symptômes réalisée par Angélique Epee, naturopathe (version de décembre 2026). Il n’existe pas de liste officielle et complète des signes de la ménopause. Pour aller plus loin :', 'This list comes from the symptom map created by Angélique Epee, naturopath (December 2026 version). There is no official, complete list of the signs of menopause. To go further:')}</p>
 <ul class="checks"><li><b>Santé.fr</b>, <a href="https://www.sante.fr/menopause-perimenopause/symptomes-menopause" {X}>{t('les symptômes', 'symptoms')}</a></li><li><b>Ameli.fr</b>, <a href="https://www.ameli.fr/assure/sante/themes/menopause" {X}>{t('le dossier ménopause de l’Assurance maladie', 'the menopause pages of the French health insurance')}</a></li><li><b>{t('Ministère de la Santé', 'French Ministry of Health')}</b>, <a href="https://sante.gouv.fr/sites/sante-gouv/files/2026-12/guide_de_bonnes_pratiques_pour_parler_de_menopause.pdf" {X}>{t('le guide pour parler de ménopause (PDF)', 'the guide to talking about menopause (PDF)')}</a></li></ul>
 <p class="notice">{t('Cette page informe. Elle ne pose pas de diagnostic et ne remplace pas une consultation. N’arrêtez jamais un traitement sans l’avis de votre médecin.', 'This page is for information. It does not make a diagnosis and does not replace a consultation. Never stop a treatment without your doctor’s advice.')}</p>
</div></section>

<section><div class="wrap"><div class="band"><div><h2>{t('Suivez vos signes avec Mafo', 'Track your signs with Mafo')}</h2><p>{t('L’appli gratuite de la périménopause et de la ménopause : notez vos symptômes et arrivez préparée à votre consultation.', 'The free app for perimenopause and menopause: note your symptoms and arrive prepared for your appointment.')}</p></div><div><a class="btn" href="mafo.html">{t('Découvrir Mafo', 'Discover Mafo')}</a></div></div></div></section>

</main>'''
p = open('a-propos.html', encoding='utf-8').read()
p = re.sub(r'<main id="contenu">.*?</main>', lambda m: main, p, flags=re.S)
TT = t('Les principaux signes de la ménopause · Mussima', 'The main signs of menopause · Mussima')
DD = t(f'Bouffées de chaleur, sommeil, humeur, douleurs, peau, cycle : {N} signes possibles de la périménopause et de la ménopause, expliqués simplement.', f'Hot flushes, sleep, mood, pain, skin, cycle: {N} possible signs of perimenopause and menopause, simply explained.')
p = re.sub(r'<title>.*?</title>', f'<title>{TT}</title>', p)
p = re.sub(r'(property="og:title" content=")[^"]*', lambda m: m[1] + TT, p)
p = re.sub(r'((?:name="description"|property="og:description") content=")[^"]*', lambda m: m[1] + DD, p)
p = p.replace('a-propos.html" aria-current="page"', 'a-propos.html"')
nav = p.index('<nav class="menu"'); navend = p.index('</nav>', nav); foot = p.index('<footer>')
head = p[:nav].replace('a-propos.html', 'signes-menopause.html')
rest = p[navend:foot].replace('a-propos.html', 'signes-menopause.html')
p = head + p[nav:navend].replace('signes-menopause.html"', 'signes-menopause.html" aria-current="page"') + rest + p[foot:]
open('signes-menopause.html', 'w', encoding='utf-8').write(p)

# ---- traductions : bloc régénéré à chaque fois
tsv = open('_i18n/en.tsv', encoding='utf-8').read()
tsv = re.sub(r'\n# signes\n.*?# /signes\n', '\n', tsv, flags=re.S)
have = {l.split('\t')[0] for l in tsv.split('\n') if l}
tsv = tsv.rstrip('\n') + '\n# signes\n' + ''.join(f'{re.sub(chr(92)+"s+", " ", a).strip()}\t{b}\n' for a, b in T.items() if a not in have) + '# /signes\n'
open('_i18n/en.tsv', 'w', encoding='utf-8').write(tsv)
print(N, len(cats), 'déjà traduits :', [a for a in T if a in have])

# Page « Les principaux signes de la ménopause » : signes cités par la HAS uniquement
# python3 _signes.py puis python3 _build_en.py
import html, re
AVIS = 'https://www.has-sante.fr/upload/docs/evamed/CT-21190_THM_PIC_REEV_AvisDef_CT-EVAL469.pdf'
NOTE = 'https://www.has-sante.fr/jcms/p_3737819/fr/prise-en-charge-de-la-femme-en-periode-de-peri-menopause/menopause-en-soins-de-premier-recours-note-de-cadrage'
T = {}
def t(fr, en): T[fr] = en; return html.escape(fr, quote=False)
# nom, explication, nom EN, explication EN, chiffre HAS ou None
MAIN = [
 ('Bouffées de chaleur', 'Une chaleur soudaine monte au visage, au cou ou dans tout le corps.', 'Hot flushes', 'Sudden heat rises to the face, neck or whole body.', ('Plus de 80 % des femmes ménopausées', 'More than 80% of menopausal women')),
 ('Sueurs nocturnes', 'La transpiration réveille la nuit, parfois sans bouffée de chaleur.', 'Night sweats', 'Sweating wakes you at night, sometimes without a hot flush.', None),
 ('Syndrome génito-urinaire', 'Sécheresse vulvo-vaginale, gêne pendant les rapports, irritations ou infections urinaires.', 'Genitourinary syndrome', 'Vulvovaginal dryness, discomfort during sex, urinary irritation or infections.', ('27 à 70 % des femmes', '27 to 70% of women')),
 ('Douleurs articulaires et ligamentaires', 'Elles peuvent toucher toutes les articulations. L’activité physique aide souvent à les réduire.', 'Joint and ligament pain', 'It can affect any joint. Physical activity often helps to ease it.', None)]
ALSO = [
 ('Cycles irréguliers', 'C’est ce qui caractérise la périménopause, avant l’arrêt des règles.', 'Irregular cycles', 'This is what characterises perimenopause, before periods stop.'),
 ('Troubles du sommeil', 'Difficulté à s’endormir ou réveils dans la nuit.', 'Sleep problems', 'Trouble falling asleep or waking during the night.'),
 ('Fatigue (asthénie)', 'Un manque d’énergie que le repos ne suffit pas à corriger.', 'Fatigue (asthenia)', 'A lack of energy that rest does not fix.'),
 ('Difficultés de concentration', 'L’attention baisse, une tâche demande plus d’effort.', 'Trouble concentrating', 'Attention drops and tasks take more effort.'),
 ('Troubles de la mémoire', 'Un nom, un mot ou un rendez-vous vous échappe.', 'Memory problems', 'A name, a word or an appointment slips your mind.'),
 ('Troubles de l’humeur', 'L’humeur varie plus vite ou plus fort qu’avant.', 'Mood changes', 'Your mood shifts faster or more strongly than before.'),
 ('Irritabilité', 'La patience diminue, les réactions sont plus vives.', 'Irritability', 'Patience runs short and reactions are sharper.'),
 ('Symptômes dépressifs', 'Tristesse ou perte d’envie. S’ils durent, parlez-en à un médecin.', 'Depressive symptoms', 'Sadness or loss of interest. If they last, talk to a doctor.'),
 ('Baisse de la libido', 'Le désir sexuel diminue.', 'Lower libido', 'Sexual desire decreases.'),
 ('Sécheresse de la peau', 'La peau devient plus sèche.', 'Dry skin', 'The skin becomes drier.'),
 ('Variation de poids', 'Souvent une prise de poids, avec une répartition des graisses vers le ventre.', 'Weight change', 'Often weight gain, with fat shifting towards the belly.')]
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
src = f'<p class="center" style="font-size:.88rem;color:var(--muted);margin-top:22px">{t('Source :', 'Source:')} <a href="{AVIS}" {X}>{t('HAS, avis de septembre 2025', 'HAS, opinion of September 2025')}</a> {t('et', 'and')} <a href="{NOTE}" {X}>{t('HAS, note de cadrage de novembre 2025', 'HAS, scoping note of November 2025')}</a></p>'
c1 = ''.join(f'<article class="card"><h3>{t(a, c)}</h3><p>{t(b, d)}</p>' + (f'<p style="margin-top:auto"><span class="tag">{t(*n)}</span></p>' if n else '') + '</article>\n  ' for a, b, c, d, n in MAIN)
c2 = ''.join(f'<article class="card"><h3>{t(a, c)}</h3><p>{t(b, d)}</p></article>\n  ' for a, b, c, d in ALSO)
main = f'''<main id="contenu">

<section class="hero" style="padding-bottom:48px"><div class="wrap" style="grid-template-columns:1fr">
 <div class="narrow"><span class="eyebrow">{t('Périménopause et ménopause', 'Perimenopause and menopause')}</span><h1>{t('Les principaux signes de la ménopause', 'The main signs of menopause')}</h1>
 <p class="lead">{t('Les signes cités par la Haute Autorité de santé (HAS). Aucune femme ne les vit forcément tous.', 'The signs listed by the French National Authority for Health (HAS). No woman necessarily has them all.')}</p></div>
</div></section>

<section class="alt" id="signes" style="padding-top:24px"><div class="wrap">
 <div class="sec-head"><h2>{t('Les quatre manifestations principales', 'The four main signs')}</h2></div>
 <div class="grid g2">
  {c1}</div>
 {src}
</div></section>

<section id="autres-signes"><div class="wrap">
 <div class="sec-head"><h2>{t('Les autres signes reconnus', 'Other recognised signs')}</h2></div>
 <div class="grid g3">
  {c2}</div>
 {src}
</div></section>

<section class="mist"><div class="wrap narrow">
  <div class="card"><h3>{t('Les repères de la HAS', 'Key facts from HAS')}</h3><ul class="checks">{li([
   ('La périménopause commence en moyenne vers 47 ans et dure environ 5 ans.', 'Perimenopause begins at around 47 on average and lasts about 5 years.'),
   ('La ménopause est confirmée après 12 mois sans règles, en moyenne à 51 ans.', 'Menopause is confirmed after 12 months without a period, at 51 on average.'),
   ('Pour 20 à 25 % des femmes, les troubles sont sévères et altèrent la qualité de vie.', 'For 20 to 25% of women, symptoms are severe and affect quality of life.'),
   ('Après 50 ans, environ 1 femme sur 3 est touchée par l’ostéoporose : parlez de vos os à votre médecin.', 'After 50, about 1 woman in 3 is affected by osteoporosis: talk to your doctor about your bones.')])}</ul></div>
</div></section>

<section id="alerte" class="mist"><div class="wrap">
 <div class="sec-head"><span class="eyebrow">{t('À ne pas laisser passer', 'Not to be ignored')}</span><h2>{t('Les signes d’alerte', 'Warning signs')}</h2></div>
 <div class="grid g2">
  <div class="card"><h3>{t('Urgence : appelez le 15 ou le 112', 'Emergency: call 15 (France) or 112')}</h3><ul class="dots">{li(urg)}</ul><p><b>{t('Idées suicidaires :', 'Suicidal thoughts:')}</b> {t('appelez le 3114, gratuit, 24 h/24. En danger immédiat, appelez le 15.', 'in France call 3114, free, 24/7. In immediate danger, call 15.')}</p></div>
  <div class="card"><h3>{t('Consultez rapidement un médecin', 'See a doctor quickly')}</h3><ul class="dots">{li(med)}</ul></div>
 </div>
</div></section>

<section class="alt" id="sources-signes"><div class="wrap narrow">
 <span class="eyebrow">{t('Sources', 'Sources')}</span><h2>{t('D’où vient cette liste', 'Where this list comes from')}</h2>
 <p>{t('Les signes et les chiffres de cette page viennent de deux documents de la Haute Autorité de santé. Les courtes explications sont une reformulation en mots simples. De nouvelles recommandations de la HAS sont attendues en 2027.', 'The signs and figures on this page come from two documents by the French National Authority for Health (HAS). The short explanations are a plain-language rewording. New HAS recommendations are expected in 2027.')}</p>
 <ul class="checks"><li><a href="{AVIS}" {X}>{t('Traitement hormonal de la ménopause, avis de la Commission de la transparence, septembre 2025 (PDF)', 'Menopausal hormone therapy, Transparency Committee opinion, September 2025 (PDF, in French)')}</a></li><li><a href="{NOTE}" {X}>{t('Prise en charge de la femme en période de périménopause et ménopause, note de cadrage, novembre 2025', 'Care of women in perimenopause and menopause, scoping note, November 2025 (in French)')}</a></li></ul>
 <p>{t('Les signes d’alerte ne font pas partie de cette liste. Pour en savoir plus :', 'The warning signs are not part of this list. To find out more:')} <a href="https://www.ameli.fr/assure/sante/themes/menopause" {X}>Ameli.fr</a></p>
 <p class="notice">{t('Cette page informe. Elle ne pose pas de diagnostic et ne remplace pas une consultation. N’arrêtez jamais un traitement sans l’avis de votre médecin.', 'This page is for information. It does not make a diagnosis and does not replace a consultation. Never stop a treatment without your doctor’s advice.')}</p>
</div></section>

<section><div class="wrap"><div class="band"><div><h2>{t('Suivez vos signes avec Mafo', 'Track your signs with Mafo')}</h2><p>{t('L’appli gratuite de la périménopause et de la ménopause : notez vos symptômes et arrivez préparée à votre consultation.', 'The free app for perimenopause and menopause: note your symptoms and arrive prepared for your appointment.')}</p></div><div><a class="btn" href="mafo.html">{t('Découvrir Mafo', 'Discover Mafo')}</a></div></div></div></section>

</main>'''
p = open('a-propos.html', encoding='utf-8').read()
p = re.sub(r'<main id="contenu">.*?</main>', lambda m: main, p, flags=re.S)
TT = t('Les principaux signes de la ménopause · Mussima', 'The main signs of menopause · Mussima')
DD = t('Bouffées de chaleur, sueurs nocturnes, sommeil, humeur, articulations : les principaux signes de la ménopause selon la Haute Autorité de santé (HAS).', 'Hot flushes, night sweats, sleep, mood, joints: the main signs of menopause according to the French National Authority for Health (HAS).')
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
print(len(MAIN), len(ALSO), 'déjà traduits :', [a for a in T if a in have])

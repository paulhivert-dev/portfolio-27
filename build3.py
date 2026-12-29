#!/usr/bin/env python3
"""Génère le site dans la DA « papier » à partir des projets de frostbird.fr.

    python3 build3.py        → maquette/v3/  (accueil + 4 catégories + 25 projets)

Les données viennent de data/frostbird.json (titres, sous-titres, descriptions,
étapes de production, visuels), relevées sur frostbird.fr. Les images ont été
téléchargées dans maquette/assets/img/fb/.
"""

import html
import json
import os
import shutil

ROOT = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(ROOT, 'maquette', 'v3')
DATA = json.load(open(os.path.join(ROOT, 'data', 'frostbird.json')))

e = html.escape

# l'ordre d'affichage des catégories, et leur dessin
CATS = [
    ('branding', 'Branding', 'Logos, identités visuelles, chartes. Des marques qu\'on reconnaît de loin.', '#7c5cff', '◆'),
    ('design', 'Design graphique', 'Affiches, packaging, réseaux sociaux, motion. Tout ce qui doit se voir.', '#f0893a', '●'),
    ('web', 'Web & Apps', 'Sites vitrines, pages de lancement, applications.', '#2f6fd0', '■'),
    ('photo', 'Photographie', 'Produit, restaurant, sport. Des images qui racontent une marque.', '#1fa97a', '▲'),
]
CAT_NAME = {c[0]: c[1] for c in CATS}
# Un projet vit sous une seule catégorie (son dossier, son URL : le champ
# 'cat'), mais peut être listé dans plusieurs. 'cats' porte cette liste quand
# elle existe ; sinon la catégorie principale fait office de liste à un seul
# élément. Les liens restent toujours construits sur 'cat', donc une fiche
# listée deux fois n'a jamais deux adresses.
BY_CAT = {c[0]: [p for p in DATA if c[0] in (p.get('cats') or [p['cat']])] for c in CATS}


def rel(d):
    return '../' * d


def img(d, path):
    """Un chemin d'image de frostbird.fr devient un chemin local."""
    return f"{rel(d)}assets/img/fb{path.replace('/assets/img', '')}"


def head(d, title, desc=''):
    return f'''<!doctype html>
<html lang="fr" data-titres="barconat">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Instrument+Serif:ital@0;1&family=Inter:wght@300;400;500&family=Quicksand:wght@400;500;600;700&display=swap" rel="stylesheet">
<link rel="stylesheet" href="{rel(d)}assets/css/v3.css">
</head>
<body>
'''


def header(d, current=None):
    def one(slug, name):
        mark = ' aria-current="page"' if slug == current else ''
        return f'<a href="{rel(d)}projets/{slug}/"{mark}>{e(name)}</a>'
    links = ''.join(one(c[0], c[1]) for c in CATS)
    return f'''<header>
  <div class="wrap">
    <a class="brand" href="{rel(d)}index.html">paulfolio<sup>®</sup></a>
    <nav>{links}<a href="{rel(d)}index.html#contact">Contact</a></nav>
    <a class="cta-top" href="{rel(d)}index.html#contact">Travaillons ensemble <span>↗</span></a>
    <button class="burger" type="button" aria-label="Menu" aria-expanded="false" aria-controls="mm"><i></i><i></i></button>
  </div>
</header>
<div class="mobile-menu" id="mm" hidden>{links}<a href="{rel(d)}index.html#contact">Contact</a></div>
'''


def footer(d):
    return f'''<footer>
  <div class="wrap">
    <span class="mono">© 2026 Paul Hivert — La Baule · Nantes · Paris</span>
    <nav class="foot-links">
      <a href="mailto:Paulhivert1999@gmail.com">Paulhivert1999@gmail.com</a>
      <a href="tel:+33679488076">06 79 48 80 76</a>
    </nav>
  </div>
</footer>
<script src="{rel(d)}assets/js/v3.js"></script>
</body>
</html>
'''


def work_card(p, d, n, page=None):
    """Carte de la grille de catégorie.

    Elle servait la première image du projet recadrée en 4/3. Or sur les 26
    projets, aucune n'était une photo : c'étaient des visuels de marque, souvent
    sur fond transparent, qui se posaient tous sur le même gris clair. Les logos
    clairs (Atlantic, Spike) y disparaissaient et les pâles (Climatek) viraient
    au délavé — une grille terne, sans contraste ni couleur.

    Elle reprend donc le traitement du carrousel : le logo seul sur le fond de
    marque du projet, choisi pour qu'il s'y détache. Les vraies images du projet
    restent sur sa fiche, où elles ont la place de se voir.

    Une exception : la page photographie. Là, le travail EST l'image — mettre le
    logo du client à sa place reviendrait à cacher ce qu'on vient voir. Ses trois
    projets ouvrent tous sur une vraie photo (vérifié : écart-type de 38 à 84,
    quand un visuel de marque plafonne vers 22), donc on la sert telle quelle."""
    # 'vignette' désigne la photo choisie pour la carte. Sans elle on prenait la
    # première image du projet, qui est son ouverture de fiche et pas forcément
    # celle qui résume le mieux la série en petit format.
    photo = p.get('vignette') or next(
        (s for s in p['images'] if 'logo' not in s.rsplit('/', 1)[-1]), None)
    if page == 'photo' and photo:
        # Une vignette verticale perd la moitié de sa hauteur dans une carte 4/3.
        # 'vignette_pos' dit où caler ce qu'on garde quand le centre ne tombe
        # pas sur le sujet.
        pos = (f' style="object-position:{e(p["vignette_pos"])}"'
               if p.get('vignette_pos') else '')
        visuel = f'<img class="shot" src="{img(d, photo)}"{pos} alt="" loading="lazy">'
    else:
        visuel = cover_logo(p, d)
    return f'''<a class="work reveal" href="{rel(d)}projets/{p['cat']}/{p['slug']}/">
  <span class="visual">{visuel}</span>
  <div class="work-bas">
    <span class="work-n mono">{n:02d}</span>
    <div class="work-txt"><h3>{e(p['titre'])}</h3><p>{e(p['sous'])}</p></div>
    <span class="work-date mono">{e(p['date'])}</span>
  </div>
</a>'''


def cover_logo(p, d, alt=''):
    """Visuel de carrousel : le logo seul sur un aplat, comme pour Frostbird.
    Le fond vient du champ 'fond' des données — il n'est pas décoratif, il est
    choisi pour que le logo s'y détache : encre sous un logo clair, papier sous
    un logo sombre, et la couleur de marque quand le projet en a une. Huit
    logos (Raffiné, Birdz, Spike, Deezer…) sont sombres et disparaissaient sur
    le gris foncé qui servait de fond par défaut."""
    # 'logo_carte' permet de servir une autre version que le logo courant :
    # Rooster est violet sur transparent (soit la couleur de son propre fond)
    # et First Touch est un SVG noir ; tous deux ont une variante blanche.
    src = img(d, p.get('logo_carte') or p['logo'])
    return (f'<span class="aplat" style="background:{p["fond"]}"></span>'
            f'<img class="logo" src="{src}" alt="{e(alt)}" loading="lazy">')


def slide(p, i, d=0):
    """Une diapositive : l'image, puis son reflet au sol (la même image
    retournée, estompée) — c'est lui qui pose les projets sur un plan."""
    v = cover_logo(p, d, p['titre'])
    vr = cover_logo(p, d)          # le reflet : même dessin, sans texte de remplacement
    return f'''<a class="slide" data-cat="{p['cat']}" data-i="{i}"
   data-tag="{e(p['tag'])}" data-date="{e(p['date'])}"
   data-titre="{e(p['titre'])}" data-sub="{e(p['sous'])}"
   href="{rel(d)}projets/{p['cat']}/{p['slug']}/">
  <span class="visual">{v}</span>
  <span class="reflet" aria-hidden="true">{vr}</span>
</a>'''


# Le nombre de projets était écrit en toutes lettres dans le héros ; il y est
# resté à vingt-cinq pendant deux ajouts. Il se déduit maintenant des données.
EN_LETTRES = {
    24: 'Vingt-quatre', 25: 'Vingt-cinq', 26: 'Vingt-six', 27: 'Vingt-sept',
    28: 'Vingt-huit', 29: 'Vingt-neuf', 30: 'Trente', 31: 'Trente et un',
    32: 'Trente-deux', 33: 'Trente-trois', 34: 'Trente-quatre',
    35: 'Trente-cinq',
}


# Logos clairs du dossier clients : mesurés à une luminance médiane > 215, ils
# disparaîtraient sur le crème. Ils vont donc sur une bande sombre, qui sert
# aussi de respiration entre le héros et les projets. Karucoco y entre avec sa
# version en ligne — celle que sa charte destine aux bandeaux, aux en-têtes et
# aux bracelets, « quand la hauteur manque » — et non avec son logo empilé, qui
# serait servi ici bien en dessous de la taille minimale que la marque se donne.
# Elle y est aplatie en crème, comme les autres marques de la bande : ses trois
# couleurs en faisaient la seule tache vive d'une rangée de logos clairs. Les
# réserves des anneaux sont conservées, donc les C restent ouverts et le nom se
# lit encore à 102 px de large. Le logo de la fiche et de la carte, lui, garde
# ses couleurs.
CLIENTS_BLANCS = [
    ('karucoco-ligne', 'Karucoco Parc'),
    ('ligue-1', 'Ligue 1'), ('europa-league', 'UEFA Europa League'),
    ('youth-league', 'UEFA Youth League'),
    ('climatek', 'Climatek Caraïbes'), ('le-charles', 'Le Charles'),
    ('chikin-bang', 'Chikin Bang'), ('somar', 'Somar'),
    ('oh-damned', 'Oh Damned'), ('happy-propaganda', 'Happy Propaganda'),
    ('cupidex', 'Cupidex'),
]

METHODE = [
    ('01', 'Comprendre', "On parle de votre marque, de vos clients, et de ce qui doit changer. "
                         "Je pose le problème avant de dessiner quoi que ce soit."),
    ('02', 'Chercher', "Pistes, références, croquis. On tranche tôt pour ne garder qu'une "
                       "direction et la creuser vraiment."),
    ('03', 'Concevoir', "La direction se construit : signe, typographie, couleurs, mise en page. "
                       "Vous voyez le travail avancer, pas une révélation finale."),
    ('04', 'Livrer', "Fichiers sources, déclinaisons, règles d'usage. Vous repartez autonome, "
                     "sans dépendre de moi pour la moindre affiche."),
]


# ------------------------------------------------------------------ accueil
# Le projet qui ouvre le carrousel. L'anneau démarre sur sa première
# diapositive (pos = 0 côté script), il suffit donc de faire tourner la liste.
OUVERTURE = 'frostbird'

# Le carrousel est circulaire : la carte posée juste à gauche de l'ouverture
# est la dernière de l'anneau. Pour placer un projet à côté de Frostbird on le
# met donc en queue, et non devant. Cela ne concerne que l'accueil : DATA garde
# son ordre, qui commande les pages de catégorie et les liens précédent/suivant.
AVANT_OUVERTURE = 'karucoco'


def build_home():
    d = 0
    # On fait tourner la liste plutôt que de déplacer un seul projet : l'ordre
    # relatif est conservé, seul le point de départ change. DATA garde son ordre
    # propre, qui sert aux pages de catégorie et aux liens précédent/suivant.
    depart = next((i for i, p in enumerate(DATA) if p['slug'] == OUVERTURE), 0)
    anneau = DATA[depart:] + DATA[:depart]
    voisin = next((p for p in anneau if p['slug'] == AVANT_OUVERTURE), None)
    if voisin:
        anneau = [p for p in anneau if p is not voisin] + [voisin]
    slides = ''.join(slide(p, i) for i, p in enumerate(anneau))

    suite = ''.join(
        f'<img src="assets/img/fb/clients/couleur/{s}.webp" alt="{e(n)}" loading="lazy">'
        for s, n in CLIENTS_BLANCS)
    metiers = ''.join(
        f'''<a class="metier reveal" href="projets/{s}/">
          <span class="metier-mark" style="background:{c}">{m}</span>
          <h3>{e(nom)}</h3>
          <p>{e(desc)}</p>
          <span class="metier-n mono">{len(BY_CAT[s]):02d} projets <i>→</i></span>
        </a>''' for s, nom, desc, c, m in CATS)
    methode = ''.join(
        f'''<div class="step reveal"><span class="num">{num}</span>
          <h3>{e(titre)}</h3><p>{e(txt)}</p></div>''' for num, titre, txt in METHODE)

    body = f'''<main>
  <div class="wrap hero">
    <div class="seal" aria-hidden="true">
      <svg viewBox="0 0 100 100">
        <defs>
          <!-- Deux arcs au lieu d'un cercle entier. Sur un cercle complet, la
               moitié basse du texte se retrouve la tête en bas : c'est ce qui
               le rendait illisible. Ici l'arc du haut va de gauche à droite par
               le sommet (balayage 1), le texte se pose à l'extérieur ; celui du
               bas va de gauche à droite par le creux (balayage 0), le texte se
               pose à l'intérieur. Dans les deux cas il reste debout.
               Les rayons diffèrent (39 et 44) pour que les deux bandes de
               lettres se retrouvent à la même distance du centre. -->
          <path id="sh" fill="none" d="M 11.29,54.75 A 39.0,39.0 0 1 1 88.71,54.75"/>
          <path id="sb" fill="none" d="M 7.92,62.86 A 44.0,44.0 0 0 0 92.08,62.86"/>
        </defs>
        <g fill="#121110" font-family="Inter,sans-serif" font-size="7.6" letter-spacing="1.3">
          <text><textPath href="#sh" startOffset="50%" text-anchor="middle">DIRECTEUR ARTISTIQUE</textPath></text>
          <text><textPath href="#sb" startOffset="50%" text-anchor="middle">CHEF DE PROJETS</textPath></text>
          <circle cx="9.41" cy="58.63" r="1.4"/>
          <circle cx="90.59" cy="58.63" r="1.4"/>
        </g>
      </svg>
      <span>✦</span>
    </div>


    <div class="stage">
    <h1 class="display titre-eclate">
      <span class="ln"><i>the</i><i>journey</i></span>
      <span class="ln"><i>of</i></span>
      <span class="ln"><i>my</i><i>art</i></span>
    </h1>
      <div class="orbit">
        <div class="portrait"><img src="assets/img/projects/_portrait-cadre.jpg" alt="Portrait de Paul Hivert"></div>

        <div class="pane pane--tag p-t1">
          <span class="ico" style="background:linear-gradient(145deg,#9b7dff,#6f49f0)">◆</span>
          <span class="txt"><b>Identités</b><small>Du signe au guide de marque.</small></span>
        </div>
        <div class="pane pane--tag p-t3">
          <span class="ico" style="background:linear-gradient(145deg,#4fd3a4,#17a177)">▲</span>
          <span class="txt"><b>Photographie</b><small>Produit, sport, restaurant.</small></span>
        </div>
        <div class="pane pane--tag p-t2">
          <span class="ico" style="background:linear-gradient(145deg,#ffa95e,#e8742a)">●</span>
          <span class="txt"><b>Design graphique</b><small>Affiches, packaging, menus.</small></span>
        </div>
        <div class="pane pane--tag p-t4">
          <span class="ico" style="background:linear-gradient(145deg,#5d94e4,#2358b8)">■</span>
          <span class="txt"><b>Web &amp; Apps</b><small>Vitrines, pages de lancement.</small></span>
        </div>
        <div class="pane pane--tag p-t5">
          <span class="ico" style="background:linear-gradient(145deg,#2a2927,#111)">◇</span>
          <span class="txt"><b>Direction artistique</b><small>Du premier croquis au livré.</small></span>
        </div>
        <div class="pane pane--logo p-l1">
          <img src="assets/img/fb/clients/couleur/deezer.webp" alt="Deezer" loading="lazy">
          <small>Motion design</small>
        </div>
        <div class="pane pane--logo p-l2">
          <img src="assets/img/fb/clients/couleur/spike.webp" alt="Spike" loading="lazy">
          <small>Identité de marque</small>
        </div>
      </div>

      <p class="note note--l"><span class="rule"></span>
        <b>Ils m'ont confié leur image</b>Restaurants, clubs, marques, artistes.
        <span class="stack"><i style="background-image:url(assets/img/fb/clients/couleur/raffine.webp)"></i><i style="background-image:url(assets/img/fb/clients/couleur/gomu.webp)"></i><i style="background-image:url(assets/img/fb/clients/couleur/birdz.webp)"></i><i style="background-image:url(assets/img/fb/clients/couleur/deezer.webp)"></i><i class="more">+</i></span>
      </p>
      <p class="note note--r"><span class="ast">✦</span><span class="rule"></span>
        <b>{EN_LETTRES[len(DATA)]} projets livrés</b>De la marque locale au club de Ligue 1.
      </p>
    </div>
    <p class="lede">Directeur artistique et chef de projets, entre La Baule, Nantes
      et Paris. Du premier croquis jusqu'au fichier livré.</p>
    <div class="actions">
      <a class="btn btn--dark" href="#works">Voir les projets <span class="dot">→</span></a>
      <a class="btn btn--light" href="#contact"><span class="dot">✦</span> Me contacter</a>
    </div>
  </div>

  <section class="bande-clients" aria-label="Ils m'ont confié leur image">
    <p class="bc-titre mono">Quelques marques accompagnées</p>
    <div class="bc-piste">
      <div class="bc-suite">{suite}</div>
      <div class="bc-suite" aria-hidden="true">{suite}</div>
    </div>
  </section>

  <section id="works">
    <div class="wrap">
      <div class="section-head reveal">
        <h2 class="display">Les projets</h2>
        <p>{len(DATA)} projets menés de la première intention jusqu'à la livraison,
           seul ou au sein de l'agence Frostbird.</p>
      </div>
    </div>

    <div class="carousel" data-carousel>
      <button class="car-arrow car-prev" type="button" aria-label="Projet précédent">‹</button>
      <div class="car-stage">{slides}</div>
      <button class="car-arrow car-next" type="button" aria-label="Projet suivant">›</button>
    </div>

    <div class="wrap car-info">
      <p class="mono car-meta"></p>
      <h3 class="display car-titre"></h3>
      <p class="car-sub"></p>
      <a class="btn btn--dark car-lien" href="#">Voir le projet <span class="dot">→</span></a>
      <div class="car-foot">
        <span class="car-count mono"></span>
        <span class="car-bar"><i></i></span>
        <span class="mono car-hint">Glissez ou utilisez les flèches</span>
      </div>
    </div>
  </section>

  <section id="metiers">
    <div class="wrap">
      <div class="section-head reveal">
        <h2 class="display">Quatre métiers</h2>
        <p>Rarement un seul à la fois : une identité finit en affiche, une affiche
           appelle une photo, et le tout finit en ligne.</p>
      </div>
      <div class="metiers">{metiers}</div>
    </div>
  </section>

  <section id="methode">
    <div class="wrap">
      <div class="section-head reveal">
        <h2 class="display">Comment on travaille</h2>
        <p>Quatre temps, les mêmes depuis le premier logo. Vous savez toujours
           où en est le projet.</p>
      </div>
      <div class="steps">{methode}</div>
    </div>
  </section>

  <section class="cta-band" id="contact">
    <div class="wrap">
      <h2 class="display">Prêt à donner vie <em>à votre projet ?</em></h2>
      <p>Une identité à poser, une campagne à lancer, un site à dessiner.
         Dites-moi où vous en êtes, je vous dis comment on s'y prend.</p>
      <div class="actions">
        <a class="btn btn--dark" href="mailto:Paulhivert1999@gmail.com">Paulhivert1999@gmail.com <span class="dot">→</span></a>
        <a class="btn btn--light" href="tel:+33679488076">06 79 48 80 76</a>
      </div>
    </div>
  </section>
</main>
'''
    write('index.html', head(d, 'Paul Hivert — Directeur artistique · Chef de projets',
                             f'Branding, design graphique, web et photographie. {len(DATA)} projets.') + header(d) + body + footer(d))


# -------------------------------------------------------------- catégories
def build_category(slug, name, desc, color, mark):
    d = 2
    items = BY_CAT[slug]
    cards = ''.join(work_card(p, d, i + 1, slug) for i, p in enumerate(items))
    others = ''.join(
        f'<a class="btn btn--light" href="{rel(d)}projets/{s}/">{e(n)} <span class="dot" style="background:{c}">{m}</span></a>'
        for s, n, _, c, m in CATS if s != slug)
    body = f'''<main>
  <div class="wrap page-head">
    <a class="back" href="{rel(d)}index.html#works">← Tous les projets</a>
    <p class="mono" style="margin-top:2rem">{len(items):02d} projets</p>
    <h1 class="display">{e(name)}</h1>
    <p class="sub">{e(desc)}</p>
  </div>
  <div class="wrap"><div class="works">{cards}</div></div>

  <section>
    <div class="wrap">
      <div class="section-head"><h2 class="display">Les autres métiers</h2></div>
      <div class="actions" style="justify-content:flex-start">{others}</div>
    </div>
  </section>
</main>
'''
    write(f'projets/{slug}/index.html',
          head(d, f'{name} — Paul Hivert', desc) + header(d, slug) + body + footer(d))


# ------------------------------------------------------------ fiche projet
def build_project(p, prev, nxt):
    d = 3
    facts = ''.join(f'<dt>{e(k)}</dt><dd>{e(v)}</dd>' for k, v in p['meta'].items())
    steps = ''.join(f'''<div class="step reveal"><span class="num">{e(n)}</span>
      <h3>{e(t)}</h3><p>{e(x)}</p></div>''' for n, t, x in p['steps'])
    # La galerie mélangeait images et vidéos dans la même balise <img>. Le
    # fichier existait bien, mais une <img src="...mp4"> n'affiche rien : la
    # vidéo des coulisses Birdz était dans les données depuis le début sans
    # jamais apparaître. Une vidéo sort aussi de la visionneuse, qui ne sait
    # montrer que des images — elle se lit sur place.
    morceaux, nimg = [], 0
    for s in p['images']:
        if s.lower().rsplit('.', 1)[-1] in ('mp4', 'webm', 'mov'):
            aff = p.get('affiche_video')
            pa = f' poster="{img(d, aff)}"' if aff else ''
            # Sans affiche, il faut charger les métadonnées pour que la première
            # image s'affiche : autrement le lecteur reste un rectangle vide.
            # Avec une affiche, on ne télécharge rien tant qu'on ne lance pas.
            charge = 'none' if aff else 'metadata'
            leg = p.get('legende_video') or 'Vidéo du projet'
            morceaux.append(
                f'<figure class="clip"><video src="{img(d, s)}"{pa} muted loop playsinline '
                f'preload="{charge}" controls></video>'
                f'<figcaption>{e(leg)}</figcaption></figure>')
        else:
            nimg += 1
            morceaux.append(
                f'<figure><button type="button" aria-label="Agrandir {e(p["titre"])} — {nimg}">'
                f'<img src="{img(d, s)}" alt="{e(p["titre"])} — visuel {nimg}" loading="lazy">'
                f'</button></figure>')
    gal = ''.join(morceaux)
    desc = ''.join(f'<p>{e(x)}</p>' for x in p['desc']) or f"<p>{e(p['sous'])}</p>"
    # Lien vers le site en ligne, pour les projets qui en ont un. rel=noopener
    # est indispensable avec target=_blank : sans lui la page ouverte garde une
    # poignée sur celle-ci via window.opener.
    visite = (f'<a class="btn btn--dark visite" href="{e(p["site"])}" target="_blank"'
              f' rel="noopener noreferrer">Voir le site en ligne <span class="dot">↗</span></a>'
              if p.get('site') else '')
    pn = '<nav class="pn">'
    pn += (f'<a href="../{prev["slug"]}/"><span class="mono">← Précédent</span><b>{e(prev["titre"])}</b></a>'
           if prev else '<span></span>')
    pn += (f'<a class="next" href="../{nxt["slug"]}/"><span class="mono">Suivant →</span><b>{e(nxt["titre"])}</b></a>'
           if nxt else '<span></span>')
    pn += '</nav>'
    body = f'''<main>
  <div class="wrap page-head">
    <a class="back" href="../">← {e(CAT_NAME[p['cat']])}</a>
    <p class="mono" style="margin-top:2rem">{e(p['tag'])} · {e(p['date'])}</p>
    <h1 class="display">{e(p['titre'])}</h1>
    <p class="sub">{e(p['sous'])}</p>
  </div>

  <div class="wrap">
    <div class="project-top">
      <div class="desc">{desc}</div>
      <div>
        <dl class="facts">{facts}</dl>
        {visite}
      </div>
    </div>
  </div>

  <section>
    <div class="wrap">
      <div class="section-head"><h2 class="display">Le processus</h2></div>
      <div class="steps">{steps}</div>
    </div>
  </section>

  <div class="wrap"><div class="gallery{' gallery--solo' if len(morceaux) == 1 else ''}">{gal}</div>{pn}</div>
</main>
'''
    write(f'projets/{p["cat"]}/{p["slug"]}/index.html',
          head(d, f'{p["titre"]} — Paul Hivert', p['sous']) + header(d, p['cat']) + body + footer(d))


def write(path, content):
    full = os.path.join(OUT, path)
    os.makedirs(os.path.dirname(full), exist_ok=True)
    open(full, 'w').write(content)


if __name__ == '__main__':
    shutil.rmtree(os.path.join(OUT, 'projets'), ignore_errors=True)
    os.makedirs(OUT, exist_ok=True)
    # Les pages vivent dans maquette/v3/ : on y rend les ressources visibles.
    # Le lien est RELATIF — en absolu il pointait vers le dossier iCloud de cette
    # machine, ce qui ne veut rien dire dans un dépôt ni chez un hébergeur.
    link = os.path.join(OUT, 'assets')
    if os.path.islink(link) and os.readlink(link) != '../assets':
        os.unlink(link)
    if not os.path.exists(link):
        os.symlink('../assets', link)
    build_home()
    n = 1
    for slug, name, desc, color, mark in CATS:
        build_category(slug, name, desc, color, mark)
        n += 1
        # BY_CAT sert à LISTER (un projet peut y figurer dans deux catégories) ;
        # ici on GÉNÈRE, et chaque fiche ne doit l'être qu'une fois, sous sa
        # catégorie propre. Sans ce filtre la fiche était écrite deux fois, la
        # seconde écrasant la première, et ses liens précédent/suivant
        # pointaient vers des dossiers voisins qui n'existent pas.
        propres = [p for p in DATA if p['cat'] == slug]
        for i, p in enumerate(propres):
            build_project(p, propres[i - 1] if i else None,
                          propres[i + 1] if i + 1 < len(propres) else None)
            n += 1
    print(f'{n} pages générées dans {OUT}')

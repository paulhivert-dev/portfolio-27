#!/usr/bin/env python3
"""Génère la maquette statique (accueil + 6 catégories + 29 pages projets)
à partir de data/site.json (contenu récupéré sur www.paulhivert.com).

    python3 build.py
"""
import json, os, html, shutil

ROOT = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(ROOT, 'maquette')
DATA = json.load(open(os.path.join(ROOT, 'data', 'site.json')))
CATS = DATA['cats']
HOME_CATS = DATA['home_cats']          # ordre + covers de l'accueil
NAV = [(c['slug'], c['label']) for c in HOME_CATS]

SOFTWARES = [('Photoshop', 95), ('Illustrator', 90), ('Indesign', 88), ('Lightroom', 85),
             ('Premiere Pro', 90), ('After Effects', 75), ('Blender', 60)]
SKILLS = ['Logos', 'Affiches', 'Flyers', 'Motions Designs', 'Brochures', 'Cartes de visites',
          'Packagings', 'Photographies', 'Vidéos', 'Gestion de projets']

e = html.escape


def rel(depth):
    return '../' * depth


def img(depth, src):
    return f'{rel(depth)}assets/img{src}'


def head(depth, title):
    return f'''<!doctype html>
<html lang="fr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Jost:wght@200;300;400&display=swap" rel="stylesheet">
<link rel="stylesheet" href="{rel(depth)}assets/css/style.css">
</head>
<body>
<div class="site-bg" aria-hidden="true">
  <div class="fog"></div><div class="swirl"></div><div class="vignette"></div><div class="grain"></div>
</div>
'''


def header(depth, current=None):
    r = rel(depth)
    links = ''
    for slug, label in NAV:
        cur = ' aria-current="page"' if slug == current else ''
        links += f'<a href="{r}projets/{slug}/"{cur}>{e(label)}</a>'
    contacts = f'<a href="{r}index.html#contacts">Contacts</a>'
    return f'''<header class="site-header" id="hdr">
  <div class="wrap bar">
    <a class="brand" href="{r}index.html">paulfolio</a>
    <nav>{links}{contacts}</nav>
    <button class="burger" type="button" aria-label="Ouvrir le menu" aria-expanded="false" aria-controls="mobile-menu"><span><i></i><i></i></span></button>
  </div>
</header>
<div id="mobile-menu" class="mobile-menu" hidden><nav>{links}{contacts}</nav></div>
'''


def footer(depth):
    return f'''<footer id="contacts">
  <div class="wrap">
    <p class="eyebrow"><b>03</b> — contact <i></i></p>
    <h2 class="display">contacts</h2>
    <div class="coord">
      <a href="mailto:Paulhivert1999@gmail.com">Paulhivert1999@gmail.com</a>
      <a href="tel:+33679488076">06 79 48 80 76</a>
    </div>
    <div class="foot"><span>© 2026 Paul Hivert</span><span>Saint-Nazaire — Nantes</span></div>
  </div>
</footer>
<script src="{rel(depth)}assets/js/site.js"></script>
</body>
</html>
'''


def cat_card(depth, c):
    return (f'<a class="tile" href="{rel(depth)}projets/{c["slug"]}/"><img src="{img(depth, c["cover"])}" alt="" loading="lazy">'
            f'<div class="veil"></div><span class="num">{c["num"]}</span>'
            f'<span class="name">{e(c["label"])}</span><span class="see"><i></i>Voir</span></a>')


# ---------------------------------------------------------------- accueil
def build_home():
    d = 0
    chips = ''.join(
        f'<li><button type="button" class="chip" aria-expanded="false" aria-label="{n} — niveau {lvl}%" style="--lvl:{lvl}%">'
        f'{n}<span class="pct">{lvl}%</span><span class="bar"></span></button></li>' for n, lvl in SOFTWARES)
    skills = ''.join(f'<li>{s}</li>' for s in SKILLS)
    cards = ''.join(cat_card(d, c) for c in HOME_CATS)
    body = f'''<main>
  <div class="hero-decor" aria-hidden="true">
    <div class="frame">
      <img src="assets/img/decor/sky-wide.webp" alt="">
    </div>
    <div class="veil"></div><div class="grain"></div>
  </div>

  <section class="hero hero--decor" id="top">
    <p class="kicker">Portfolio — 2026</p>
    <h1 class="display">paul hivert</h1>
    <div class="rule"></div>
    <p class="sub">Directeur artistique &nbsp;·&nbsp; Chef de projets</p>
    <a href="#a-propos" class="scroll"><i></i>Découvrir</a>
  </section>

  <section id="a-propos">
    <div class="wrap">
      <p class="eyebrow reveal"><b>01</b> — à propos <i></i></p>
      <div class="about">
        <div class="portrait reveal"><img src="assets/img/projects/_portrait.jpg" alt="Portrait de Paul Hivert"></div>
        <div>
          <h2 class="display reveal">paul</h2>
          <p class="roles reveal">Directeur artistique &nbsp;·&nbsp; Chef de projets</p>
          <div class="txt reveal">
            <p>Cela fait désormais 26 ans que je peaufine ce portfolio. En effet, je suis né le 20 novembre 1999 à Saint-Nazaire. Passé 18 ans, je débarque au sein du navire LISAA afin d’entreprendre une prépa Arts Appliqués avant de continuer sur un Bachelor Design Graphique.</p>
            <p>Depuis mes débuts en graphisme, j’ai été habitué à pratiquer dans tous les domaines : logos, affiches, vidéos, flyers, motion design, brochures, cartes de visites, packaging, mais aussi de la vidéo, de la photographie et tout ce qui existe dans les domaines du design graphique.</p>
          </div>
          <p class="label reveal">Logiciels</p>
          <ul class="soft reveal">{chips}</ul>
          <p class="label reveal">Compétences</p>
          <ul class="skills reveal">{skills}</ul>
        </div>
      </div>
    </div>
  </section>

  <section id="projets">
    <div class="wrap">
      <p class="eyebrow reveal"><b>02</b> — projets <i></i></p>
      <h2 class="display reveal" style="margin:0 0 3rem;font-size:clamp(1.8rem,5vw,3.4rem)">sélection</h2>
      <div class="grid reveal">{cards}</div>
    </div>
  </section>

  <section class="cta">
    <div class="wrap">
      <h2 class="display reveal">prêt à donner vie à votre projet ?</h2>
      <p class="reveal">Direction artistique, identité, affiches, motion… Discutons de votre prochain projet et donnons-lui une vraie présence.</p>
      <a class="btn reveal" href="#contacts">Travaillons ensemble</a>
    </div>
  </section>
</main>
'''
    write('index.html', head(d, 'Paul Hivert — Directeur artistique · Chef de projets') + header(d) + body + footer(d))


# ---------------------------------------------------------------- catégories
def build_category(c):
    d = 2
    slug = c['slug']
    projs = ''.join(
        f'<a class="proj" href="{p["slug"]}/"><div class="cover"><img src="{img(d, p["cover"])}" alt="{e(p["title"])} — {e(p["tag"])}" loading="lazy">'
        f'<span class="tag">{e(p["tag"])}</span></div><h2>{e(p["title"])}</h2><p class="desc">{e(p["desc"])}</p></a>'
        for p in c['projects'])
    others = ''.join(cat_card(d, oc) for oc in HOME_CATS if oc['slug'] != slug)
    body = f'''<main class="page">
  <div class="wrap">
    <a class="back" href="{rel(d)}index.html#projets">← Tous les projets</a>
    <div class="cat-head">
      <p class="eyebrow" style="margin:2.5rem 0 0"><b>{c["num"]}</b> — {e(c["kicker"])} <i></i></p>
      <h1 class="display">{e(c["title"])}</h1>
    </div>
    <div class="projects">{projs}</div>
    <nav class="others">
      <p class="eyebrow">Autres catégories <i></i></p>
      <div class="grid grid--5">{others}</div>
    </nav>
  </div>
</main>

<section class="cta">
  <div class="wrap">
    <h2 class="display">prêt à donner vie à votre projet ?</h2>
    <p>Direction artistique, identité, affiches, motion… Discutons de votre prochain projet et donnons-lui une vraie présence.</p>
    <a class="btn" href="{rel(d)}index.html#contacts">Travaillons ensemble</a>
  </div>
</section>
'''
    write(f'projets/{slug}/index.html', head(d, f'{c["title"]} — Paul Hivert') + header(d, slug) + body + footer(d))


# ---------------------------------------------------------------- détail projet
def build_project(c, p, prev, nxt):
    d = 3
    slug = c['slug']
    video = (f'<a href="{e(p["video"])}" target="_blank" rel="noopener noreferrer" class="btn" style="margin-top:2.2rem">{e(p["video_label"])}</a>'
             if p.get('video') else '')
    cols = p.get('cols', '1')
    figs = ''
    for i, im in enumerate(p['images']):
        style = f' style="aspect-ratio:{im["ar"]}"' if im.get('ar') else ''
        dims = f' width="{im["w"]}" height="{im["h"]}"' if im.get('w') else ''
        lazy = ' loading="lazy"' if i > 0 else ''
        figs += (f'<figure><button type="button" aria-label="Agrandir {e(p["title"])} — {i + 1}"{style}>'
                 f'<img src="{img(d, im["src"])}" alt="{e(im["alt"])}"{dims}{lazy}></button></figure>')
    pn = '<nav class="pn">'
    pn += (f'<a class="prev" href="../{prev["slug"]}/"><span class="mono">← Précédent</span><strong>{e(prev["title"])}</strong></a>'
           if prev else '<span></span>')
    pn += (f'<a class="next" href="../{nxt["slug"]}/"><span class="mono">Suivant →</span><strong>{e(nxt["title"])}</strong></a>'
           if nxt else '<span></span>')
    pn += '</nav>'
    others = ''.join(cat_card(d, oc) for oc in HOME_CATS if oc['slug'] != slug)
    body = f'''<main class="page">
  <div class="wrap">
    <a class="back" href="../">← {e(c["title"])}</a>
    <div class="detail">
      <div class="side">
        <p class="kind">{e(p["tag"])}</p>
        <h1 class="display">{e(p["title"])}</h1>
        <p class="desc">{e(p["desc"])}</p>
        {video}
        <dl>
          <div><dt>Catégorie</dt><dd>{e(c["title"])}</dd></div>
          <div><dt>Type</dt><dd>{e(p["tag"])}</dd></div>
          <div><dt>Année</dt><dd>{e(p["year"])}</dd></div>
        </dl>
      </div>
      <div class="gallery gallery--{cols}">{figs}</div>
    </div>
    {pn}
    <nav class="others">
      <p class="eyebrow">Autres catégories <i></i></p>
      <div class="grid grid--5">{others}</div>
    </nav>
  </div>
</main>
'''
    write(f'projets/{slug}/{p["slug"]}/index.html',
          head(d, f'{p["title"]} — {c["title"]} — Paul Hivert') + header(d, slug) + body + footer(d))


def write(path, content):
    full = os.path.join(OUT, path)
    os.makedirs(os.path.dirname(full), exist_ok=True)
    with open(full, 'w') as f:
        f.write(content)


if __name__ == '__main__':
    shutil.rmtree(os.path.join(OUT, 'projets'), ignore_errors=True)
    build_home()
    n = 1
    for slug, _ in NAV:
        c = CATS[slug]
        build_category(c)
        lst = c['projects']
        for i, lp in enumerate(lst):
            p = c['details'][lp['slug']]
            build_project(c, p, lst[i - 1] if i > 0 else None, lst[i + 1] if i + 1 < len(lst) else None)
            n += 1
        n += 1
    print(f'{n} pages générées dans {OUT}')

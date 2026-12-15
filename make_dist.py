#!/usr/bin/env python3
"""Fabrique dist/ : le site statique prêt à publier.

maquette/v3 ne peut pas être publié tel quel. Son dossier assets est un lien
symbolique vers maquette/assets, et un lien ne survit pas à un dépôt ni à un
hébergeur. On copie donc les fichiers pour de vrai.

On ne retient que les ressources réellement citées par les 31 pages, en suivant
aussi les url() du CSS : maquette/assets pèse 49 Mo, dont la moitié ne sert
plus (anciennes versions, visuels écartés des fiches).
"""
import os, re, shutil, urllib.parse

RACINE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(RACINE, 'maquette', 'v3')
OUT = os.path.join(RACINE, 'dist')


def recolte(texte, base, besoin):
    for m in re.finditer(r'(?:href|src|poster)="([^"]+)"|url\(([^)]+)\)', texte):
        u = (m.group(1) or m.group(2) or '').strip('\'" ')
        if not u or u.startswith(('http', 'mailto:', 'tel:', '#', 'data:')):
            continue
        u = urllib.parse.unquote(u.split('#')[0].split('?')[0])
        c = os.path.normpath(os.path.join(base, u))
        # un lien de page vise un dossier : ce n'est pas une ressource à copier
        if c.endswith('.html') or os.path.isdir(os.path.join(SRC, c)):
            continue
        besoin.add(c)


def main():
    shutil.rmtree(OUT, ignore_errors=True)
    os.makedirs(OUT)

    pages = []
    for dp, _, fns in os.walk(SRC):
        if os.path.islink(dp):
            continue
        for fn in fns:
            if not fn.endswith('.html'):
                continue
            rel = os.path.relpath(os.path.join(dp, fn), SRC)
            os.makedirs(os.path.join(OUT, os.path.dirname(rel)), exist_ok=True)
            shutil.copy2(os.path.join(SRC, rel), os.path.join(OUT, rel))
            pages.append(rel)

    besoin = set()
    for rel in pages:
        recolte(open(os.path.join(SRC, rel), encoding='utf-8').read(),
                os.path.dirname(rel), besoin)
    # second tour : les polices et images citées par le CSS
    for c in list(besoin):
        f = os.path.join(SRC, c)
        if c.endswith('.css') and os.path.exists(f):
            recolte(open(f, encoding='utf-8').read(), os.path.dirname(c), besoin)

    manquant, poids = [], 0
    for c in sorted(besoin):
        s = os.path.join(SRC, c)
        if not os.path.exists(s):
            manquant.append(c)
            continue
        d = os.path.join(OUT, c)
        os.makedirs(os.path.dirname(d), exist_ok=True)
        shutil.copy2(s, d)
        poids += os.path.getsize(s)

    if manquant:
        raise SystemExit('ressources introuvables : ' + ', '.join(manquant))
    print(f'{len(pages)} pages et {len(besoin)} ressources dans dist/ '
          f'({poids / 1048576:.1f} Mo)')


if __name__ == '__main__':
    main()

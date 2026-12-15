#!/usr/bin/env python3
"""Dessine « paul hivert » dans le lettrage de la référence de Paul (visuel « motion »).

Le principe du modèle : un tracé d'épaisseur constante, toutes les lettres à la
même hauteur (les arches du m et du n montent aussi haut que le o, qui est un
cercle parfait), et rien d'autre que des cercles, des demi-cercles et des barres
— aucune queue, aucune boucle.

    python3 wordmark.py                     # variante par défaut
    python3 wordmark.py --weight 17 --gap 1 # plus gras, plus serré
    python3 wordmark.py --stack             # sur deux lignes
"""

import argparse
import math

H = 100.0  # hauteur des lettres, tout en découle


def glyphs(W: float):
    """Construit l'alphabet pour une épaisseur de trait donnée.

    Les tracés sont centrés sur le chemin, d'où le décalage d'une demi-épaisseur
    partout : le dessin reste ainsi exactement dans sa boîte.
    """
    s = W / 2
    G = {}

    def arch(w):  # n : deux montants, un demi-cercle
        r = w / 2 - s
        return f"M {s} {H} L {s} {s + r} A {r} {r} 0 0 1 {s + 2 * r} {s + r} L {s + 2 * r} {H}", w

    def cup(w):  # u : l'arche retournée, sans queue
        r = w / 2 - s
        return f"M {s} 0 L {s} {H - s - r} A {r} {r} 0 0 0 {s + 2 * r} {H - s - r} L {s + 2 * r} 0", w

    def ring(w, x0=0.0):  # o : cercle parfait
        r = w / 2 - s
        cx, cy = x0 + s + r, H / 2
        return f"M {cx - r} {cy} A {r} {r} 0 1 1 {cx + r} {cy} A {r} {r} 0 1 1 {cx - r} {cy}"

    G["o"] = (ring(H), H)
    G["n"] = arch(H * 0.86)
    G["u"] = cup(H * 0.86)
    G["i"] = (f"M {s} 0 L {s} {H}", W)
    G["l"] = (f"M {s} 0 L {s} {H}", W)

    mw = H * 0.72
    mr = mw / 2 - s
    G["m"] = (
        f"M {s} {H} L {s} {s + mr} A {mr} {mr} 0 0 1 {s + 2 * mr} {s + mr} L {s + 2 * mr} {H} "
        f"M {s + 2 * mr} {s + mr} A {mr} {mr} 0 0 1 {s + 4 * mr} {s + mr} L {s + 4 * mr} {H}",
        mw * 2 - W,
    )

    tw = H * 0.52
    G["t"] = (f"M {tw / 2} 0 L {tw / 2} {H} M 0 {H * 0.3} L {tw} {H * 0.3}", tw)

    aw = H * 0.86
    ar = aw / 2 - s
    G["a"] = (f"M {s + 2 * ar} {H} L {s + 2 * ar} 0 " + ring(aw), aw)
    # p : la panse pleine hauteur, le montant descend sous la ligne de base
    G["p"] = (f"M {s} {H * 1.32} L {s} 0 " + ring(aw), aw)

    hr = aw / 2 - s
    G["h"] = (
        f"M {s} 0 L {s} {H} "
        f"M {s} {H * 0.34 + hr} A {hr} {hr} 0 0 1 {s + 2 * hr} {H * 0.34 + hr} L {s + 2 * hr} {H}",
        aw,
    )

    vw = H * 0.8
    G["v"] = (f"M {s} 0 L {vw / 2} {H} L {vw - s} 0", vw)

    # e : un seul tracé continu — on part de la terminaison basse droite, on fait
    # le tour, et la barre horizontale prolonge l'anneau. En deux tracés séparés,
    # les deux bouts se heurtaient à 3 h et creusaient un angle disgracieux.
    er = aw / 2 - s
    ecx = s + er
    ang = math.radians(38)
    tx = ecx + er * math.cos(ang)
    ty = H / 2 + er * math.sin(ang)
    G["e"] = (
        f"M {tx:.2f} {ty:.2f} A {er} {er} 0 1 1 {ecx + er} {H / 2} L {ecx - er} {H / 2}",
        aw,
    )

    rw = H * 0.56
    rr = rw - W
    G["r"] = (f"M {s} {H} L {s} 0 M {s} {H * 0.42} A {rr} {rr} 0 0 1 {s + rr} {s}", rw)

    return G


# Crénage : correction d'approche pour les paires qui se collent. Deux hampes
# voisines forment sinon une barre double et le mot se lit comme un bloc.
KERN = {
    ("u", "l"): 3.5,
}


# Ligatures : paires reliées par un trait à mi-hauteur. La barre du e se
# prolonge dans la hampe du r, les deux lettres ne font plus qu'un signe.
LIG = {("e", "r")}


def line(text, G, gap, space, x0=0.0, y0=0.0, weight=11.5):
    s = weight / 2
    x, out = x0, []
    prev = prev_x = prev_w = None
    for ch in text:
        if ch == " ":
            x += space
            prev = None
            continue
        if prev is not None:
            x += KERN.get((prev, ch), 0.0)
        d, w = G[ch]
        out.append(f'<path d="{d}" transform="translate({x:.2f} {y0:.2f})"/>')
        if prev is not None and (prev, ch) in LIG:
            x1 = prev_x + prev_w - s   # bord droit de la lettre précédente
            x2 = x + s                 # hampe de la suivante
            if x2 > x1:
                out.append(f'<path d="M {x1:.2f} {H / 2 + y0:.2f} L {x2:.2f} {H / 2 + y0:.2f}"/>')
        prev, prev_x, prev_w = ch, x, w
        x += w + gap
    return out, x - gap


def render(text="paul hivert", weight=11.5, gap=7.0, space=34.0, stack=False, leading=1.22):
    G = glyphs(weight)
    s = weight / 2
    if stack:
        words = text.split(" ")
        p1, w1 = line(words[0], G, gap, space, weight=weight)
        p2, w2 = line(words[1], G, gap, space, y0=H * leading, weight=weight)
        paths, width = p1 + p2, max(w1, w2)
        height = H * leading + H * 1.32
    else:
        paths, width = line(text, G, gap, space, weight=weight)
        height = H * 1.32

    inner = "\n    ".join(paths)
    # Dégradé en unités utilisateur : en unités relatives (le défaut), un tracé
    # de largeur nulle — les hampes du i et du l — n'a pas de boîte englobante
    # et n'est tout simplement pas peint.
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="-{s} -{s} {width + weight:.2f} {height + weight:.2f}" fill="none" aria-hidden="true">
  <defs>
    <linearGradient id="ph-metal" gradientUnits="userSpaceOnUse" x1="0" y1="0" x2="0" y2="{height:.0f}">
      <stop offset="0%" stop-color="#ffffff"/>
      <stop offset="40%" stop-color="#f1f6fb"/>
      <stop offset="78%" stop-color="#cfdce9"/>
      <stop offset="100%" stop-color="#b4c6d8"/>
    </linearGradient>
  </defs>
  <g stroke="url(#ph-metal)" stroke-width="{weight}" stroke-linecap="butt" stroke-linejoin="miter" stroke-miterlimit="2">
    {inner}
  </g>
</svg>"""


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--text", default="paul hivert")
    ap.add_argument("--weight", type=float, default=11.5)
    ap.add_argument("--gap", type=float, default=7.0)
    ap.add_argument("--space", type=float, default=34.0)
    ap.add_argument("--stack", action="store_true")
    a = ap.parse_args()
    print(render(a.text, a.weight, a.gap, a.space, a.stack))

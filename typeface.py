#!/usr/bin/env python3
"""Construit « Hivert Mono-Geo », la police d'affichage du site.

Le système vient du visuel de référence de Paul (le mot « motion ») : un tracé
d'épaisseur constante, toutes les lettres à la même hauteur — les arches du m et
du n montent aussi haut que le o, qui est un cercle parfait — et rien d'autre
que des cercles, des arcs et des barres. Aucune queue, aucune boucle, aucun
empattement. Le dessin est unicase : les capitales reprennent la même forme que
les bas-de-casse, comme sur la référence.

Les glyphes sont décrits en primitives (segments et arcs), pas en chemins SVG :
la même description sert à tracer l'aperçu SVG et à générer les contours pleins
dont une police a besoin.

    python3 typeface.py --specimen > maquette/assets/specimen.svg
    python3 typeface.py --font ../paulhivert-portfolio/src/fonts/HivertGeo.ttf
"""

import argparse
import math

H = 100.0           # hauteur des lettres
W = 20.0            # épaisseur du trait
DESC = 32.0         # profondeur des descendantes (p, g, j, y)
GAP = 0.0           # approche par défaut : les lettres se touchent
SPACE = 46.0        # chasse de l'espace

KERN = {("u", "l"): 3.5}   # deux hampes voisines se collent sinon


# --------------------------------------------------------------- primitives
class Seg:
    def __init__(self, x1, y1, x2, y2):
        self.p = (x1, y1, x2, y2)


class Arc:
    """Arc de cercle. a0 → a1 en degrés, 0° à droite, sens horaire à l'écran."""

    def __init__(self, cx, cy, r, a0, a1):
        self.c = (cx, cy, r, a0, a1)


def pt(cx, cy, r, a):
    t = math.radians(a)
    return cx + r * math.cos(t), cy + r * math.sin(t)


# ------------------------------------------------------------------ glyphes
def build():
    s = W / 2
    G = {}
    full = H * 0.86          # largeur courante des rondes
    rr = full / 2 - s        # rayon du tracé médian

    def ring(w=full, cy=H / 2, x0=0.0):
        r = w / 2 - s
        return [Arc(x0 + s + r, cy, r, 0, 360)]

    def arch(w=full):        # n
        r = w / 2 - s
        return [Seg(s, H, s, s + r), Arc(s + r, s + r, r, 180, 360), Seg(s + 2 * r, s + r, s + 2 * r, H)]

    def cup(w=full):         # u
        r = w / 2 - s
        return [Seg(s, 0, s, H - s - r), Arc(s + r, H - s - r, r, 0, 180), Seg(s + 2 * r, H - s - r, s + 2 * r, 0)]

    def bar():               # i, l
        return [Seg(s, 0, s, H)]

    G["o"] = (ring(H), H)
    G["n"] = (arch(), full)
    G["u"] = (cup(), full)
    G["i"] = (bar(), W)
    G["l"] = (bar(), W)

    # m : deux arches qui partagent un montant
    mw = H * 0.72
    mr = mw / 2 - s
    G["m"] = (
        [Seg(s, H, s, s + mr), Arc(s + mr, s + mr, mr, 180, 360), Seg(s + 2 * mr, s + mr, s + 2 * mr, H),
         Arc(s + 3 * mr, s + mr, mr, 180, 360), Seg(s + 4 * mr, s + mr, s + 4 * mr, H)],
        mw * 2 - W,
    )

    # t : croix droite
    tw = H * 0.52
    G["t"] = ([Seg(tw / 2, 0, tw / 2, H), Seg(0, H * 0.3, tw, H * 0.3)], tw)

    # a : panse plus basse que le d, sinon les deux seraient identiques
    aw = full
    ar = aw * 0.40 - s / 2
    G["a"] = ([Seg(s + 2 * ar, H, s + 2 * ar, H * 0.2)] + ring(aw * 0.84, cy=H * 0.6), aw * 0.84 + W / 2)
    # d : panse pleine hauteur + hampe droite
    G["d"] = ([Seg(s + 2 * rr, 0, s + 2 * rr, H)] + ring(), full)
    # b : hampe gauche + panse
    G["b"] = ([Seg(s, 0, s, H)] + ring(), full)
    # p, q, g : mêmes panses, hampes descendantes
    G["p"] = ([Seg(s, H + DESC, s, 0)] + ring(), full)
    G["q"] = ([Seg(s + 2 * rr, H + DESC, s + 2 * rr, 0)] + ring(), full)
    G["g"] = ([Seg(s + 2 * rr, 0, s + 2 * rr, H + DESC)] + ring(), full)

    # c : anneau ouvert à droite
    G["c"] = ([Arc(s + rr, H / 2, rr, 40, 320)], full)
    # e : anneau ouvert + barre médiane, d'un seul tenant
    G["e"] = ([Arc(s + rr, H / 2, rr, 38, 360), Seg(s + 2 * rr, H / 2, s, H / 2)], full)

    # h : épaule abaissée, pour ne pas confondre avec n
    hr = rr
    G["h"] = ([Seg(s, 0, s, H), Arc(s + hr, H * 0.34 + hr, hr, 180, 360),
               Seg(s + 2 * hr, H * 0.34 + hr, s + 2 * hr, H)], full)

    # f : hampe, crosse en quart de cercle vers la droite, barre
    fw = H * 0.58
    fr = fw - W
    G["f"] = ([Seg(s, H, s, s + fr), Arc(s + fr, s + fr, fr, 180, 270),
               Seg(0, H * 0.36, fw, H * 0.36)], fw)

    # j : hampe descendante, crochet à gauche
    jr = H * 0.26
    G["j"] = ([Seg(s + jr, 0, s + jr, H + DESC - jr), Arc(s, H + DESC - jr, jr, 0, 90)], jr + W)

    # k : hampe + deux diagonales
    kw = H * 0.72
    G["k"] = ([Seg(s, 0, s, H), Seg(kw - s, H * 0.18, s, H * 0.62), Seg(s + (kw - 2 * s) * 0.42, H * 0.46, kw - s, H)], kw)

    # r : hampe + quart de cercle
    rw = H * 0.56
    rrr = rw - W
    G["r"] = ([Seg(s, H, s, 0), Arc(s + rrr, s + rrr, rrr, 180, 270)], rw)

    # s : deux bols empilés, ouverts en sens inverse. Le rayon découle de la
    # hauteur : deux bols plus l'épaisseur occupent exactement H.
    sr = (H - W) / 4
    sw = 2 * sr + W
    scx = s + sr
    G["s"] = ([Arc(scx, s + sr, sr, 20, -270), Arc(scx, H - s - sr, sr, -90, 160)], sw)

    # v, w, x, y, z : diagonales franches
    vw = H * 0.8
    G["v"] = ([Seg(s, 0, vw / 2, H), Seg(vw / 2, H, vw - s, 0)], vw)
    ww = H * 1.3
    G["w"] = ([Seg(s, 0, ww * 0.27, H), Seg(ww * 0.27, H, ww / 2, H * 0.3),
               Seg(ww / 2, H * 0.3, ww * 0.73, H), Seg(ww * 0.73, H, ww - s, 0)], ww)
    xw = H * 0.78
    G["x"] = ([Seg(s, 0, xw - s, H), Seg(xw - s, 0, s, H)], xw)
    yw = H * 0.8
    G["y"] = ([Seg(s, 0, yw / 2, H), Seg(yw - s, 0, s + (yw - 2 * s) * 0.18, H + DESC)], yw)
    zw = H * 0.76
    G["z"] = ([Seg(s, s, zw - s, s), Seg(zw - s, s, s, H - s), Seg(s, H - s, zw - s, H - s)], zw)

    # ? et × — les deux seuls signes employés par le site
    qw = H * 0.62
    qr = qw / 2 - s
    qcx = s + qr
    qex, qey = pt(qcx, s + qr, qr, 20)
    G["?"] = ([Arc(qcx, s + qr, qr, 180, 20), Seg(qex, qey, qcx, H * 0.64),
               Seg(qcx, H - W, qcx, H)], qw)
    xx = H * 0.6
    G["×"] = ([Seg(xx * 0.18, H * 0.3, xx * 0.82, H * 0.74), Seg(xx * 0.82, H * 0.3, xx * 0.18, H * 0.74)], xx)

    # Accentuées : la lettre est tassée à 82 % pour loger l'accent au-dessus.
    def accent(base, kind):
        prims, w = G[base]
        k = 0.74                      # la lettre est tassée pour loger l'accent
        out = [scale(p, k, H * (1 - k)) for p in prims]
        cx = w * 0.5
        top = H * 0.02
        h = H * 0.16
        if kind == "grave":
            out.append(Seg(cx - h * 0.6, top, cx + h * 0.35, top + h))
        elif kind == "aigu":
            out.append(Seg(cx + h * 0.6, top, cx - h * 0.35, top + h))
        elif kind == "circ":
            out += [Seg(cx - h * 0.62, top + h, cx, top), Seg(cx, top, cx + h * 0.62, top + h)]
        elif kind == "trema":
            out += [Seg(cx - h * 0.55, top, cx - h * 0.55, top + W),
                    Seg(cx + h * 0.55, top, cx + h * 0.55, top + W)]
        elif kind == "tilde":
            r = h * 0.45
            out += [Arc(cx - r, top + r + W / 2, r, 180, 360), Arc(cx + r, top + r + W / 2, r, 0, 180)]
        return out, w

    G["à"] = accent("a", "grave")
    G["é"] = accent("e", "aigu")
    G["ê"] = accent("e", "circ")
    G["ï"] = accent("i", "trema")
    G["ñ"] = accent("n", "tilde")

    return G


def scale(p, k, dy):
    """Tasse une primitive verticalement, pour loger un accent au-dessus."""
    if isinstance(p, Seg):
        x1, y1, x2, y2 = p.p
        return Seg(x1, y1 * k + dy, x2, y2 * k + dy)
    cx, cy, r, a0, a1 = p.c
    return Arc(cx, cy * k + dy, r * k, a0, a1)


GLYPHS = build()


# ------------------------------------------------------------------ rendu SVG
def svg_path(prims):
    out = []
    for p in prims:
        if isinstance(p, Seg):
            x1, y1, x2, y2 = p.p
            out.append(f"M {x1:.2f} {y1:.2f} L {x2:.2f} {y2:.2f}")
        else:
            cx, cy, r, a0, a1 = p.c
            if abs(a1 - a0) >= 360:
                x0, y0 = pt(cx, cy, r, 0)
                out.append(f"M {x0:.2f} {y0:.2f} A {r:.2f} {r:.2f} 0 1 1 {cx - r:.2f} {cy:.2f} "
                           f"A {r:.2f} {r:.2f} 0 1 1 {x0:.2f} {y0:.2f}")
            else:
                sweep = 1 if a1 > a0 else 0
                large = 1 if abs(a1 - a0) > 180 else 0
                x0, y0 = pt(cx, cy, r, a0)
                x1, y1 = pt(cx, cy, r, a1)
                out.append(f"M {x0:.2f} {y0:.2f} A {r:.2f} {r:.2f} 0 {large} {sweep} {x1:.2f} {y1:.2f}")
    return " ".join(out)


def svg_text(text, gap=GAP, space=SPACE):
    x, paths = 0.0, []
    prev = None
    for ch in text:
        if ch == " ":
            x += space
            prev = None
            continue
        prims, w = GLYPHS[ch.lower()] if ch.lower() in GLYPHS else GLYPHS[ch]
        if prev is not None:
            x += KERN.get((prev, ch), 0.0)
        paths.append(f'<path d="{svg_path(prims)}" transform="translate({x:.2f} 0)"/>')
        x += w + gap
        prev = ch
    return paths, x - gap


def svg(text="paul hivert", gap=GAP, space=SPACE, color="currentColor"):
    paths, width = svg_text(text, gap, space)
    inner = "\n    ".join(paths)
    s = W / 2
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="-{s} -{s} {width + W:.2f} {H + DESC + W:.2f}" fill="none">
  <g stroke="{color}" stroke-width="{W}" stroke-linecap="butt" stroke-linejoin="miter" stroke-miterlimit="2">
    {inner}
  </g>
</svg>"""


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--text", default="paul hivert")
    ap.add_argument("--specimen", action="store_true")
    a = ap.parse_args()
    if a.specimen:
        lines = ["abcdefghijklm", "nopqrstuvwxyz", "àéêïñ ? ×", "paul hivert", "logos affiches", "motion designs",
                 "visuels instagram", "photographie", "projets prints", "sélection", "contacts"]
        blocks = []
        y = 0
        for ln in lines:
            paths, w = svg_text(ln)
            blocks.append(f'<g transform="translate(0 {y})">' + "".join(paths) + "</g>")
            y += H + DESC + 40
        s = W / 2
        print(f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="-{s} -{s} 1500 {y}" fill="none">
  <g stroke="currentColor" stroke-width="{W}" stroke-linecap="butt" stroke-linejoin="miter" stroke-miterlimit="2">
    {''.join(blocks)}
  </g>
</svg>""")
    else:
        print(svg(a.text))

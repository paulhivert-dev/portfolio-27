#!/usr/bin/env python3
"""Compile l'alphabet de typeface.py en une vraie police TrueType.

Le dessin est fait de traits (segments et arcs d'épaisseur constante) ; une
police, elle, veut des contours fermés et pleins. On convertit donc chaque
primitive en son contour :
  - un segment devient un rectangle ;
  - un arc devient un secteur d'anneau (arc extérieur, arc intérieur en retour).
Tous les contours tournent dans le même sens : la règle de remplissage « non
nul » les fusionne, les recouvrements ne creusent pas de trou. Aux jonctions
entre deux primitives on pose un disque, qui comble l'angle laissé par les
bouts droits.

    python3 buildfont.py chemin/vers/HivertGeo.ttf
"""

import math
import sys

from fontTools.fontBuilder import FontBuilder
from fontTools.pens.ttGlyphPen import TTGlyphPen

import typeface as tf

UPM = 1000
K = UPM * 0.7 / tf.H          # la hauteur des lettres occupe 70 % du cadratin
STEP = 2.0                     # pas d'approximation des arcs, en degrés


def fx(x):
    return round(x * K)


def fy(y):
    """Le SVG descend, la police monte : on retourne l'axe sur la ligne de base."""
    return round((tf.H - y) * K)


def rect(x1, y1, x2, y2, w):
    """Contour d'un segment d'épaisseur w (bouts droits)."""
    dx, dy = x2 - x1, y2 - y1
    n = math.hypot(dx, dy)
    if n == 0:
        return None
    ox, oy = -dy / n * w / 2, dx / n * w / 2
    return [(x1 + ox, y1 + oy), (x2 + ox, y2 + oy), (x2 - ox, y2 - oy), (x1 - ox, y1 - oy)]


def ring_sector(cx, cy, r, a0, a1, w):
    """Contour d'un arc d'épaisseur w."""
    ro, ri = r + w / 2, r - w / 2
    span = a1 - a0
    steps = max(2, int(abs(span) / STEP))
    outer = [tf.pt(cx, cy, ro, a0 + span * i / steps) for i in range(steps + 1)]
    inner = [tf.pt(cx, cy, ri, a0 + span * i / steps) for i in range(steps, -1, -1)]
    return outer + inner


def disc(cx, cy, w):
    steps = int(360 / STEP)
    return [tf.pt(cx, cy, w / 2, 360 * i / steps) for i in range(steps)]


def contours(prims, w):
    out, ends = [], []
    for p in prims:
        if isinstance(p, tf.Seg):
            x1, y1, x2, y2 = p.p
            c = rect(x1, y1, x2, y2, w)
            if c:
                out.append(c)
            ends += [(round(x1, 2), round(y1, 2)), (round(x2, 2), round(y2, 2))]
        else:
            cx, cy, r, a0, a1 = p.c
            if abs(a1 - a0) >= 360:
                out.append(ring_sector(cx, cy, r, 0, 360, w))
            else:
                out.append(ring_sector(cx, cy, r, a0, a1, w))
                ends += [tuple(round(v, 2) for v in tf.pt(cx, cy, r, a0)),
                         tuple(round(v, 2) for v in tf.pt(cx, cy, r, a1))]
    # un disque là où deux primitives se rejoignent : comble l'angle des bouts droits
    for e in {e for e in ends if ends.count(e) > 1}:
        out.append(disc(e[0], e[1], w))
    return out


def area(pts):
    a = 0.0
    for i in range(len(pts)):
        x1, y1 = pts[i]
        x2, y2 = pts[(i + 1) % len(pts)]
        a += x1 * y2 - x2 * y1
    return a / 2


def draw(prims, w):
    pen = TTGlyphPen(None)
    for c in contours(prims, w):
        # même sens pour tous : la fusion « non nul » ne doit pas creuser
        if area(c) < 0:
            c = c[::-1]
        pen.moveTo((fx(c[0][0]), fy(c[0][1])))
        for x, y in c[1:]:
            pen.lineTo((fx(x), fy(y)))
        pen.closePath()
    return pen.glyph()


def build(path):
    chars = sorted(tf.GLYPHS)
    names = {}
    for ch in chars:
        names[ch] = "uni%04X" % ord(ch)

    glyphs = {".notdef": TTGlyphPen(None).glyph(), "space": TTGlyphPen(None).glyph()}
    widths = {".notdef": fx(tf.H * 0.5), "space": fx(tf.SPACE)}
    cmap = {0x20: "space"}

    for ch in chars:
        prims, w = tf.GLYPHS[ch]
        g = names[ch]
        glyphs[g] = draw(prims, tf.W)
        widths[g] = fx(w + tf.GAP)
        cmap[ord(ch)] = g
        up = ch.upper()
        if up != ch and len(up) == 1:
            cmap[ord(up)] = g          # dessin unicase : la capitale reprend la même forme

    order = [".notdef", "space"] + [names[c] for c in chars]
    fb = FontBuilder(UPM, isTTF=True)
    fb.setupGlyphOrder(order)
    fb.setupCharacterMap(cmap)
    fb.setupGlyf(glyphs)
    fb.setupHorizontalMetrics({g: (widths[g], 0) for g in order})
    fb.setupHorizontalHeader(ascent=760, descent=-260)
    fb.setupNameTable({
        "familyName": "Hivert Geo",
        "styleName": "Regular",
        "psName": "HivertGeo-Regular",
        "version": "1.0",
    })
    fb.setupOS2(sTypoAscender=760, sTypoDescender=-260, usWinAscent=760, usWinDescent=260)
    fb.setupPost()
    fb.save(path)
    print(f"{path} — {len(chars)} glyphes, capitales incluses")


if __name__ == "__main__":
    build(sys.argv[1] if len(sys.argv) > 1 else "maquette/assets/fonts/HivertGeo.ttf")

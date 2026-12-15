"""Peint un tee-shirt sur la photo détourée : le tracé suit la silhouette aux
épaules, l'encolure est ronde, et l'ombre du corps sert de plis."""
from PIL import Image, ImageDraw, ImageFilter, ImageChops
import sys

SRC, DST = sys.argv[1], sys.argv[2]
src = Image.open(SRC).convert('RGBA')
w, h = src.size
alpha = src.getchannel('A')
SS = 4

EPAULES_ET_COL = [
    (-20, 524), (90, 506), (200, 514), (290, 552),            # épaule gauche
    (345, 594), (410, 612), (485, 620), (555, 610), (612, 590),  # encolure ronde
    (670, 548), (750, 526), (830, 530), (862, 560),           # épaule droite
]
# le bord droit longe l'avant-bras qui descend, au lieu de couper à la verticale
tracé = EPAULES_ET_COL + [(872, 640), (886, 700), (898, h + 20), (-20, h + 20)]

m = Image.new('L', (w * SS, h * SS), 0)
ImageDraw.Draw(m).polygon([(x * SS, y * SS) for x, y in tracé], fill=255)
mask = m.resize((w, h), Image.LANCZOS).filter(ImageFilter.GaussianBlur(1.8))
mask = ImageChops.multiply(mask, alpha)

# Le tissu : on écrase fortement la lumière de la peau, sinon les reflets du
# torse se lisent comme une matière mouillée. Il ne reste qu'un souffle de
# modelé, auquel on ajoute un dégradé haut-bas pour donner du volume.
lum = src.convert('L').filter(ImageFilter.GaussianBlur(4))
tissu = lum.point(lambda v: int(14 + v * 0.11))
volume = Image.linear_gradient('L').resize((w, h)).point(lambda v: int(118 - v * 0.22))
tissu = ImageChops.add(tissu, volume, 1, -96)
grain = Image.effect_noise((w, h), 6).filter(ImageFilter.GaussianBlur(.5))
tissu = Image.blend(tissu, ImageChops.add(tissu, grain, 1, -122), .45)
tissu = tissu.filter(ImageFilter.GaussianBlur(.5))

col = Image.new('L', (w * SS, h * SS), 0)
ImageDraw.Draw(col).line([(x * SS, y * SS) for x, y in EPAULES_ET_COL[3:10]],
                         fill=255, width=8 * SS, joint='curve')
col = col.resize((w, h), Image.LANCZOS).filter(ImageFilter.GaussianBlur(1.8))
tissu = Image.composite(tissu.point(lambda v: min(255, v + 34)), tissu, col)

out = Image.composite(Image.merge('RGB', (tissu,) * 3), src.convert('RGB'), mask)
Image.merge('RGBA', (*out.split(), alpha)).save(DST)
print("tee-shirt peint :", DST)

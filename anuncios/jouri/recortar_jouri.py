#!/usr/bin/env python3
"""Jouri (Lattafa): frasco rosa con tapa corona y alas doradas, recortado con máscara a mano.

Dos semillas de tonka tapan la base: se espeja el lado izquierdo (limpio) sobre el derecho y se
completa la base copiando una franja lisa de más arriba; la máscara le da la forma cónica.
"""
import os

from PIL import Image, ImageDraw, ImageFilter

AQUI = os.path.dirname(os.path.abspath(__file__))
im = Image.open(os.path.join(AQUI, "jouri.jpg")).convert("RGB")
W, H = im.size
CX = 555  # eje del frasco

# 1) lado derecho de la parte baja: espejo del izquierdo
def degrade(w, h, n=18):
    """Máscara que entra suave en las primeras n filas, para que no se note la unión."""
    g = Image.new("L", (w, h), 255)
    for y in range(n):
        g.paste(int(255 * y / n), (0, y, w, y + 1))
    return g


izq = im.crop((384, 845, CX, 992)).transpose(Image.FLIP_LEFT_RIGHT)
im.paste(izq, (CX, 845), degrade(*izq.size))
# 2) base: franja lisa de más arriba, bajada
base = im.crop((390, 918, 722, 994))
im.paste(base, (390, 976), degrade(*base.size, 24))

E = 3
m = Image.new("L", (W * E, H * E), 0)
d = ImageDraw.Draw(m)


def poly(pts):
    d.polygon([(x * E, y * E) for x, y in pts], fill=255)


d.rounded_rectangle([397 * E, 131 * E, 706 * E, 230 * E], radius=40 * E, fill=255)   # tapa
poly([(394, 192), (713, 192), (710, 242), (662, 282), (444, 282), (398, 242)])        # corona
d.rectangle([458 * E, 276 * E, 648 * E, 338 * E], fill=255)                          # collar
poly([(420, 352), (470, 336), (650, 336), (690, 350)])                                # hombros
poly([(357, 392), (365, 372), (390, 355), (450, 342), (554, 336), (652, 336), (682, 342), (698, 350),
      (710, 360), (704, 370), (720, 380), (740, 394), (736, 418), (372, 418), (360, 405)])                                                        # alas
izqb = [(373, 410), (373, 640), (376, 700), (388, 800), (395, 860), (399, 900), (413, 960),
        (422, 1000), (432, 1030), (444, 1044), (462, 1050)]
poly(izqb + [(2 * CX - x, y) for x, y in reversed(izqb)])                            # cuerpo
a = m.resize((W, H), Image.LANCZOS).filter(ImageFilter.GaussianBlur(0.7))
out = im.convert("RGBA")
out.putalpha(a)
out = out.crop(a.point(lambda v: 255 if v > 30 else 0).getbbox())
out.save(os.path.join(AQUI, "jouri-recorte.png"))
print(out.size)

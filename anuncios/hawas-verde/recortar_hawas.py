#!/usr/bin/env python3
"""Hawas Verde: la foto tiene la caja verde atrás, así que el frasco se recorta con una máscara a mano.
El cuerpo es un contorno medido sobre la foto (borde izquierdo, espejado sobre el eje del frasco),
más el cuello y la tapa."""
import os

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

AQUI = os.path.dirname(os.path.abspath(__file__))
im = Image.open(os.path.join(AQUI, "rasasi-hawas-verde.jpg")).convert("RGBA")
EJE = 416.5
# (y, x del borde izquierdo) medidos en la foto
PERFIL = [(186, 318), (188, 300), (194, 290), (205, 283), (225, 278), (260, 274), (300, 271.5),
          (500, 271.5), (540, 274), (560, 278), (575, 284), (586, 292), (593, 302), (597, 318)]
ys = np.arange(186, 597.5, 0.5)
xs = np.interp(ys, [p[0] for p in PERFIL], [p[1] for p in PERFIL])
izq = list(zip(xs, ys))
der = [(2 * EJE - x, y) for x, y in reversed(izq)]

E = 4  # se dibuja a 4x para bordes suaves
m = Image.new("L", (im.width * E, im.height * E), 0)
d = ImageDraw.Draw(m)
d.polygon([(x * E, y * E) for x, y in izq + der], fill=255)                       # cuerpo
d.rectangle([v * E for v in (366, 112, 463, 192)], fill=255)                      # cuello
d.rounded_rectangle([v * E for v in (351, 56, 487, 118)], radius=12 * E, fill=255)  # tapa
m = m.resize(im.size, Image.LANCZOS).filter(ImageFilter.GaussianBlur(0.6))
im.putalpha(m)
im = im.crop(m.point(lambda v: 255 if v > 20 else 0).getbbox())
im.save(os.path.join(AQUI, "hawas-verde-recorte.png"))
print(im.size)

#!/usr/bin/env python3
"""Inizio For Her (Fragrance World): la foto que llegó es mitad Inizio / mitad Burberry Her Elixir.

Del Inizio solo se ve la mitad izquierda (hasta x=499). Se RECONSTRUYE la mitad derecha
suponiendo el frasco centrado en el corte: el cuerpo es la mitad izquierda girada 180°
(las estrías diagonales siguen paralelas) y la tapa se continúa con el período de sus estrías.
Es una aproximación: con una foto del frasco entero se reemplaza.
"""
import os

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

AQUI = os.path.dirname(os.path.abspath(__file__))
src = Image.open(os.path.join(AQUI, "inizio-vs-burberry.jpg")).convert("RGB")
S = np.asarray(src).copy()
CUT = 497           # columnas >= CUT son del Burberry
L, R = 334, 659     # cuerpo: izquierda real, derecha reconstruida
TOP, BOT = 385, 779
CL, CR, CT, CB = 395, 598, 244, 345   # tapa

# 1) copia de trabajo: se borra "FOR" y se completa lo que tapa la etiqueta (borde izquierdo)
W = S.copy()
W[495:565, 466:CUT] = S[527:597, 446:CUT - 20]
parche = Image.fromarray(S[589:743, L:404])    # período vertical de las puntas de las estrías: 153
borde = Image.new("L", parche.size, 255)
for i in range(14):                             # se funde arriba, abajo y a la derecha
    v = int(255 * i / 14)
    ImageDraw.Draw(borde).rectangle([0, i, parche.width - 1 - i, parche.height - 1 - i], outline=v)
base = Image.fromarray(W)
base.paste(parche, (L, 436), borde)
W = np.asarray(base).copy()

out = S.copy()
out[:, CUT:] = 0
# 2) cuerpo: la mitad derecha es la izquierda girada 180° (las estrías diagonales quedan paralelas)
CX2, CY2 = L + R, TOP + BOT                     # 2*centro
for y in range(TOP - 2, BOT + 3):
    for x in range(CUT, R + 2):
        sx, sy = CX2 - x, CY2 - y
        if L - 2 <= sx < CUT and 0 <= sy < S.shape[0]:
            out[y, x] = W[sy, sx]
# 3) tapa: la parte estriada también girada 180°; el borde de arriba y el cuello, espejados
for y in range(CT - 6, TOP):
    for x in range(CUT, CR + 2):
        if CT + 10 <= y <= CB - 8:
            sx, sy = CX2 - x, (CT + 10) + (CB - 8) - y
        else:
            sx, sy = CX2 - x, y
        if 0 <= sx < CUT:
            out[y, x] = S[sy, sx]

img = Image.fromarray(out)
# costura del centro: se suaviza una franja angosta
franja = img.crop((CUT - 4, CT - 6, CUT + 4, BOT + 3)).filter(ImageFilter.BoxBlur(2))
img.paste(franja, (CUT - 4, CT - 6))
E = 3
m = Image.new("L", (img.width * E, img.height * E), 0)
d = ImageDraw.Draw(m)
d.rounded_rectangle([CL * E, CT * E, CR * E, CB * E], radius=8 * E, fill=255)
d.rectangle([(CL + 4) * E, CB * E, (CR - 4) * E, (TOP + 4) * E], fill=255)
d.rounded_rectangle([L * E, TOP * E, R * E, BOT * E], radius=34 * E, fill=255)
mask = m.resize(img.size, Image.LANCZOS)
# etiqueta colgante a la izquierda: todo lo que no es el gris del fondo, conectado
g = np.asarray(src).astype(int)
nogris = (np.abs(g - np.array([201, 200, 198])).sum(-1) > 30)
tag = np.zeros(nogris.shape, bool)
tag[420:600, 285:L + 10] = nogris[420:600, 285:L + 10]
a = np.maximum(np.asarray(mask), tag * 255).astype(np.uint8)
a = Image.fromarray(a).filter(ImageFilter.GaussianBlur(0.7))
res = img.convert("RGBA")
res.putalpha(a)
res = res.crop(a.point(lambda v: 255 if v > 30 else 0).getbbox())
res.save(os.path.join(AQUI, "inizio-for-her-recorte.png"))
print(res.size)

#!/usr/bin/env python3
"""Le Beau (Jean Paul Gaultier) EDT: frasco y lata sobre blanco.

La captura trae encima el botón redondo de "ampliar" del celular, sobre la base izquierda del
frasco: se tapa espejando el lado derecho del frasco (eje x=274). Después se quita el blanco
conectado al borde.
"""
import os

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

AQUI = os.path.dirname(os.path.abspath(__file__))
im = Image.open(os.path.join(AQUI, "le-beau.jpg")).convert("RGB")
W, H = im.size
CX = 274

# 1) tapar el botón: círculo (148, 898) r~64 relleno con el espejo del lado derecho
src = np.asarray(im).copy()
S = src.copy()
for y in range(820, 1000):
    for x in range(70, 232):
        S[y, x] = src[y, 2 * CX - x]
parche = Image.fromarray(S)
circ = Image.new("L", (W, H), 0)
ImageDraw.Draw(circ).ellipse((148 - 74, 898 - 74, 148 + 74, 898 + 74), fill=255)
circ = circ.filter(ImageFilter.GaussianBlur(4))
im = Image.composite(parche, im, circ)

# 2) fondo: blanco conectado a los bordes
E = 2
big = im.resize((W * E, H * E), Image.LANCZOS)
g = np.asarray(big.convert("L"))
cand = Image.fromarray(((g < 247) * 255).astype(np.uint8)).convert("RGB").copy()
for p in [(0, 0), (W * E - 1, 0), (0, H * E - 1), (W * E - 1, H * E - 1)]:
    if cand.getpixel(p) == (0, 0, 0):
        ImageDraw.floodfill(cand, p, (1, 254, 3), thresh=10)
fondo = np.all(np.asarray(cand) == (1, 254, 3), axis=-1)
m = Image.fromarray(((~fondo) * 255).astype(np.uint8))
m = m.filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.MinFilter(7))  # cierra brillos del vidrio
m = m.resize((W, H), Image.LANCZOS)
# hombros de vidrio transparente (casi blancos): se agregan a mano
mano = Image.new("L", (W * 3, H * 3), 0)
ImageDraw.Draw(mano).polygon([(x * 3, y * 3) for x, y in [
    (222, 296), (325, 296), (334, 318), (420, 350), (458, 372), (468, 392), (468, 430),
    (86, 430), (86, 392), (98, 372), (132, 352), (213, 318)]], fill=255)
mano = mano.resize((W, H), Image.LANCZOS)
m = Image.fromarray(np.maximum(np.asarray(m), np.asarray(mano))).filter(ImageFilter.GaussianBlur(0.6))
out = im.convert("RGBA")
out.putalpha(m)
out = out.crop(m.point(lambda v: 255 if v > 30 else 0).getbbox())
out.save(os.path.join(AQUI, "le-beau-recorte.png"))
print(out.size)

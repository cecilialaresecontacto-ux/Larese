#!/usr/bin/env python3
"""Le Male (tester): el torso es azul verdoso sobre fondo beige/blanco, así que se separa por
color (azul > rojo) y se rellena desde afuera; la tapa metálica va con máscara a mano."""
import os

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

AQUI = os.path.dirname(os.path.abspath(__file__))
im = Image.open(os.path.join(AQUI, "le-male.jpg")).convert("RGB")
W, H = im.size
X0, Y0, X1, Y1 = 640, 280, 1010, 1080

rgb = np.asarray(im).astype(int)
botella = (rgb[..., 2] - rgb[..., 0] > 4) | (rgb.max(axis=-1) < 40)
zona = np.zeros((H, W), bool)
zona[440:1068, X0:X1] = True
botella &= zona
# lo que no es botella y está conectado con el borde de la zona es fondo
cand = Image.fromarray(np.where(~botella, 255, 0).astype("uint8")).copy()
for p in [(X0, 440), (X1 - 1, 440), (X0, 1060), (X1 - 1, 1060), (X0, 0), (W - 1, H - 1)]:
    if cand.getpixel(p) == 255:
        ImageDraw.floodfill(cand, p, 128)
alfa = np.where(np.asarray(cand) == 128, 0, 255).astype("uint8")
alfa[~zona] = 0
alfa[:, :666] = 0   # borde de la caja

E = 4
m = Image.new("L", (W * E, H * E), 0)
d = ImageDraw.Draw(m)
s = lambda *v: [x * E for x in v]
d.rounded_rectangle(s(808, 292, 886, 420), radius=6 * E, fill=255)   # tapa y rosca
d.rectangle(s(818, 410, 876, 460), fill=255)                          # cuello
alfa = np.maximum(alfa, np.asarray(m.resize((W, H), Image.LANCZOS)))
a = Image.fromarray(alfa).filter(ImageFilter.MinFilter(3)).filter(ImageFilter.MaxFilter(3))
a = a.filter(ImageFilter.GaussianBlur(0.8))
out = im.convert("RGBA")
out.putalpha(a)
out = out.crop(a.point(lambda v: 255 if v > 30 else 0).getbbox())
out.save(os.path.join(AQUI, "le-male-recorte.png"))
print(out.size)

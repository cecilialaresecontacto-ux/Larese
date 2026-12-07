#!/usr/bin/env python3
"""Versión en español del anuncio de Bidâya "Lançamentos" con el logo de LARESE STORE.

Borra los textos en portugués (inpaint de OpenCV sobre el fondo liso), los vuelve a escribir en
español con las fuentes de la marca y suma el logo larese arriba. Arma el post (1080x1350) y la
historia (1080x1920, con el fondo extendido arriba y abajo y el pie de WhatsApp y envíos).
"""
import os
import sys

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(AQUI, "..", "herramientas", "pieza-fondo-blanco", "scripts"))
import crear_pieza as cp  # noqa: E402

ORO = (112, 80, 50)
OSCURO = (62, 34, 14)
GRANATE = (66, 10, 16)

im = Image.open(os.path.join(AQUI, "original.jpg")).convert("RGB")
a = np.array(im)
W, H = im.size

# --- borrar los textos en portugués ---
mascara = np.zeros((H, W), np.uint8)
gris = a.astype(int).sum(2)
for (x0, y0, x1, y1, umbral) in [(225, 128, 880, 284, 600), (340, 405, 475, 476, 600), (700, 1066, 855, 1093, 520)]:
    zona = gris[y0:y1, x0:x1]
    fondo = np.median(zona)
    mascara[y0:y1, x0:x1] = (zona < fondo - 25).astype(np.uint8) * 255
mascara = cv2.dilate(mascara, np.ones((7, 7), np.uint8), iterations=2)
limpio = cv2.inpaint(a, mascara, 9, cv2.INPAINT_TELEA)
img = Image.fromarray(limpio).convert("RGBA")
d = ImageDraw.Draw(img)
cx = W / 2 + 12

# --- textos en español ---
f = cp.fuente(33, "Medium")
cp.txt(d, cx, 150, "BIDÂYA PARFUMS", f, ORO, esp=33 * 0.14)
fs = cp.fuente(150, "Cursiva")
cp.txt(d, cx, 150, "Lanzamientos", fs, ORO)

ix = 408
cp.txt(d, ix, 409, "INSPIRADO EN", cp.fuente(14, "Medium"), OSCURO, esp=0.5)
cp.txt(d, ix, 425, "L'INTERDIT", cp.fuente(22, "Medium"), OSCURO)
cp.txt(d, ix, 449, "GIVENCHY", cp.fuente(22, "Medium"), OSCURO)
cp.txt(d, 777, 1066, "BLOODY HELL", cp.fuente(18, "Medium"), OSCURO, esp=0.5)

# --- logo larese ---
logo = cp.logo_mascara("texto", 190)
img.alpha_composite(cp.capa_color(logo, GRANATE), (int(W / 2 - logo.width / 2), 42))

post = img.convert("RGB").resize((1080, 1356), Image.LANCZOS).crop((0, 3, 1080, 1353))
post.save(os.path.join(AQUI, "bidaya-lanzamientos-post.png"))

# --- historia: se extiende el fondo arriba y abajo ---
esc = 1080 / W
base = img.convert("RGB").resize((1080, int(H * esc)), Image.LANCZOS)
HH = 1920
arriba = 250
hist = Image.new("RGB", (1080, HH))
tira = base.crop((0, 0, 1080, 30)).resize((1080, 1), Image.BOX).resize((1080, arriba), Image.BILINEAR)
hist.paste(tira, (0, 0))
hist.paste(base, (0, arriba))
abajo_y = arriba + base.height
falta = HH - abajo_y
piso = base.crop((0, base.height - 40, 1080, base.height)).resize((1080, 1), Image.BOX)
piso = piso.resize((1080, falta), Image.BILINEAR).filter(ImageFilter.GaussianBlur(4))
hist.paste(piso, (0, abajo_y))
m = Image.new("L", (1080, HH), 0)
md = ImageDraw.Draw(m)
md.rectangle((0, abajo_y - 30, 1080, abajo_y + 30), fill=255)
md.rectangle((0, arriba - 20, 1080, arriba + 20), fill=255)
hist = Image.composite(hist.filter(ImageFilter.GaussianBlur(8)), hist, m.filter(ImageFilter.GaussianBlur(16)))
hist = hist.convert("RGBA")
cp.pie(hist, HH - 175, 27, GRANATE)
hist.convert("RGB").save(os.path.join(AQUI, "bidaya-lanzamientos-historia.png"))
print("listo")

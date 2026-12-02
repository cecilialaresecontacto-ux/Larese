#!/usr/bin/env python3
"""Recorta los 6 frascos de la imagen de la línea Calvin Klein (fondo con frutas y flores)
con una máscara dibujada a mano: tapa + cuerpo redondeado."""
import os
from PIL import Image, ImageDraw, ImageFilter

AQUI = os.path.dirname(os.path.abspath(__file__))
im = Image.open(os.path.join(AQUI, "ck-linea-original.png")).convert("RGBA")
# nombre: (x tapa izq, x tapa der, x cuerpo izq, x cuerpo der)
FRASCOS = {
    "silky-coconut": (42, 165, 35, 172),
    "sheer-peach":   (230, 353, 226, 360),
    "nude-vanilla":  (430, 550, 423, 556),
    "cotton-musk":   (632, 755, 627, 762),
    "smooth-berry":  (828, 950, 823, 956),
    "satin-cream":   (1012, 1132, 1009, 1140),
}
TAPA = (287, 404)
CUERPO = (398, 757)
for nombre, (t0, t1, c0, c1) in FRASCOS.items():
    m = Image.new("L", im.size, 0)
    d = ImageDraw.Draw(m)
    d.rounded_rectangle((t0, TAPA[0], t1, TAPA[1]), radius=7, fill=255)
    d.rounded_rectangle((c0 + 3, CUERPO[0], c1 - 3, CUERPO[1]), radius=30, fill=255)  # 3 px adentro: sin fondo en los bordes
    m = m.filter(ImageFilter.GaussianBlur(1.2))
    p = im.copy()
    p.putalpha(m)
    p = p.crop(m.point(lambda v: 255 if v > 30 else 0).getbbox())
    p.save(os.path.join(AQUI, f"ck-{nombre}.png"))
    print(nombre, p.size)

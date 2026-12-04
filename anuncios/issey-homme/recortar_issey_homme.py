#!/usr/bin/env python3
"""L'Eau d'Issey Pour Homme: foto ambientada, frasco con máscara a mano (sin la caja)."""
import os

from PIL import Image, ImageDraw, ImageFilter

AQUI = os.path.dirname(os.path.abspath(__file__))
im = Image.open(os.path.join(AQUI, "issey-homme.jpg")).convert("RGB")
W, H = im.size
# no es tester: se borra el "TESTER / NOT FOR SALE" del vidrio interpolando entre las filas
# limpias de arriba y de abajo
import numpy as np
arr = np.asarray(im).astype(float)
YA, YB, XA, XB = 994, 1050, 640, 800
for y in range(YA + 1, YB):
    k = (y - YA) / (YB - YA)
    arr[y, XA:XB] = arr[YA, XA:XB] * (1 - k) + arr[YB, XA:XB] * k
im = Image.fromarray(arr.astype("uint8"))
E = 4
m = Image.new("L", (W * E, H * E), 0)
d = ImageDraw.Draw(m)
s = lambda *v: [x * E for x in v]
d.rounded_rectangle(s(591, 447, 837, 694), radius=3 * E, fill=255)    # tapa
d.rounded_rectangle(s(591, 688, 836, 1162), radius=8 * E, fill=255)   # frasco
a = m.resize((W, H), Image.LANCZOS).filter(ImageFilter.GaussianBlur(0.7))
out = im.convert("RGBA")
out.putalpha(a)
out = out.crop(a.point(lambda v: 255 if v > 30 else 0).getbbox())
out.save(os.path.join(AQUI, "issey-homme-recorte.png"))
print(out.size)

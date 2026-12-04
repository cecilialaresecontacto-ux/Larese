#!/usr/bin/env python3
"""Shiyaaka Sky: foto ambientada (montañas y nieve), frasco con máscara a mano."""
import os

from PIL import Image, ImageDraw, ImageFilter

AQUI = os.path.dirname(os.path.abspath(__file__))
im = Image.open(os.path.join(AQUI, "shiyaaka-sky.jpg")).convert("RGB")
W, H = im.size
# el ámbar tapa la esquina inferior derecha: se copia en espejo la esquina izquierda (limpia)
X0, X1, Y0, Y1 = 395, 540, 880, 950
esq = im.crop((X0, Y0, X1, Y1)).transpose(Image.FLIP_LEFT_RIGHT)
suave = Image.new("L", esq.size, 255)
ds = ImageDraw.Draw(suave)
for i in range(24):   # bordes de arriba y de la izquierda difuminados
    v = int(255 * i / 24)
    ds.line((0, i, esq.width, i), fill=v)
    ds.line((i, i, i, esq.height), fill=v)
im.paste(esq, (911 - esq.width, Y0), suave)
# raíz delante del vidrio (x ~540): se tapa con el vidrio de al lado
im.paste(im.crop((480, 895, 525, 950)), (528, 895))
E = 3
m = Image.new("L", (W * E, H * E), 0)
d = ImageDraw.Draw(m)
s = lambda *v: [x * E for x in v]
d.rounded_rectangle(s(396, 145, 908, 305), radius=14 * E, fill=255)   # tapa
d.rectangle(s(400, 298, 908, 325), fill=255)                          # unión
d.rounded_rectangle(s(396, 318, 911, 948), radius=14 * E, fill=255)   # frasco
a = m.resize((W, H), Image.LANCZOS).filter(ImageFilter.GaussianBlur(0.8))
out = im.convert("RGBA")
out.putalpha(a)
out = out.crop(a.point(lambda v: 255 if v > 30 else 0).getbbox())
out.save(os.path.join(AQUI, "shiyaaka-recorte.png"))
print(out.size)

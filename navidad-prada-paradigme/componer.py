#!/usr/bin/env python3
"""Historia final del Prada Paradigme: escena realista generada con IA (escena-ia.png),
con el frasco real encima (la IA lo deforma), más el logo larese y el precio."""
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.join(AQUI, "..")
FUENTES = os.path.join(RAIZ, "herramientas", "pieza-fondo-blanco", "assets", "fonts")
W, H = 1080, 1920

esc = Image.open(os.path.join(AQUI, "escena-ia.png")).convert("RGB")
orig = np.asarray(esc).astype(int)
s = H / esc.height
esc = esc.resize((round(esc.width * s), H), Image.LANCZOS)
dx = (esc.width - W) // 2
esc = esc.crop((dx, 0, dx + W, H)).filter(ImageFilter.UnsharpMask(radius=2, percent=60, threshold=2))

# --- frasco real en el lugar del frasco de la IA (x 271-482, y 603-1033 en la imagen original)
frasco = Image.open(os.path.join(AQUI, "frasco.png"))
fh = round(436 * s)
fw = round(fh * frasco.width / frasco.height)
frasco = frasco.resize((fw, fh), Image.LANCZOS)
# luz de vela: un poco más cálido y apenas más oscuro
fa = np.asarray(frasco).astype(float)
fa[..., :3] *= np.array([1.0, 0.93, 0.82]) * 0.95
xx = np.linspace(0, 1, fw)[None, :, None]
fa[..., :3] += np.clip(0.35 - xx, 0, None) * np.array([90, 55, 20])  # brillo cálido desde la vela (izquierda)
frasco = Image.fromarray(fa.clip(0, 255).astype("uint8"), "RGBA")
fx = round(376.5 * s - dx - fw / 2)
fy = round(600 * s)
base = fy + fh

lienzo = esc.convert("RGBA")
# sombra de contacto
som = Image.new("L", (W, H), 0)
ImageDraw.Draw(som).ellipse([fx - 10, base - 14, fx + fw + 10, base + 16], fill=170)
som = som.filter(ImageFilter.GaussianBlur(12))
lienzo = Image.composite(Image.new("RGBA", (W, H), (15, 6, 2, 255)), lienzo, som)
# reflejo en el mármol
ref = frasco.transpose(Image.FLIP_TOP_BOTTOM)
ra = np.asarray(ref).astype(float)
ra[..., 3] *= np.clip(1 - np.linspace(0, 1, fh) * 4, 0, 1)[:, None] * 0.28
ref = Image.fromarray(ra.astype("uint8"), "RGBA").filter(ImageFilter.GaussianBlur(2))
lienzo.alpha_composite(ref, (fx, base))
lienzo.alpha_composite(frasco, (fx, fy))

# la cinta verde pasa por delante del frasco: se restauran sus píxeles de la escena original
o = np.asarray(esc).astype(int)
r_, g_, b_ = o[..., 0], o[..., 1], o[..., 2]
cinta = (g_ > r_ + 25) & (g_ > 60)
cinta[: round(1012 * s)] = False
cm = Image.fromarray((cinta * 255).astype("uint8")).filter(ImageFilter.MaxFilter(3)).filter(ImageFilter.GaussianBlur(1.2))
lienzo = Image.composite(esc.convert("RGBA"), lienzo, cm)

# --- logo y precio arriba, sobre la pared granate
logo = Image.open(os.path.join(RAIZ, "comercial-fragancias", "public", "marca", "logo-negro.png"))
lw = 450
logo = logo.resize((lw, round(lw * logo.height / logo.width)), Image.LANCZOS)
blanco = Image.new("RGBA", logo.size, (255, 250, 240, 255))
blanco.putalpha(logo.getchannel("A"))
sombra = Image.new("RGBA", logo.size, (0, 0, 0, 255))
sombra.putalpha(logo.getchannel("A").point(lambda v: v * 0.55))
capa = Image.new("RGBA", (W, H), (0, 0, 0, 0))
ly = 250 - logo.height // 2
capa.alpha_composite(sombra, ((W - lw) // 2, ly + 4))
capa = capa.filter(ImageFilter.GaussianBlur(10))
capa.alpha_composite(blanco, ((W - lw) // 2, ly))
lienzo.alpha_composite(capa)

d = ImageDraw.Draw(lienzo)
def centrado(y, texto, f, color, esp=0, sombra=True):
    anchos = [d.textlength(ch, font=f) for ch in texto]
    total = sum(anchos) + esp * (len(texto) - 1)
    x = (W - total) / 2
    if sombra:
        sc = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        ds = ImageDraw.Draw(sc)
        xs = x
        for ch, a in zip(texto, anchos):
            ds.text((xs, y + 3), ch, font=f, fill=(20, 0, 3, 200)); xs += a + esp
        lienzo.alpha_composite(sc.filter(ImageFilter.GaussianBlur(8)))
    for ch, a in zip(texto, anchos):
        d.text((x, y), ch, font=f, fill=color); x += a + esp

centrado(400, "PRADA PARADIGME  ·  EDP 100 ML", ImageFont.truetype(os.path.join(FUENTES, "Poppins-Medium.ttf"), 30), (245, 232, 210, 255), esp=6)
# precio en dorado con degradé
fp = ImageFont.truetype(os.path.join(FUENTES, "Poppins-SemiBold.ttf"), 112)
txt = "785.000 Gs"
m = Image.new("L", (W, H), 0)
tw = d.textlength(txt, font=fp)
centrado(445, txt, fp, (0, 0, 0, 0))
ImageDraw.Draw(m).text(((W - tw) / 2, 445), txt, font=fp, fill=255)
grad = np.zeros((H, W, 4), np.uint8)
t = np.clip((np.arange(H) - 470) / 110, 0, 1)[:, None]
for k, (c0, c1) in enumerate([(255, 214), (244, 172), (210, 100)]):
    grad[..., k] = (c0 + (c1 - c0) * t).astype(np.uint8)
grad[..., 3] = 255
oro = Image.fromarray(grad, "RGBA")
lienzo = Image.composite(oro, lienzo, m)

lienzo.convert("RGB").save(os.path.join(AQUI, "historia-navidad.png"))
print("ok")

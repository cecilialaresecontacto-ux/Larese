"""Arma fondo-historia.png (1080x1920) a partir de fondo.png (1080x1350).

Ramas arriba en las esquinas; logo y "SET DE REGALO · NAVIDAD" bajados a la zona
segura de las historias; botón y pie abajo; el medio con degradé, nieve y la marca de agua.
"""
import os, random
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

AQUI = os.path.dirname(os.path.abspath(__file__))
FUENTES = os.path.join(AQUI, "..", "pieza-fondo-blanco", "assets", "fonts")
W, H = 1080, 1920
LOGO_Y = 175          # dónde va el bloque logo + texto (arriba del bloque)
BOTON_Y = 1505        # dónde va el bloque botón + pie

F = np.array(Image.open(os.path.join(AQUI, "fondo.png")).convert("RGB"))

# 1) base: degradé suave sacado del medio del fondo
medio = F[420:1110]
base = cv2.resize(cv2.resize(medio, (6, 10), interpolation=cv2.INTER_AREA), (W, H), interpolation=cv2.INTER_CUBIC)
base = cv2.GaussianBlur(base, (0, 0), 40).astype(np.float32)

def pegar(lienzo, bloque, y, plumas=(0, 40)):
    """Pega un bloque de filas con borde difuminado arriba/abajo."""
    h = bloque.shape[0]
    a = np.ones((h, 1, 1), np.float32)
    up, down = plumas
    if up:
        a[:up, 0, 0] = np.linspace(0, 1, up)
    if down:
        a[h - down:, 0, 0] = np.linspace(1, 0, down)
    zona = lienzo[y:y + h]
    lienzo[y:y + h] = zona * (1 - a) + bloque.astype(np.float32) * a

# 2) ramas de arriba: solo los costados (el centro queda con el degradé)
arriba = F[0:330].astype(np.float32)
ax = np.zeros(W, np.float32)
ax[:270] = 1; ax[810:] = 1
ax[270:320] = np.linspace(1, 0, 50); ax[760:810] = np.linspace(0, 1, 50)
ay = np.ones(330, np.float32); ay[250:] = np.linspace(1, 0, 80)
a = (ay[:, None] * ax[None, :])[..., None]
base[0:330] = base[0:330] * (1 - a) + arriba * a


def solo_lo_que_resalta(bloque, umbral=10, suave=3):
    """Máscara de lo que no es fondo (texto, logo, botón, íconos): se pega solo eso."""
    b = bloque.astype(np.float32)
    fondo = cv2.GaussianBlur(b, (0, 0), 90)
    dif = np.abs(b - fondo).max(axis=2)
    m = np.clip((dif - umbral) / 25, 0, 1)
    m = cv2.dilate(m, np.ones((5, 5), np.uint8))
    return cv2.GaussianBlur(m, (0, 0), suave)[..., None]


def pegar_figura(bloque, x, y):
    h, w = bloque.shape[:2]
    m = solo_lo_que_resalta(bloque)
    zona = base[y:y + h, x:x + w]
    base[y:y + h, x:x + w] = zona * (1 - m) + bloque.astype(np.float32) * m


# 3) logo + "SET DE REGALO · NAVIDAD" más abajo
pegar_figura(F[30:190, 300:785], 300, LOGO_Y)

# 4) botón + pie
pegar_figura(F[1125:1305, 180:900], 180, BOTON_Y)

img = Image.fromarray(np.clip(base, 0, 255).astype(np.uint8)).convert("RGBA")

# 5) marca de agua y nieve
f = ImageFont.truetype(os.path.join(FUENTES, "Poppins-Bold.ttf"), 400)
cap = Image.new("L", (W, H), 0); d = ImageDraw.Draw(cap)
bb = d.textbbox((0, 0), "larese", font=f)
d.text((W / 2 - (bb[2] - bb[0]) / 2 - bb[0], 1230 - bb[3]), "larese", font=f, fill=255)
capa = Image.new("RGBA", (W, H), (150, 175, 235, 255)); capa.putalpha(cap.point(lambda v: int(v * 0.13)))
img = Image.alpha_composite(img, capa)

random.seed(11)
nieve = Image.new("RGBA", (W, H), (0, 0, 0, 0)); dn = ImageDraw.Draw(nieve)
prohibido = [(150, 160, 930, 680), (200, 1360, 880, 1480), (150, 1490, 930, 1720)]
n = 0
while n < 110:
    x, y = random.randrange(W), random.randrange(300, H)
    if any(x0 <= x <= x1 and y0 <= y <= y1 for x0, y0, x1, y1 in prohibido):
        continue
    r = random.choice([2, 3, 3, 4, 5, 6])
    dn.ellipse((x - r, y - r, x + r, y + r), fill=(255, 255, 255, random.randint(110, 220)))
    n += 1
img = Image.alpha_composite(img, nieve.filter(ImageFilter.GaussianBlur(0.8)))
img.convert("RGB").save(os.path.join(AQUI, "fondo-historia.png"))

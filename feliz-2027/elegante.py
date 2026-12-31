"""Saludo de Año Nuevo 2027 elegante: papel crema, 2027 en relieve y cinta granate (foto de fondo IA).
Uso: python3 feliz-2027/elegante.py
"""
import os
import sys

import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(RAIZ, "herramientas/pieza-fondo-blanco/scripts"))
import crear_pieza as cp  # noqa: E402

AQUI = os.path.dirname(os.path.abspath(__file__))
EXTRA = os.path.join(RAIZ, "herramientas/fuentes-extra")
TINTA = (34, 24, 22)


def playfair(tam, estilo="Regular"):
    f = ImageFont.truetype(os.path.join(EXTRA, "PlayfairDisplay.ttf"), int(tam))
    f.set_variation_by_name(estilo)
    return f


def mascara_cinta(img):
    a = np.asarray(img.convert("RGB")).astype(int)
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    m = ((r - g > 28) & (r - b > 18)).astype("uint8") * 255
    return Image.fromarray(m).filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.GaussianBlur(1.5))


def relieve(fondo, cinta, digitos, x, y0, tam, paso):
    """Números grandes en relieve seco (blind emboss), por debajo de la cinta."""
    W, H = fondo.size
    m = Image.new("L", (W, H), 0)
    d = ImageDraw.Draw(m)
    f = playfair(tam)
    for i, c in enumerate(digitos):
        d.text((x, y0 + i * paso), c, font=f, fill=255, anchor="mt")
    luz = ImageChops.subtract(m, ImageChops.offset(m, 3, 3)).filter(ImageFilter.GaussianBlur(1.6))
    sombra = ImageChops.subtract(m, ImageChops.offset(m, -3, -3)).filter(ImageFilter.GaussianBlur(1.6))
    fuera = ImageChops.invert(cinta)
    capa_l = Image.new("RGBA", (W, H), (255, 255, 250, 0))
    capa_l.putalpha(ImageChops.multiply(luz.point(lambda v: min(255, int(v * 1.0))), fuera))
    capa_s = Image.new("RGBA", (W, H), (120, 100, 85, 0))
    capa_s.putalpha(ImageChops.multiply(sombra.point(lambda v: int(v * 0.6)), fuera))
    fondo.alpha_composite(capa_s)
    fondo.alpha_composite(capa_l)


def espaciado(d, x, y, t, f, color, esp):
    for ch in t:
        d.text((x, y), ch, font=f, fill=color)
        x += d.textlength(ch, font=f) + esp


def pieza(salida, H):
    W = 1080
    base = Image.open(os.path.join(AQUI, "cinta.png")).convert("RGB").resize((W, 1920), Image.LANCZOS)
    if H != 1920:
        top = 300
        base = base.crop((0, top, W, top + H))
    img = base.convert("RGBA")
    cinta = mascara_cinta(img)
    h = H > 1500
    relieve(img, cinta, "2027", 880, 30 if h else 10, 560 if h else 400, 470 if h else 330)
    d = ImageDraw.Draw(img)
    x = 95
    y = 240 if h else 110
    logo = cp.logo_mascara("texto", 200 if h else 170)
    img.alpha_composite(cp.capa_color(logo, cp.GRANATE), (x, y))
    y += logo.height + (115 if h else 110)
    fc = cp.fuente(66 if h else 58, "Cursiva")
    for r in ("Para mi querida", "comunidad"):
        d.text((x, y), r, font=fc, fill=cp.GRANATE)
        y += cp.alto_linea(fc, 1.0)
    y += 28 if h else 26
    fs = playfair(52 if h else 46)
    espaciado(d, x, y, "FELIZ", fs, TINTA, fs.size * 0.42)
    y += cp.alto_linea(fs, 1.25)
    espaciado(d, x, y, "AÑO NUEVO", fs, TINTA, fs.size * 0.42)
    y += cp.alto_linea(fs, 1.15) + 6
    fy = playfair(205 if h else 190)
    d.text((x - 8, y - fy.size * 0.18), "2027", font=fy, fill=TINTA)
    y += fy.size * 1.08
    d.line((x, y, x + 120, y), fill=cp.GRANATE, width=2)
    y += 46 if h else 36
    fm = cp.fuente(30 if h else 27, "Light")
    for r in ("Gracias por cada pedido, cada", "mensaje y cada recomendación.",
              "Les deseo un 2027 lleno de", "salud, amor y mucho éxito."):
        d.text((x, y), r, font=fm, fill=TINTA)
        y += cp.alto_linea(fm, 1.36 if h else 1.45)
    y += 26 if h else 18
    ff = cp.fuente(46 if h else 42, "Cursiva")
    d.text((x, y), "Con cariño, Ceci", font=ff, fill=cp.GRANATE)
    y += cp.alto_linea(ff, 1.1) + 4
    fd = cp.fuente(20 if h else 18, "Medium")
    espaciado(d, x + 4, y, "LARESE STORE", fd, cp.GRIS, fd.size * 0.4)
    print(salida, "fin:", int(y + 30))
    img.convert("RGB").save(os.path.join(AQUI, salida), quality=95)


if __name__ == "__main__":
    pieza("feliz-2027-elegante-historia.png", 1920)
    pieza("feliz-2027-elegante-post.png", 1350)

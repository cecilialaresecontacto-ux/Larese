"""Larese Store apoyando a la Cruz Roja Paraguaya (Nueva Italia): las remeras sobre fondo blanco.

Uso: python3 cruz-roja-apoyo/armar.py   (desde la raíz del repo). Sale en post e historia.
"""
import os
import sys

from PIL import Image, ImageDraw, ImageFilter

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(RAIZ, "herramientas/pieza-fondo-blanco/scripts"))
import crear_pieza as cp  # noqa: E402

AQUI = os.path.join(RAIZ, "cruz-roja-apoyo")
ROJO = (213, 32, 39)


def armar(fmt):
    h = 1920 if fmt == "historia" else 1350
    w = 1080
    dy = 250 if fmt == "historia" else 0
    img = Image.new("RGBA", (w, h), (255, 255, 255, 255))
    cx = w / 2
    d = ImageDraw.Draw(img)

    logo = cp.logo_mascara("texto", 230)
    img.alpha_composite(cp.capa_color(logo, cp.GRANATE), (int(cx - logo.width / 2), 60 + dy))
    y = 60 + dy + logo.height + 22
    fc = cp.fuente(66, "Cursiva")
    cp.txt(d, cx, y, "Larese Store", fc, cp.GRIS)
    y += cp.alto_linea(fc, 0.9)
    ft = cp.fuente(70, "Bold")
    cp.txt(d, cx, y, "APOYANDO A LA", ft, cp.TEXTO)
    y += cp.alto_linea(ft, 0.95)
    ft2 = cp.fuente(96, "Bold")
    cp.txt(d, cx, y, "CRUZ ROJA", ft2, ROJO)
    y += cp.alto_linea(ft2, 0.95)
    fs = cp.fuente(26, "Medium")
    cp.txt(d, cx, y, "CRUZ ROJA PARAGUAYA · NUEVA ITALIA", fs, cp.GRIS, esp=26 * 0.12)
    y += cp.alto_linea(fs, 1.0) + (70 if fmt == "historia" else 40)

    rem = Image.open(os.path.join(AQUI, "remeras.png")).convert("RGBA")
    ancho = w * (0.94 if fmt == "historia" else 0.88)
    esc = ancho / rem.width
    rem = rem.resize((int(rem.width * esc), int(rem.height * esc)), Image.LANCZOS)
    x = int(cx - rem.width / 2)
    base = y + rem.height
    sombra = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ds = ImageDraw.Draw(sombra)
    ds.ellipse((x + 40, base - 14, x + rem.width - 40, base + 22), fill=(52, 24, 22, 45))
    img.alpha_composite(sombra.filter(ImageFilter.GaussianBlur(16)))
    img.alpha_composite(rem, (x, int(y)))
    d = ImageDraw.Draw(img)
    y = base + (80 if fmt == "historia" else 46)

    fm = cp.fuente(30, "Light")
    for linea in ("Orgullosos de acompañar a quienes", "están siempre para ayudar."):
        cp.txt(d, cx, y, linea, fm, cp.TEXTO)
        y += cp.alto_linea(fm, 1.25)

    pie_y = h - (265 if fmt == "historia" else 72)
    cp.pie(img, pie_y, 26, cp.GRANATE)
    salida = os.path.join(AQUI, f"cruz-roja-apoyo-{fmt}.png")
    img.convert("RGB").save(salida)
    print(salida, "texto hasta", int(y), "pie", pie_y)


if __name__ == "__main__":
    for f in ("post", "historia"):
        armar(f)

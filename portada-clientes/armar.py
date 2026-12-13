"""Portada para reel de TikTok / Instagram: "¿Qué dicen nuestros clientes?".

Fondo blanco, tipografía y colores de la marca. Formato 1080x1920 con todo lo
importante dentro del recorte 3:4 que muestra la grilla de Instagram (y 240-1680).
Uso: python3 portada-clientes/armar.py
"""
import math
import os
import sys

from PIL import Image, ImageDraw

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(AQUI, "..", "herramientas", "pieza-fondo-blanco", "scripts"))
from crear_pieza import (  # noqa: E402
    GRANATE, TEXTO, alto_linea, capa_color, cargar_producto, fuente, logo_mascara, marca_de_agua, pie, txt,
)

W, H = 1080, 1920
GRIS_ROSADO = (150, 112, 116)
BURBUJA = (247, 238, 236)
PRODUCTOS = ["raneen/producto.png", "asad-polar/producto.png", "supremacy-collectors/producto.png"]


def estrella(d, cx, cy, r, color):
    pts = []
    for i in range(10):
        ang = -math.pi / 2 + i * math.pi / 5
        rr = r if i % 2 == 0 else r * 0.42
        pts.append((cx + rr * math.cos(ang), cy + rr * math.sin(ang)))
    d.polygon(pts, fill=color)


def burbuja(img, x0, y0, x1, y1, cola_izq):
    capa = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(capa)
    d.rounded_rectangle((x0, y0, x1, y1), radius=46, fill=BURBUJA + (255,))
    if cola_izq:
        d.polygon([(x0 + 60, y1 - 4), (x0 + 30, y1 + 44), (x0 + 120, y1 - 4)], fill=BURBUJA + (255,))
    else:
        d.polygon([(x1 - 60, y1 - 4), (x1 - 30, y1 + 44), (x1 - 120, y1 - 4)], fill=BURBUJA + (255,))
    img.alpha_composite(capa)
    d = ImageDraw.Draw(img)
    # comillas granate y cinco estrellas chicas dentro de la burbuja
    fq = fuente(130, "Serif")
    d.text((x0 + 34, y0 - 18), "“", font=fq, fill=GRANATE)
    cy = (y0 + y1) / 2 + 4
    for i in range(3):  # puntitos de "escribiendo..."
        r = 15
        x = x0 + 200 + i * 62
        d.ellipse((x - r, cy - r, x + r, cy + r), fill=GRIS_ROSADO)


def armar():
    img = Image.new("RGBA", (W, H), (255, 255, 255, 255))
    marca_de_agua(img, 1240)
    d = ImageDraw.Draw(img)
    cx = W / 2

    y = 230
    logo = logo_mascara("texto", 270)
    img.alpha_composite(capa_color(logo, GRANATE), (int(cx - logo.width / 2), y))
    y += logo.height + 40

    fc = fuente(118, "Cursiva")
    txt(d, cx, y, "¿Qué dicen", fc, GRIS_ROSADO)
    y += alto_linea(fc) * 0.92
    ft = fuente(150, "Bold")
    for linea in ("NUESTROS", "CLIENTES?"):
        txt(d, cx, y, linea, ft, TEXTO)
        y += alto_linea(ft) * 0.98
    y += 10
    for i in range(5):
        estrella(d, cx + (i - 2) * 78, y + 30, 30, GRANATE)
    y += 110

    burbuja(img, 150, y, 560, y + 128, cola_izq=True)
    burbuja(img, 520, y + 180, 930, y + 308, cola_izq=False)
    y += 380

    # tres frascos de la tienda, apoyados en una sombra suave
    alto = 250
    xs = [cx - 250, cx, cx + 250]
    sombra = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(sombra).ellipse((cx - 400, y + alto - 18, cx + 400, y + alto + 30), fill=(52, 24, 22, 28))
    img.alpha_composite(sombra)
    for ruta, x in zip(PRODUCTOS, xs):
        p, _ = cargar_producto(os.path.join(AQUI, "..", ruta))
        p = p.resize((int(p.width * alto / p.height), alto), Image.LANCZOS)
        img.alpha_composite(p, (int(x - p.width / 2), int(y)))
    y += alto + 55

    fs = fuente(40, "Medium")
    txt(d, cx, y, "Perfumes originales · Envíos a todo Paraguay", fs, GRIS_ROSADO)

    salida = os.path.join(AQUI, "portada-clientes.png")
    img.convert("RGB").save(salida)
    print(salida, "texto hasta y =", int(y + alto_linea(fs)))


if __name__ == "__main__":
    armar()

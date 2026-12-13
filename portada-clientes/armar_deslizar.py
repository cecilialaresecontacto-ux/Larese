"""Portada de carrusel "¿Qué dicen nuestros clientes? Deslizá y averiguá", con el estilo
bordo de la serie de Navidad: fondo granate, título Cinzel crema, frase en negrita cursiva
rosada, destellos, frascos tipo sticker, botón blanco y pie con WhatsApp y envíos.
Uso: python3 portada-clientes/armar_deslizar.py   (sale en post y en historia)
"""
import math
import os
import sys

from PIL import Image, ImageDraw, ImageFont

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(AQUI, "..", "herramientas", "pieza-granate"))
sys.path.insert(0, os.path.join(AQUI, "..", "herramientas", "pieza-fondo-blanco", "scripts"))
import crear_granate as cg  # noqa: E402
import crear_pieza as cp  # noqa: E402

PRODUCTOS = ["portada-clientes/fotos/libre-frasco.png", "portada-clientes/fotos/lemale.png", "bloody-hell-navidad/bloody-hell.png"]
M = {
    "post": dict(W=1080, H=1350, y0=44, logo=170, linea=24, titulo=98, frase=48, estrella=20, prod=250,
                 cta=34, pie=26),
    "historia": dict(W=1080, H=1920, y0=210, logo=230, linea=30, titulo=124, frase=62, estrella=28, prod=390,
                     cta=40, pie=30),
}


def estrella(d, cx, cy, r, color):
    pts = []
    for i in range(10):
        ang = -math.pi / 2 + i * math.pi / 5
        rr = r if i % 2 == 0 else r * 0.42
        pts.append((cx + rr * math.cos(ang), cy + rr * math.sin(ang)))
    d.polygon(pts, fill=color)


def armar(formato):
    m = M[formato]
    W, H = m["W"], m["H"]
    img = cg.fondo_granate(W, H)
    cx = W / 2
    y = m["y0"]

    logo = cp.logo_mascara("texto", m["logo"])
    img.alpha_composite(cp.capa_color(logo, cg.CREMA), (int(cx - logo.width / 2), int(y)))
    y += logo.height + m["linea"] * 1.6
    d = ImageDraw.Draw(img)

    f = cp.fuente(m["linea"], "Medium")
    cg.espaciado(d, cx, y, "OPINIONES", f, cg.ROSADO, m["linea"] * 0.42)
    y += cp.alto_linea(f) + m["linea"] * 1.0

    ft = cg.cinzel(m["titulo"])
    for linea in ("¿QUÉ DICEN", "NUESTROS", "CLIENTES?"):
        cp.txt(d, cx, y, linea, ft, cg.CREMA, esp=ft.size * 0.02)
        y += cp.alto_linea(ft, 1.0)
    y += m["frase"] * 0.15

    ff = ImageFont.truetype(os.path.join(cg.EXTRA, "PlayfairDisplay-Italic.ttf"), m["frase"])
    ff.set_variation_by_name("Bold Italic")
    cp.txt(d, cx, y, "Deslizá y averiguá", ff, cg.ROSADO)
    y += cp.alto_linea(ff) + m["estrella"] * 1.0

    for i in range(5):
        estrella(d, cx + (i - 2) * m["estrella"] * 2.7, y + m["estrella"], m["estrella"], cg.CREMA)
    y += m["estrella"] * 2 + m["prod"] * 0.2

    alto = m["prod"]
    paso = min(alto * 0.85, 300)
    for ruta, x in zip(PRODUCTOS, (cx - paso, cx, cx + paso)):
        p = cg.cargar(os.path.join(AQUI, "..", ruta))
        p = p.resize((int(p.width * alto / p.height), alto), Image.LANCZOS)
        s = cg.sticker(p, 9)
        img.alpha_composite(s, (int(x - s.width / 2), int(y - 27)))
    cg.pildora(img, cx, y + alto + 4, "Clientes felices", m["cta"] * 0.85, giro=-4)
    y += alto + m["cta"] * 2.6

    # botón blanco con flecha para invitar a deslizar
    texto = "Deslizá para ver         "
    yb = cg.boton_blanco(img, cx, y, texto, m["cta"])
    t = m["cta"]
    xr = cx + ImageDraw.Draw(img).textlength(texto, font=cp.fuente(t, "Medium")) / 2
    ya = y + t * 0.5 + cp.alto_linea(cp.fuente(t, "Medium")) / 2
    d = ImageDraw.Draw(img)
    color = (40, 12, 14)
    d.line((xr - t * 1.3, ya, xr - t * 0.15, ya), fill=color, width=max(3, int(t * 0.1)))
    d.line((xr - t * 0.55, ya - t * 0.38, xr - t * 0.12, ya), fill=color, width=max(3, int(t * 0.1)))
    d.line((xr - t * 0.55, ya + t * 0.38, xr - t * 0.12, ya), fill=color, width=max(3, int(t * 0.1)))
    cg.pie(img, yb + m["pie"] * 1.6, m["pie"])

    cg.brillos(img, [(25, m["y0"] + 150, 110, m["y0"] + 420, 3), (W - 110, m["y0"] + 150, W - 25, m["y0"] + 420, 3),
                     (25, H * 0.55, 80, H * 0.72, 2), (W - 80, H * 0.55, W - 25, H * 0.72, 2)], semilla=11)
    salida = os.path.join(AQUI, f"portada-deslizar-{formato}.png")
    img.convert("RGB").save(salida)
    print(formato, "pie en y =", int(yb + m["pie"] * 3.6), "de", H)


if __name__ == "__main__":
    for fmt in M:
        armar(fmt)

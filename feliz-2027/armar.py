"""Saludo "Feliz y próspero año nuevo 2027" de Larese Store, fondo blanco (post e historia).
Uso: python3 feliz-2027/armar.py
"""
import math
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(RAIZ, "herramientas/pieza-fondo-blanco/scripts"))
import crear_pieza as cp  # noqa: E402
sys.path.insert(0, os.path.join(RAIZ, "herramientas/pieza-granate"))
import crear_granate as g  # noqa: E402

AQUI = os.path.dirname(os.path.abspath(__file__))
ORO_CLARO, ORO_OSCURO = (232, 200, 130), (176, 128, 58)
ROSADO = cp.GRIS


def texto_oro(img, cx, y, texto, f, esp=0):
    W, H = img.size
    m = Image.new("L", (W, H), 0)
    cp.txt(ImageDraw.Draw(m), cx, y, texto, f, 255, esp=esp)
    caja = m.getbbox()
    t = np.linspace(0, 1, caja[3] - caja[1])[:, None, None]
    arr = np.array(ORO_CLARO) * (1 - t) + np.array(ORO_OSCURO) * t
    oro = Image.fromarray(np.repeat(arr, W, axis=1).astype("uint8"), "RGB").convert("RGBA")
    capa = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    capa.paste(oro, (0, caja[1]))
    capa.putalpha(m)
    sombra = Image.new("RGBA", (W, H), (120, 80, 30, 0))
    sombra.putalpha(m.filter(ImageFilter.GaussianBlur(14)).point(lambda v: int(v * 0.25)))
    img.alpha_composite(sombra, (0, 8))
    img.alpha_composite(capa)
    return caja[3]


def destello(d, x, y, r, color):
    d.polygon([(x, y - r), (x + r * 0.2, y - r * 0.2), (x + r, y), (x + r * 0.2, y + r * 0.2),
               (x, y + r), (x - r * 0.2, y + r * 0.2), (x - r, y), (x - r * 0.2, y - r * 0.2)], fill=color)


def fuegos(img, cx, cy, radio, rayos, color, semilla):
    """Fuego artificial dorado de líneas finas que se desvanecen hacia afuera."""
    rng = np.random.default_rng(semilla)
    capa = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(capa)
    for i in range(rayos):
        a = 2 * math.pi * i / rayos + rng.uniform(-0.05, 0.05)
        r0, r1 = radio * 0.28, radio * rng.uniform(0.8, 1.0)
        pasos = 14
        for k in range(pasos):
            t0, t1 = k / pasos, (k + 1) / pasos
            ra, rb = r0 + (r1 - r0) * t0, r0 + (r1 - r0) * t1
            alfa = int(220 * (1 - t0) ** 0.6)
            d.line((cx + ra * math.cos(a), cy + ra * math.sin(a), cx + rb * math.cos(a), cy + rb * math.sin(a)),
                   fill=color + (alfa,), width=3)
        px, py = cx + r1 * 1.06 * math.cos(a), cy + r1 * 1.06 * math.sin(a)
        d.ellipse((px - 4, py - 4, px + 4, py + 4), fill=color + (200,))
    img.alpha_composite(capa)


def confeti(img, zonas, semilla, tercero=cp.GRANATE):
    rng = np.random.default_rng(semilla)
    capa = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(capa)
    for (x0, y0, x1, y1, n) in zonas:
        for _ in range(n):
            x, y = rng.uniform(x0, x1), rng.uniform(y0, y1)
            c = [ORO_CLARO, ORO_OSCURO, tercero][rng.integers(0, 3)]
            tipo = rng.integers(0, 3)
            if tipo == 0:
                destello(d, x, y, rng.uniform(8, 18), c + (int(rng.uniform(150, 240)),))
            elif tipo == 1:
                r = rng.uniform(3, 6)
                d.ellipse((x - r, y - r, x + r, y + r), fill=c + (200,))
            else:
                ang = rng.uniform(0, math.pi)
                l = rng.uniform(8, 14)
                d.line((x - l * math.cos(ang), y - l * math.sin(ang), x + l * math.cos(ang), y + l * math.sin(ang)),
                       fill=c + (190,), width=4)
    img.alpha_composite(capa)


MENSAJE = ("Gracias por elegirnos y confiar en nosotros.", "Que este año venga lleno de momentos",
           "lindos, amor y tu perfume favorito.")


def pieza(W, H, salida, bordo=False, cursiva="Larese Store te desea un", mensaje=MENSAJE,
          firma="CON CARIÑO, EL EQUIPO DE LARESE STORE", compacto=False, ig=False):
    h = H > 1500
    img = g.fondo_granate(W, H).convert("RGBA") if bordo else cp.fondo(W, H, cp.FONDO).convert("RGBA")
    tx, sub, lg = (g.CREMA, g.ROSADO, g.CREMA) if bordo else (cp.TEXTO, ROSADO, cp.GRANATE)
    cx = W / 2
    fuegos(img, 120, 150 if h else 105, 105 if h else 85, 22, ORO_OSCURO, 1)
    fuegos(img, W - 120, 175 if h else 115, 90 if h else 72, 18, ORO_CLARO, 2)
    if h:
        fuegos(img, W - 100, 1180, 70, 16, (190, 138, 146), 3)
        fuegos(img, 100, 1120, 60, 16, ORO_CLARO, 4)
    d = ImageDraw.Draw(img)
    logo = cp.logo_mascara("texto", 260 if h else 210)
    y = 245 if ig else ((150 if compacto else 200) if h else (55 if compacto else 70))
    img.alpha_composite(cp.capa_color(logo, lg), (int(cx - logo.width / 2), y))
    y += logo.height + (60 if ig else ((90 if compacto else 120) if h else (40 if compacto else 55)))
    fc = cp.fuente(76 if ig else ((84 if compacto else 92) if h else (66 if compacto else 74)), "Cursiva")
    cp.txt(d, cx, y, cursiva, fc, sub)
    y += cp.alto_linea(fc, 1.05) + (40 if h else 18)
    ft = cp.fuente(94 if ig else ((104 if compacto else 118) if h else (80 if compacto else 92)), "Bold")
    for linea in ("FELIZ Y", "PRÓSPERO", "AÑO NUEVO"):
        cp.txt(d, cx, y, linea, ft, tx, esp=ft.size * 0.02)
        y += cp.alto_linea(ft, 1.02)
    fy = cp.fuente(195 if ig else ((240 if compacto else 290) if h else (150 if compacto else 205)), "Serif")
    y -= int(fy.size * 0.22)
    y = texto_oro(img, cx, y, "2027", fy, esp=fy.size * 0.04) + (50 if h else 38)
    d = ImageDraw.Draw(img)
    d.line((cx - 130, y, cx + 130, y), fill=ORO_OSCURO, width=3)
    destello(d, cx, y, 14, ORO_OSCURO)
    y += 55 if h else 32
    fm = cp.fuente(36 if ig else (38 if h else 32), "Light")
    for r in mensaje:
        cp.txt(d, cx, y, r, fm, tx)
        y += cp.alto_linea(fm, 1.12 if ig else (1.22 if compacto else 1.3))
    y += 40 if h else 22
    fd = cp.fuente(30 if h else 26, "Medium")
    cp.txt(d, cx, y, firma, fd, sub, esp=fd.size * 0.18)
    y += cp.alto_linea(fd) + (60 if h else 40)
    if ig:
        print("fin del texto:", y)
    elif bordo:
        g.pie(img, y, 30 if h else 26)
    else:
        cp.pie(img, y, 30 if h else 26, cp.GRANATE)
    confeti(img, [(30, 30, W - 30, 90 if h else 70, 22), (20, 400, 75, H - 400, 8),
                  (W - 75, 400, W - 20, H - 400, 8), (30, H - 70, W - 30, H - 20, 14)], 2027, g.CREMA if bordo else cp.GRANATE)
    img.convert("RGB").save(os.path.join(AQUI, salida), quality=95)


if __name__ == "__main__":
    pieza(1080, 1350, "feliz-2027-post.png")
    pieza(1080, 1920, "feliz-2027-historia.png")
    pieza(1080, 1350, "feliz-2027-bordo-post.png", bordo=True)
    pieza(1080, 1920, "feliz-2027-bordo-historia.png", bordo=True)
    COMUNIDAD = dict(bordo=True, compacto=True, cursiva="Para mi querida comunidad",
                     mensaje=("Gracias por cada pedido, cada mensaje", "y cada recomendación. Ustedes hicieron",
                              "que este año sea muy especial para mí.", "Les deseo un 2027 lleno de salud,",
                              "amor y mucho éxito. ¡Las quiero!"),
                     firma="CON TODO MI CARIÑO, CECI · LARESE STORE")
    pieza(1080, 1350, "feliz-2027-comunidad-post.png", **COMUNIDAD)
    pieza(1080, 1920, "feliz-2027-comunidad-historia.png", **COMUNIDAD)
    pieza(1080, 1920, "feliz-2027-comunidad-ig-historia.png", ig=True, **COMUNIDAD)

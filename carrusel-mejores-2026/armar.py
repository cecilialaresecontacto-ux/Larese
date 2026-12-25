"""Carrusel "Las mejores fragancias del 2026" con el estilo bordo y dorado de la referencia.

python3 carrusel-mejores-2026/armar.py
"""
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.dirname(AQUI)
sys.path.insert(0, os.path.join(RAIZ, "herramientas/pieza-fondo-blanco/scripts"))
sys.path.insert(0, os.path.join(RAIZ, "herramientas/pieza-granate"))
import crear_pieza as cp  # noqa: E402
import crear_granate as g  # noqa: E402

W, H = 1080, 1350
EXTRA = os.path.join(RAIZ, "herramientas/fuentes-extra")
ORO_CLARO, ORO_OSCURO = (240, 214, 156), (184, 136, 66)
CREMA = (246, 230, 205)

PERFUMES = [
    # escena, nombre (lineas), notas, marca, corrimiento hacia abajo de la escena
    ("escena-1.png", ["CLUB DE NUIT", "WOMAN"], "Durazno · Rosa · Lichi · Pachulí · Vainilla",
     "ARMAF · EXTRAIT DE PARFUM", 40),
    ("escena-2.png", ["HAWAS DIVA"], "Frutos rojos · Lichi · Rosa · Incienso · Vainilla",
     "RASASI · EAU DE PARFUM", 0),
    ("escena-3.png", ["SHIYAAKA SNOW"], "Bergamota · Neroli · Pimienta rosa · Cardamomo",
     "KHADLAJ · EAU DE PARFUM", 10),
    ("escena-4.png", ["EAU ESSENTIELLE"], "Pera · Azahar · Jazmín · Cedro · Almizcle",
     "ISSEY MIYAKE · L'EAU D'ISSEY", 80),
    ("escena-5.png", ["ELADARIA"], "Mandarina · Rosa · Peonía · Almizcle · Vainilla",
     "CREED · EAU DE PARFUM", 0),
]


def playfair_it(tam):
    return ImageFont.truetype(os.path.join(EXTRA, "PlayfairDisplay-Italic.ttf"), int(tam))


def degradado_oro(w, h):
    t = np.linspace(0, 1, h)[:, None, None]
    a, b = np.array(ORO_CLARO), np.array(ORO_OSCURO)
    arr = a * (1 - t) + b * t
    arr = np.repeat(arr, w, axis=1)
    return Image.fromarray(arr.astype("uint8"), "RGB").convert("RGBA")


def texto_oro(img, cx, y, texto, f, esp=0, sombra=True):
    """Texto centrado relleno con degradé dorado y una sombra suave detrás."""
    tmp = Image.new("L", (W, H), 0)
    d = ImageDraw.Draw(tmp)
    cp.txt(d, cx, y, texto, f, 255, esp=esp)
    caja = tmp.getbbox()
    if not caja:
        return y
    if sombra:
        sh = Image.new("RGBA", (W, H), (20, 2, 6, 0))
        sh.putalpha(tmp.filter(ImageFilter.GaussianBlur(10)).point(lambda v: int(v * 0.75)))
        img.alpha_composite(sh)
    oro = degradado_oro(W, caja[3] - caja[1] + 2)
    capa = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    capa.paste(oro, (0, caja[1]))
    capa.putalpha(tmp)
    img.alpha_composite(capa)
    return caja[3]


def linea_oro(img, cx, y, ancho):
    d = ImageDraw.Draw(img)
    for i in range(int(ancho)):
        t = abs(i / ancho - 0.5) * 2
        a = int(230 * (1 - t ** 2))
        d.point((cx - ancho / 2 + i, y), fill=ORO_OSCURO + (a,))
        d.point((cx - ancho / 2 + i, y + 1), fill=ORO_CLARO + (a // 2,))


def oscurecer(img, y0, y1, a0, a1):
    capa = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(capa)
    for y in range(int(y0), int(y1)):
        t = (y - y0) / max(1, y1 - y0)
        d.line([(0, y), (W, y)], fill=(18, 2, 6, int(a0 + (a1 - a0) * t)))
    img.alpha_composite(capa)


def escena(ruta, bajar):
    im = Image.open(os.path.join(AQUI, ruta)).convert("RGBA")
    im = im.resize((W, round(im.height * W / im.width)), Image.LANCZOS)
    lienzo = Image.new("RGBA", (W, H))
    if bajar:
        tira = im.crop((0, 0, W, 6)).resize((W, bajar + 40), Image.BILINEAR)
        lienzo.paste(tira.filter(ImageFilter.GaussianBlur(25)), (0, 0))
    lienzo.paste(im, (0, bajar))
    if bajar:  # costura suave entre la tira estirada y la foto
        mezcla = im.crop((0, 0, W, 60)).filter(ImageFilter.GaussianBlur(20))
        lienzo.alpha_composite(mezcla, (0, bajar))
        lienzo.paste(im.crop((0, 30, W, im.height)), (0, bajar + 30))
    return lienzo


def logo_oro(img, cy, ancho):
    m = cp.logo_mascara("texto", ancho)
    capa = degradado_oro(m.width, m.height)
    capa.putalpha(m)
    img.alpha_composite(capa, (int(W / 2 - m.width / 2), int(cy - m.height / 2)))


def lamina(n, p):
    ruta, nombre, notas, marca, bajar = p
    img = escena(ruta, bajar)
    oscurecer(img, 0, 380, 150, 0)
    oscurecer(img, 1130, H, 0, 225)
    cx = W / 2
    y = texto_oro(img, cx, 52, f"Nº {n}  ·  TOP 2026", g.cinzel(26, "Bold"), esp=6)
    y += 22
    for i, linea in enumerate(nombre):
        tam = 78
        while cp.ancho_txt(ImageDraw.Draw(img), linea, g.cinzel(tam, "Bold"), esp=3) > 960:
            tam -= 2
        y = texto_oro(img, cx, y + (0 if i == 0 else 6), linea, g.cinzel(tam, "Bold"), esp=3)
    y += 24
    linea_oro(img, cx, y, 300)
    y += 20
    texto_oro(img, cx, y, notas, playfair_it(31))
    # pie
    texto_oro(img, cx, 1222, marca, g.cinzel(30, "Bold"), esp=5)
    linea_oro(img, cx, 1272, 220)
    logo_oro(img, 1308, 140)
    return img


def portada(laminas):
    img = g.fondo_granate(W, H)
    # rayo de luz diagonal
    rayo = Image.new("L", (W, H), 0)
    ImageDraw.Draw(rayo).polygon([(-200, -100), (260, -100), (760, 900), (420, 900)], fill=110)
    rayo = rayo.filter(ImageFilter.GaussianBlur(90))
    capa = Image.new("RGBA", (W, H), (255, 214, 170, 0))
    capa.putalpha(rayo)
    img.alpha_composite(capa)
    cx = W / 2
    logo_oro(img, 95, 170)
    cp.txt(ImageDraw.Draw(img), cx, 160, "Top 5 de Larese Store", cp.fuente(58, "Cursiva"), CREMA)
    y = 260
    for linea in ["LAS MEJORES", "FRAGANCIAS", "DEL 2026"]:
        y = texto_oro(img, cx, y, linea, g.cinzel(96, "Bold"), esp=4) + 14
    linea_oro(img, cx, y + 12, 360)
    texto_oro(img, cx, y + 36, "Deslizá y descubrí nuestras favoritas", playfair_it(34))
    # abanico con las 5 escenas
    tw, th = 270, 338
    giros = [-14, -7, 0, 7, 14]
    xs = [165, 350, 540, 730, 915]
    ys = [1030, 1000, 985, 1000, 1030]
    orden = [0, 4, 1, 3, 2]
    for i in orden:
        t = laminas[i].resize((tw, th), Image.LANCZOS)
        m = Image.new("L", (tw, th), 0)
        ImageDraw.Draw(m).rounded_rectangle((0, 0, tw - 1, th - 1), 18, fill=255)
        marco = Image.new("RGBA", (tw + 8, th + 8), (0, 0, 0, 0))
        mm = Image.new("L", marco.size, 0)
        ImageDraw.Draw(mm).rounded_rectangle((0, 0, tw + 7, th + 7), 21, fill=255)
        marco.paste(degradado_oro(tw + 8, th + 8), (0, 0), mm)
        marco.paste(t, (4, 4), m)
        r = marco.rotate(giros[i], resample=Image.BICUBIC, expand=True)
        sh = Image.new("RGBA", r.size, (10, 0, 3, 0))
        sh.putalpha(r.split()[3].filter(ImageFilter.GaussianBlur(16)).point(lambda v: int(v * 0.6)))
        img.alpha_composite(sh, (int(xs[i] - r.width / 2 + 8), int(ys[i] - r.height / 2 + 14)))
        img.alpha_composite(r, (int(xs[i] - r.width / 2), int(ys[i] - r.height / 2)))
    return img


def cierre():
    img = g.fondo_granate(W, H)
    cx = W / 2
    logo_oro(img, 330, 380)
    d = ImageDraw.Draw(img)
    cp.txt(d, cx, 470, "¿Cuál es tu favorita?", cp.fuente(86, "Cursiva"), CREMA)
    texto_oro(img, cx, 610, "CONTANOS EN LOS COMENTARIOS", g.cinzel(38, "Bold"), esp=4)
    linea_oro(img, cx, 690, 360)
    texto_oro(img, cx, 725, "Perfumes 100% originales", playfair_it(40))
    g.boton_blanco(img, cx, 900, "Pedí el tuyo por WhatsApp", 40)
    g.pie(img, 1200, 30)
    return img


if __name__ == "__main__":
    laminas = [lamina(i + 1, p) for i, p in enumerate(PERFUMES)]
    portada(laminas).convert("RGB").save(os.path.join(AQUI, "mejores-2026-00-portada.png"))
    for i, l in enumerate(laminas):
        l.convert("RGB").save(os.path.join(AQUI, f"mejores-2026-0{i + 1}.png"))
    cierre().convert("RGB").save(os.path.join(AQUI, "mejores-2026-06-cierre.png"))
    print("ok")

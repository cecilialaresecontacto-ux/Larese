"""Saludo "Buen sábado" de Larese Store, fondo blanco (post e historia).
Uso: python3 buen-sabado/armar.py
"""
import os
import sys

from PIL import Image, ImageDraw, ImageFilter

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(RAIZ, "herramientas/pieza-fondo-blanco/scripts"))
import crear_pieza as cp  # noqa: E402

AQUI = os.path.dirname(os.path.abspath(__file__))
REC = os.path.join(RAIZ, "carrusel-mejores-2027/recortes")
# (archivo, alto relativo): los de los costados más chicos, el del centro más alto
FRASCOS = [("yara.png", 0.78), ("black-opium-over-red.png", 0.82), ("devotion.png", 1.0),
           ("libre-platine.png", 0.86), ("flora-gardenia-intense.png", 0.80)]


def frascos(img, y_top, alto, ancho_max):
    ims = []
    for f, k in FRASCOS:
        im = Image.open(os.path.join(REC, f)).convert("RGBA")
        h = int(alto * k)
        ims.append(im.resize((max(1, int(im.width * h / im.height)), h), Image.LANCZOS))
    solap = 0.10
    total = sum(i.width for i in ims) - solap * sum(i.width for i in ims[1:])
    if total > ancho_max:
        esc = ancho_max / total
        ims = [i.resize((int(i.width * esc), int(i.height * esc)), Image.LANCZOS) for i in ims]
        total = ancho_max
    W = img.size[0]
    cy_base = y_top + max(i.height for i in ims)
    x = W / 2 - total / 2
    pos = []
    for i, im in enumerate(ims):
        pos.append((im, int(x), int(cy_base - im.height)))
        x += im.width * (1 - solap)
    orden = [0, 4, 1, 3, 2]  # el del centro adelante
    for j in orden:
        im, px, py = pos[j]
        sombra = Image.new("RGBA", img.size, (0, 0, 0, 0))
        ds = ImageDraw.Draw(sombra)
        ds.ellipse((px + im.width * 0.08, py + im.height - 18, px + im.width * 0.92, py + im.height + 22),
                   fill=(60, 30, 30, 70))
        img.alpha_composite(sombra.filter(ImageFilter.GaussianBlur(14)))
        img.alpha_composite(im, (px, py))
    return cy_base


def pieza(W, H, salida):
    h = H > 1500
    img = cp.fondo(W, H, cp.FONDO).convert("RGBA")
    cp.marca_de_agua(img, H * 0.55)
    d = ImageDraw.Draw(img)
    cx = W / 2
    logo = cp.logo_mascara("texto", 230 if h else 200)
    y = 230 if h else 55
    img.alpha_composite(cp.capa_color(logo, cp.GRANATE), (int(cx - logo.width / 2), y))
    y += logo.height + (60 if h else 30)
    fc = cp.fuente(92 if h else 80, "Cursiva")
    cp.txt(d, cx, y, "Te deseamos un", fc, cp.GRIS)
    y += cp.alto_linea(fc, 1.0) + 10
    ft = cp.fuente(118 if h else 108, "Bold")
    cp.txt(d, cx, y, "¡BUEN SÁBADO!", ft, cp.TEXTO, esp=ft.size * 0.01)
    y += cp.alto_linea(ft, 0.98)
    fd = cp.fuente(30 if h else 27, "Medium")
    cp.txt(d, cx, y + 6, "PERFUMES 100% ORIGINALES", fd, cp.GRIS, esp=fd.size * 0.2)
    y += cp.alto_linea(fd) + (50 if h else 28)
    alto = 760 if h else 450
    y = frascos(img, y, alto, W - 120) + (70 if h else 40)
    d = ImageDraw.Draw(img)
    fm = cp.fuente(38 if h else 33, "Light")
    for r in ("Regalate un momento para vos", "y disfrutá tu perfume favorito."):
        cp.txt(d, cx, y, r, fm, cp.TEXTO)
        y += cp.alto_linea(fm, 1.25)
    y += 30 if h else 22
    y = cp.boton(img, cx, y, "¡Escribinos por WhatsApp!", 40 if h else 34, cp.GRANATE) + (45 if h else 30)
    cp.pie(img, y, 28 if h else 25, cp.GRANATE)
    print(salida, "fin:", int(y + 60))
    img.convert("RGB").save(os.path.join(AQUI, salida), quality=95)


if __name__ == "__main__":
    pieza(1080, 1350, "buen-sabado-post.png")
    pieza(1080, 1920, "buen-sabado-historia.png")

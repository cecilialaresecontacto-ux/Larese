#!/usr/bin/env python3
"""Post 1080x1350 con el estilo de los anuncios de fondo blanco de LARESE STORE
(logo arriba, frase en cursiva, producto, nombre, precio, botón y pie con íconos).

Uso:
    python3 crear_post.py spec.json salida.png

Spec (JSON; "imagen" es relativa al spec, ideal con fondo blanco liso):
{
  "imagen": "my-way.jpg",
  "frase": "El regalo perfecto esta Navidad",
  "nombre": "MY WAY",
  "detalle": "GIORGIO ARMANI · EAU DE PARFUM",
  "precio": "Gs. 698.000",
  "cta": "¡Pedí el tuyo!"
}
"""
import json
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

AQUI = os.path.dirname(os.path.abspath(__file__))
HERR = os.path.join(AQUI, "..", "pieza-fondo-blanco")
sys.path.insert(0, os.path.join(HERR, "scripts"))
from crear_pieza import alto_linea, fuente, icono_camion, icono_chat, txt  # noqa: E402

W, H = 1080, 1350
BORDO = (74, 8, 16)          # botón e íconos
TEXTO = (58, 18, 22)         # nombre y precio
MALVA = (140, 92, 98)        # subtítulo
CURSIVA = (122, 84, 88)
MARCA_AGUA = (244, 242, 242)

DEFECTO = {"frase": "El regalo perfecto esta Navidad", "cta": "¡Pedí el tuyo!"}


def sin_fondo(ruta):
    """Quita el blanco que toca los bordes (relleno desde las esquinas) con borde suave."""
    im = Image.open(ruta).convert("RGB")
    a = np.asarray(im).astype(int)
    blanco = (np.abs(a - 255).sum(2) < 18).astype(np.uint8) * 255
    m = Image.fromarray(blanco)
    for p in [(0, 0), (im.width - 1, 0), (0, im.height - 1), (im.width - 1, im.height - 1)]:
        ImageDraw.floodfill(m, p, 128)
    fondo = np.asarray(m) == 128
    alfa = Image.fromarray(np.where(fondo, 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1))
    im = im.convert("RGBA")
    im.putalpha(alfa)
    # recorte justo al producto (sin la sombra gris clarita que deja la foto abajo)
    solido = Image.fromarray(((np.abs(a - 255).sum(2) > 90) * 255).astype(np.uint8))
    x0, y0, x1, y1 = solido.getbbox()
    return im.crop((x0 - 4, y0 - 4, x1 + 4, y1 + 4))


def logo(color, ancho):
    # logo "larese STORE" (máscara en gris: blanco = letra)
    m = Image.open(os.path.join(HERR, "assets", "logo_texto_mascara.png")).convert("L")
    m = m.resize((ancho, round(ancho * m.height / m.width)), Image.LANCZOS)
    c = Image.new("RGBA", m.size, color + (255,))
    c.putalpha(m)
    return c


def pie(img, y, tam):
    d = ImageDraw.Draw(img)
    f = fuente(tam, "Medium")
    r = tam * 1.05
    items = [(icono_chat, "0972 736 002"), (icono_camion, "Envíos a todo Paraguay")]
    sep = tam * 2.0
    anchos = [2 * r + tam * 0.6 + d.textlength(t, font=f) for _, t in items]
    x = W / 2 - (sum(anchos) + sep) / 2
    cy = y + r
    for (ic, t), aw in zip(items, anchos):
        d.ellipse((x, cy - r, x + 2 * r, cy + r), fill=BORDO)
        ic(d, x + r, cy, r * 0.82)
        d.text((x + 2 * r + tam * 0.6, cy - alto_linea(f) / 2 - tam * 0.05), t, font=f, fill=TEXTO)
        x += aw + sep


def boton(img, cy, texto, tam):
    d = ImageDraw.Draw(img)
    f = fuente(tam, "SemiBold")
    w = d.textlength(texto, font=f)
    alto = tam * 2.1
    d.rounded_rectangle((W / 2 - w / 2 - tam * 1.25, cy - alto / 2, W / 2 + w / 2 + tam * 1.25, cy + alto / 2),
                        radius=alto / 2, fill=BORDO)
    txt(d, W / 2, cy - alto_linea(f) / 2 - tam * 0.08, texto, f, (255, 255, 255))


def main():
    ruta_spec, salida = sys.argv[1], sys.argv[2]
    s = dict(DEFECTO, **json.load(open(ruta_spec, encoding="utf-8")))
    base = os.path.dirname(os.path.abspath(ruta_spec))
    img = Image.new("RGBA", (W, H), (255, 255, 255, 255))

    # marca de agua "larese" gris muy claro detrás del producto (como en los otros anuncios)
    ma = Image.open(os.path.join(HERR, "assets", "logo_texto_mascara.png"))
    mw = 1500
    ma = ma.resize((mw, round(mw * ma.height / ma.width)), Image.LANCZOS)
    capa = Image.new("RGBA", ma.size, MARCA_AGUA + (255,))
    capa.putalpha(ma)
    img.alpha_composite(capa, ((W - mw) // 2, 510 - ma.height // 2))

    # logo y frase en cursiva
    lg = logo(TEXTO, 290)
    img.alpha_composite(lg, ((W - lg.width) // 2, 56))
    d = ImageDraw.Draw(img)
    fc = ImageFont.truetype(os.path.join(HERR, "assets", "fonts", "PinyonScript-Regular.ttf"), 66)
    txt(d, W / 2, 142, s["frase"], fc, CURSIVA)

    # producto (frasco + caja) con sombra suave
    prod = sin_fondo(os.path.join(base, s["imagen"]))
    pw = 820
    ph = round(pw * prod.height / prod.width)
    if ph > 565:
        ph = 565
        pw = round(ph * prod.width / prod.height)
    prod = prod.resize((pw, ph), Image.LANCZOS).filter(ImageFilter.UnsharpMask(radius=2, percent=60, threshold=2))
    px, py = (W - pw) // 2, 246
    sombra = Image.new("L", (W, H), 0)
    ImageDraw.Draw(sombra).ellipse((px + 30, py + ph - 26, px + pw - 30, py + ph + 22), fill=70)
    sombra = sombra.filter(ImageFilter.GaussianBlur(16))
    img = Image.composite(Image.new("RGBA", (W, H), (60, 40, 40, 255)), img, sombra)
    img.alpha_composite(prod, (px, py))

    # nombre, detalle, precio
    d = ImageDraw.Draw(img)
    y = py + ph + 24
    fn = fuente(86, "Bold")
    txt(d, W / 2, y, s["nombre"], fn, TEXTO)
    y += alto_linea(fn, 1.0) + 2
    fd = fuente(28, "Medium")
    txt(d, W / 2, y, s["detalle"], fd, MALVA, esp=5)
    y += alto_linea(fd, 1.0) + 14
    fp = fuente(80, "SemiBold")
    txt(d, W / 2, y, s["precio"], fp, TEXTO)
    y += alto_linea(fp, 1.0) + 22

    boton(img, y + 34, s["cta"], 32)
    pie(img, y + 96, 24)

    img.convert("RGB").save(salida)
    print("fin del contenido en y =", round(y + 96 + 50), "de", H)


if __name__ == "__main__":
    main()

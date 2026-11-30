#!/usr/bin/env python3
"""
Pieza de NOTAS OLFATIVAS de LARESE STORE (post 1080x1350, fondo blanco).

Arriba: logo, "NOTAS OLFATIVAS", nombre del perfume y la marca (en letra serif,
para que se distinga) seguida de los detalles. Foto del producto a la izquierda,
notas de salida / corazón / fondo a la derecha, precio y pie.

Uso:
    python3 crear_notas.py spec.json salida.png

Spec (JSON):
{
  "titulo": "Paradoxe Intense",
  "marca": "Prada",
  "detalle": "EDP · Floral ambarado",          # opcional
  "imagen": "foto.jpg",                         # ruta absoluta o relativa al spec
  "recorte": [x0, y0, x1, y1],                  # opcional: parte de la foto a usar
  "blanquear_fondo": true,                      # opcional: pasa a blanco un fondo gris liso
  "precio": 768000,                             # opcional, en guaraníes
  "notas": [["Salida", ["Neroli"]], ["Corazón", ["Jazmín", "Ámbar"]], ["Fondo", ["Musgo"]]]
}
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from crear_pieza import (  # noqa: E402
    ACENTO, FONDO, FUENTES, GRIS, TEXTO, Image, ImageDraw, ImageFilter, ImageFont, ImageOps,
    ajustar, alto_linea, capa_color, fondo, fuente, logo_mascara, np, pie, precio, txt,
)

W, H = 1080, 1350


def fuente_marca(tam):
    return ImageFont.truetype(os.path.join(FUENTES, "PlayfairDisplay-SemiBold.woff"), int(tam))


def linea_marca(d, cx, y, marca, detalle):
    """Marca en serif mayúscula + ' · detalle' en Poppins gris, todo centrado en una línea."""
    for k in (1.0, 0.92, 0.85, 0.78, 0.7):
        fm, fd = fuente_marca(34 * k), fuente(28 * k, "Medium")
        esp_m, esp_d = 3.2 * k, 1.1 * k
        tm = marca.upper()
        td = ("  ·  " + detalle.upper()) if detalle else ""
        wm = sum(d.textlength(c, font=fm) + esp_m for c in tm) - esp_m
        wd = sum(d.textlength(c, font=fd) + esp_d for c in td) - esp_d if td else 0
        if wm + wd <= W - 120:
            break
    x = cx - (wm + wd) / 2
    am, _ = fm.getmetrics()
    ad, _ = fd.getmetrics()
    base = y + am  # alinear ambas fuentes por la línea de base
    for c in tm:
        d.text((x, base - am), c, font=fm, fill=TEXTO)
        x += d.textlength(c, font=fm) + esp_m
    x += esp_d - esp_m
    for c in td:
        d.text((x, base - ad), c, font=fd, fill=GRIS)
        x += d.textlength(c, font=fd) + esp_d
    return y + alto_linea(fm, 1.1)


def cargar_foto(spec):
    foto = ImageOps.exif_transpose(Image.open(spec["imagen"])).convert("RGB")
    if spec.get("recorte"):
        foto = foto.crop(tuple(spec["recorte"]))
    if spec.get("blanquear_fondo"):
        w, h = foto.size
        for p in [(0, 0), (w - 1, 0), (0, h - 1), (w - 1, h - 1),
                  (w // 2, 0), (w // 2, h - 1), (0, h // 2), (w - 1, h // 2)]:
            ImageDraw.floodfill(foto, p, (255, 255, 255), thresh=14)
    # recorta el margen blanco para que el producto se vea grande
    ys, xs = np.where(np.array(foto).min(axis=2) < 225)
    if len(xs):
        p = 20
        foto = foto.crop((max(0, xs.min() - p), max(0, ys.min() - p),
                          min(foto.width, xs.max() + p), min(foto.height, ys.max() + p)))
    return foto


def armar(spec):
    img = fondo(W, H, FONDO)
    d = ImageDraw.Draw(img)
    cx = W / 2

    logo = logo_mascara("texto", 210)
    img.alpha_composite(capa_color(logo, TEXTO), (int(cx - logo.width / 2), 56))
    y = 56 + logo.height + 40
    fe = fuente(30, "SemiBold")
    txt(d, cx, y, "NOTAS OLFATIVAS", fe, GRIS, esp=1.8)
    y += alto_linea(fe, 1.05)
    ft, lt, _ = ajustar(d, spec["titulo"].upper(), 104, 60, W - 130, 2, "Bold")
    for l in lt:
        txt(d, cx, y, l, ft, TEXTO)
        y += alto_linea(ft, 0.86)
    y += 10
    y = linea_marca(d, cx, y, spec.get("marca", ""), spec.get("detalle", ""))
    top = y + 26

    pie_y = H - 60 - 24 * 2.1
    bottom = pie_y - 40
    if spec.get("precio"):
        bottom -= alto_linea(fuente(64, "Bold"), 1.05) + 20

    # foto a la izquierda, entera, con bordes fundidos al blanco
    foto = cargar_foto(spec)
    bx0, by0, bx1, by1 = 30, top, 580, bottom
    esc = min((bx1 - bx0) / foto.width, (by1 - by0) / foto.height)
    foto = foto.resize((int(foto.width * esc), int(foto.height * esc)), Image.LANCZOS)
    m = Image.new("L", foto.size, 0)
    ImageDraw.Draw(m).rectangle((14, 14, foto.width - 14, foto.height - 14), fill=255)
    m = m.filter(ImageFilter.GaussianBlur(8))
    foto = Image.composite(foto, Image.new("RGB", foto.size, FONDO), m)
    img.paste(foto, (int(bx0 + (bx1 - bx0 - foto.width) / 2), int(by0 + (by1 - by0 - foto.height) / 2)))

    # notas a la derecha: el tamaño se ajusta para que entren todas
    d = ImageDraw.Draw(img)
    x0, x1 = 630, 1040
    grupos = spec["notas"]
    for tam in range(36, 20, -1):
        fl, fn = fuente(min(26, tam * 0.75), "SemiBold"), fuente(tam, "Bold")
        sep = tam * 1.55
        if all(d.textlength(n, font=fn) <= x1 - x0 for _, ns in grupos for n in ns):
            alto = sum(alto_linea(fl, 1.2) + alto_linea(fn, 1.0) * len(ns) for _, ns in grupos) \
                + (len(grupos) - 1) * sep
            if alto <= bottom - top:
                break
    yy = (top + bottom) / 2 - alto / 2
    for i, (et, ns) in enumerate(grupos):
        x = x0
        for ch in et.upper():
            d.text((x, yy), ch, font=fl, fill=GRIS)
            x += d.textlength(ch, font=fl) + 2.5
        yy += alto_linea(fl, 1.2)
        for n in ns:
            d.text((x0, yy), n, font=fn, fill=TEXTO)
            yy += alto_linea(fn, 1.0)
        if i < len(grupos) - 1:
            yy += sep * 0.45
            d.line((x0, yy, x0 + 90, yy), fill=(210, 210, 210), width=3)
            yy += sep * 0.55

    if spec.get("precio"):
        precio(img, cx, bottom + 20, spec, 64)
    pie(img, pie_y, 24, ACENTO)
    return img.convert("RGB")


def main():
    if len(sys.argv) != 3:
        print(__doc__)
        sys.exit(1)
    with open(sys.argv[1], encoding="utf-8") as fh:
        spec = json.load(fh)
    if not os.path.isabs(spec["imagen"]):
        spec["imagen"] = os.path.join(os.path.dirname(os.path.abspath(sys.argv[1])), spec["imagen"])
    os.makedirs(os.path.dirname(os.path.abspath(sys.argv[2])), exist_ok=True)
    armar(spec).save(sys.argv[2], "PNG")
    print(sys.argv[2])


if __name__ == "__main__":
    main()

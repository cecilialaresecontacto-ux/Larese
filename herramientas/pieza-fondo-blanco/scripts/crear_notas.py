#!/usr/bin/env python3
"""
Pieza de NOTAS OLFATIVAS de LARESE STORE (post 1080x1350, fondo blanco).

Arriba: logo, "NOTAS OLFATIVAS", la marca grande en letra serif, el nombre del
perfume y los detalles en gris. Foto del producto a la izquierda,
notas de salida / corazón / fondo a la derecha, precio y pie.

Uso:
    python3 crear_notas.py spec.json salida.png            # post 1080x1350
    python3 crear_notas.py spec.json salida.png historia   # historia 1080x1920

En la historia el producto va grande al centro y las notas en tres columnas debajo.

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

TAMANOS = {"post": (1080, 1350), "historia": (1080, 1920)}
# medidas por formato: logo, márgenes de la app arriba/abajo, tamaños de letra
MEDIDAS = {
    "post": dict(logo_w=210, logo_y=56, eti=26, marca=76, tit=80, det=26, pre=64, pie=24, pie_y=60),
    "historia": dict(logo_w=240, logo_y=170, eti=30, marca=88, tit=92, det=30, pre=84, pie=30, pie_y=190),
}


def fuente_marca(tam):
    return ImageFont.truetype(os.path.join(FUENTES, "PlayfairDisplay-SemiBold.woff"), int(tam))


def cargar_foto(spec):
    foto = ImageOps.exif_transpose(Image.open(spec["imagen"])).convert("RGBA")
    # un PNG recortado (con transparencia) se apoya sobre blanco, no sobre negro
    fondo = Image.new("RGBA", foto.size, (255, 255, 255, 255))
    fondo.alpha_composite(foto)
    foto = fondo.convert("RGB")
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


def pegar_foto(img, foto, caja):
    """Foto entera, lo más grande posible dentro de caja, con los bordes fundidos al blanco."""
    bx0, by0, bx1, by1 = caja
    esc = min((bx1 - bx0) / foto.width, (by1 - by0) / foto.height)
    foto = foto.resize((int(foto.width * esc), int(foto.height * esc)), Image.LANCZOS)
    m = Image.new("L", foto.size, 0)
    ImageDraw.Draw(m).rectangle((14, 14, foto.width - 14, foto.height - 14), fill=255)
    m = m.filter(ImageFilter.GaussianBlur(8))
    foto = Image.composite(foto, Image.new("RGB", foto.size, FONDO), m)
    img.paste(foto, (int(bx0 + (bx1 - bx0 - foto.width) / 2), int(by0 + (by1 - by0 - foto.height) / 2)))


def etiqueta(d, x, y, texto, f, centrado=False):
    """Texto chico en gris con letras separadas (SALIDA, CORAZÓN, FONDO)."""
    t = texto.upper()
    if centrado:
        x -= (sum(d.textlength(c, font=f) + 2.5 for c in t) - 2.5) / 2
    for ch in t:
        d.text((x, y), ch, font=f, fill=GRIS)
        x += d.textlength(ch, font=f) + 2.5


def notas_columna(d, grupos, top, bottom):
    """Post: las notas una debajo de la otra, a la derecha de la foto."""
    x0, x1 = 630, 1040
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
        etiqueta(d, x0, yy, et, fl)
        yy += alto_linea(fl, 1.2)
        for n in ns:
            d.text((x0, yy), n, font=fn, fill=TEXTO)
            yy += alto_linea(fn, 1.0)
        if i < len(grupos) - 1:
            yy += sep * 0.45
            d.line((x0, yy, x0 + 90, yy), fill=(210, 210, 210), width=3)
            yy += sep * 0.55


def notas_tres_columnas(d, grupos, y, w):
    """Historia: salida, corazón y fondo lado a lado, centrados. Devuelve el alto usado."""
    n = len(grupos)
    ancho = (w - 80) / n
    for tam in range(40, 20, -1):
        fl, fn = fuente(min(28, tam * 0.72), "SemiBold"), fuente(tam, "Bold")
        if all(d.textlength(x, font=fn) <= ancho - 24 for _, ns in grupos for x in ns):
            break
    alto = alto_linea(fl, 1.3) + alto_linea(fn, 1.05) * max(len(ns) for _, ns in grupos)
    for i, (et, ns) in enumerate(grupos):
        cx = 40 + ancho * (i + 0.5)
        etiqueta(d, cx, y, et, fl, centrado=True)
        yy = y + alto_linea(fl, 1.3)
        for x in ns:
            txt(d, cx, yy, x, fn, TEXTO)
            yy += alto_linea(fn, 1.05)
        if i:
            lx = 40 + ancho * i
            d.line((lx, y + 6, lx, y + alto - 6), fill=(215, 215, 215), width=3)
    return alto


def alto_notas_tres_columnas(d, grupos, w):
    img = Image.new("RGB", (w, 10))
    return notas_tres_columnas(ImageDraw.Draw(img), grupos, 0, w)


def armar(spec, formato="post"):
    W, H = TAMANOS[formato]
    M = MEDIDAS[formato]
    img = fondo(W, H, FONDO)
    d = ImageDraw.Draw(img)
    cx = W / 2

    logo = logo_mascara("texto", M["logo_w"])
    img.alpha_composite(capa_color(logo, TEXTO), (int(cx - logo.width / 2), M["logo_y"]))
    y = M["logo_y"] + logo.height + 34
    fe = fuente(M["eti"], "SemiBold")
    txt(d, cx, y, "NOTAS OLFATIVAS", fe, GRIS, esp=1.6)
    y += alto_linea(fe, 1.0) + 4
    # marca grande, en serif
    marca = spec.get("marca", "").upper()
    for tam in range(M["marca"], 40, -2):
        fm = fuente_marca(tam)
        esp_m = tam * 0.09
        if sum(d.textlength(c, font=fm) + esp_m for c in marca) - esp_m <= W - 120:
            break
    txt(d, cx, y, marca, fm, TEXTO, esp=esp_m)
    y += alto_linea(fm, 1.0)
    # nombre del perfume
    ft, lt, _ = ajustar(d, spec["titulo"].upper(), M["tit"], 50, W - 130, 2, "Bold")
    for l in lt:
        txt(d, cx, y, l, ft, TEXTO)
        y += alto_linea(ft, 0.86)
    if spec.get("detalle"):
        y += 8
        fd = fuente(M["det"], "Medium")
        txt(d, cx, y, spec["detalle"].upper(), fd, GRIS, esp=1.1)
        y += alto_linea(fd, 1.15)
    top = y + 24

    pie_y = H - M["pie_y"] - M["pie"] * 2.1
    bottom = pie_y - 40
    if spec.get("precio"):
        bottom -= alto_linea(fuente(M["pre"], "Bold"), 1.05) + 20
    foto = cargar_foto(spec)

    if formato == "historia":
        alto_n = alto_notas_tres_columnas(d, spec["notas"], W)
        y_notas = bottom - alto_n - 10
        pegar_foto(img, foto, (90, top + 10, W - 90, y_notas - 50))
        notas_tres_columnas(ImageDraw.Draw(img), spec["notas"], y_notas, W)
    else:
        pegar_foto(img, foto, (30, top, 580, bottom))
        notas_columna(ImageDraw.Draw(img), spec["notas"], top, bottom)

    if spec.get("precio"):
        precio(img, cx, bottom + 20, spec, M["pre"])
    pie(img, pie_y, M["pie"], ACENTO)
    return img.convert("RGB")


def main():
    if len(sys.argv) not in (3, 4) or (len(sys.argv) == 4 and sys.argv[3] not in TAMANOS):
        print(__doc__)
        sys.exit(1)
    formato = sys.argv[3] if len(sys.argv) == 4 else "post"
    with open(sys.argv[1], encoding="utf-8") as fh:
        spec = json.load(fh)
    if not os.path.isabs(spec["imagen"]):
        spec["imagen"] = os.path.join(os.path.dirname(os.path.abspath(sys.argv[1])), spec["imagen"])
    os.makedirs(os.path.dirname(os.path.abspath(sys.argv[2])), exist_ok=True)
    armar(spec, formato).save(sys.argv[2], "PNG")
    print(sys.argv[2])


if __name__ == "__main__":
    main()

"""Combo de 3 decants de 5 ml: Coco Mademoiselle Intense, Light Blue y Devotion EDP.

Uso: python3 combo-coco-lightblue-devotion/armar.py [precio]
Sin precio, en lugar del precio dice "Consultá el precio".
Fondo blanco con la tipografía de la marca.

Sale en 3 tamaños: feed (1080x1350), cuadrado (1080x1080) e historia (1080x1920, historias y reels).
"""
import os
import sys

from PIL import Image, ImageDraw

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(RAIZ, "herramientas/pieza-fondo-blanco/scripts"))
import crear_pieza as cp  # noqa: E402

AQUI = os.path.join(RAIZ, "combo-coco-lightblue-devotion")
NOMBRE = "combo-coco-lightblue-devotion"

PRODUCTOS = [  # foto, nombre, marca
    ("coco.png", "Coco Mademoiselle", "Chanel · Intense"),
    ("light-blue.png", "Light Blue", "Dolce & Gabbana"),
    ("devotion.png", "Devotion", "Dolce & Gabbana · EDP"),
]
CURSIVA = "Combo · Perfumes originales"
TITULO = "TRÍO FAVORITO"
BAJADA = "3 decants de 5 ml · Ideales para la cartera"
PRECIO = int(sys.argv[1]) if len(sys.argv) > 1 else None
CTA = "¡Pedí el tuyo!"

F = {
    "feed": dict(w=1080, h=1350, logo_w=200, logo_y=50, cur=54, tit=104, baj=24,
                 prod=(372, 940), nom=27, det=19, pre_lbl=22, pre=92, cta=32, pie=24, pie_y=46),
    "cuadrado": dict(w=1080, h=1080, logo_w=170, logo_y=36, cur=44, tit=84, baj=20,
                     prod=(292, 725), nom=23, det=16, pre_lbl=18, pre=74, cta=27, pie=20, pie_y=30),
    "historia": dict(w=1080, h=1920, logo_w=240, logo_y=170, cur=64, tit=120, baj=28,
                     prod=(560, 1300), nom=32, det=22, pre_lbl=26, pre=110, cta=40, pie=28, pie_y=200),
}


def armar(fmt):
    m = F[fmt]
    w, h = m["w"], m["h"]
    img = Image.new("RGBA", (w, h), (255, 255, 255, 255))
    cx = w / 2
    p0, p1 = m["prod"]
    cp.marca_de_agua(img, (p0 + p1) / 2)

    logo = cp.logo_mascara("texto", m["logo_w"])
    img.alpha_composite(cp.capa_color(logo, cp.GRANATE), (int(cx - logo.width / 2), m["logo_y"]))
    d = ImageDraw.Draw(img)
    y = m["logo_y"] + logo.height + m["cur"] * 0.2
    fc = cp.fuente(m["cur"], "Cursiva")
    cp.txt(d, cx, y, CURSIVA, fc, cp.GRIS)
    y += cp.alto_linea(fc, 0.85)
    ft = cp.fuente(m["tit"], "Bold")
    cp.txt(d, cx, y, TITULO, ft, cp.TEXTO)
    y += cp.alto_linea(ft, 0.92)
    fb = cp.fuente(m["baj"], "Medium")
    cp.txt(d, cx, y, BAJADA.upper(), fb, cp.GRIS, esp=m["baj"] * 0.06)

    # frascos en fila, alineados abajo, con nombre, marca y "5 ml"
    fn = cp.fuente(m["nom"], "SemiBold")
    fd = cp.fuente(m["det"], "Medium")
    alto_txt = cp.alto_linea(fn, 1.0) + cp.alto_linea(fd, 1.15) * 2
    x0, x1 = w * 0.05, w * 0.95
    cw = (x1 - x0) / 3
    base = p1 - alto_txt - (p1 - p0) * 0.03
    alto_max = base - p0
    for i, (foto, nombre, marca) in enumerate(PRODUCTOS):
        prod = Image.open(os.path.join(AQUI, foto)).convert("RGBA")
        esc = min(cw * 0.94 / prod.width, alto_max / prod.height)
        prod = prod.resize((int(prod.width * esc), int(prod.height * esc)), Image.LANCZOS)
        pcx = x0 + cw * (i + 0.5)
        # sombra suave
        sombra = Image.new("RGBA", img.size, (0, 0, 0, 0))
        ds = ImageDraw.Draw(sombra)
        ds.ellipse((pcx - prod.width * 0.45, base - 10, pcx + prod.width * 0.45, base + 12), fill=(52, 24, 22, 40))
        from PIL import ImageFilter
        img.alpha_composite(sombra.filter(ImageFilter.GaussianBlur(10)))
        img.alpha_composite(prod, (int(pcx - prod.width / 2), int(base - prod.height)))
        d = ImageDraw.Draw(img)
        ty = base + (p1 - p0) * 0.03
        cp.txt(d, pcx, ty, nombre.upper(), fn, cp.TEXTO, esp=m["nom"] * 0.04)
        ty += cp.alto_linea(fn, 1.0)
        cp.txt(d, pcx, ty, marca.upper(), fd, cp.GRIS, esp=m["det"] * 0.08)
        ty += cp.alto_linea(fd, 1.15)
        cp.txt(d, pcx, ty, "5 ML", fd, cp.GRANATE, esp=m["det"] * 0.12)

    # precio del combo, botón y pie
    r = m["pie"] * 1.05
    pie_y = h - m["pie_y"] - 2 * r
    fl = cp.fuente(m["pre_lbl"], "SemiBold")
    fp = cp.fuente(m["pre"], "SemiBold")
    fcta = cp.fuente(m["cta"], "SemiBold")
    alto_cta = cp.alto_linea(fcta) + m["cta"] * 0.9
    bloque = cp.alto_linea(fl, 1.2) + cp.alto_linea(fp, 0.95) + m["cta"] * 0.5 + alto_cta
    y = (p1 + pie_y) / 2 - bloque / 2 - m["pie"] * 0.3
    if PRECIO:
        cp.txt(d, cx, y, "LOS 3 POR", fl, cp.GRIS, esp=m["pre_lbl"] * 0.3)
        y += cp.alto_linea(fl, 1.2)
        cp.txt(d, cx, y, "Gs. " + f"{PRECIO:,}".replace(",", "."), fp, cp.TEXTO)
    else:
        cp.txt(d, cx, y, "PERFUMES 100% ORIGINALES", fl, cp.GRIS, esp=m["pre_lbl"] * 0.3)
        y += cp.alto_linea(fl, 1.2)
        cp.txt(d, cx, y, "Consultá el precio", cp.fuente(m["pre"] * 0.62, "SemiBold"), cp.TEXTO)
    y += cp.alto_linea(fp, 0.95) + m["cta"] * 0.5
    cp.boton(img, cx, y, CTA, m["cta"], cp.GRANATE)
    cp.pie(img, pie_y, m["pie"], cp.GRANATE)
    salida = os.path.join(AQUI, f"{NOMBRE}-{fmt}.png")
    img.convert("RGB").save(salida)
    print(salida)


if __name__ == "__main__":
    for fmt in F:
        armar(fmt)

#!/usr/bin/env python3
"""
Anuncio "Nuevos lanzamientos" de LARESE STORE (fondo blanco, estilo de marca).

Logo larese bordó, línea en cursiva, título grande, los productos lado a lado
(2 a 4) con su nombre, marca y precio debajo, botón y pie. Sin notas.

Uso:
    python3 crear_lanzamientos.py spec.json salida.png            # post 1080x1350
    python3 crear_lanzamientos.py spec.json salida.png historia   # historia 1080x1920

Spec (JSON):
{
  "linea": "Recién llegados",
  "titulo": "Nuevos lanzamientos",
  "productos": [{"nombre": "Khamrah Mira", "marca": "Lattafa", "precio": 290000, "imagen": "../fotos/khamrah-mira.jpg"}, ...],
  "cta": "¡Pedí el tuyo!",
  "fondo_facha": true                      # opcional: panel bordó de lujo detrás de los productos
}
"""
import json
import os
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import crear_perfume as cpf  # noqa: E402
import crear_pieza as cp  # noqa: E402
from crear_pieza import Image, ImageDraw, ImageFilter, ImageFont  # noqa: E402

BLANCO = (255, 255, 255)
LINEA = (226, 214, 214)
MEDIDAS = {
    "post": dict(size=(1080, 1350), logo_w=190, logo_y=46, cur=56, tit=84, nom=40, mar=22, pre=50, cta=32, pie=22, pie_y=48),
    "historia": dict(size=(1080, 1920), logo_w=230, logo_y=170, cur=66, tit=96, nom=46, mar=26, pre=58, cta=38, pie=28, pie_y=190),
}


def poppins(peso, tam):
    return ImageFont.truetype(os.path.join(cp.FUENTES, f"Poppins-{peso}.ttf"), int(tam))


def pegar(img, prod, caja):
    x0, y0, x1, y1 = caja
    esc = min((x1 - x0) / prod.width, (y1 - y0) / prod.height)
    p = prod.resize((max(1, int(prod.width * esc)), max(1, int(prod.height * esc))), Image.LANCZOS)
    p = cp.nitido(p, esc)
    px = int((x0 + x1 - p.width) / 2)
    py = int(y1 - p.height)
    sombra = Image.new("L", img.size, 0)
    sw = p.width * 0.8
    ImageDraw.Draw(sombra).ellipse((px + (p.width - sw) / 2, py + p.height - 18, px + (p.width + sw) / 2, py + p.height + 22), fill=140)
    img.alpha_composite(cp.capa_color(sombra.filter(ImageFilter.GaussianBlur(18)), (0, 0, 0), 0.5))
    img.alpha_composite(p, (px, py))


def panel_facha(w, h, seed=7):
    """Panel de lujo: degradé bordó con foco de luz, destellos dorados y piso brillante."""
    import numpy as np
    rng = np.random.default_rng(seed)
    yy, xx = np.mgrid[0:h, 0:w].astype(float)
    # foco desde arriba al centro
    d = np.sqrt(((xx - w / 2) / (w * 0.62)) ** 2 + ((yy - h * 0.28) / (h * 0.75)) ** 2)
    t = np.clip(d, 0, 1)[..., None]
    claro = np.array([128, 34, 52.])
    oscuro = np.array([28, 4, 9.])
    arr = claro * (1 - t) ** 1.4 + oscuro * (1 - (1 - t) ** 1.4)
    img = Image.fromarray(arr.clip(0, 255).astype("uint8"), "RGB").convert("RGBA")
    # piso brillante
    piso = Image.new("L", (w, h), 0)
    ImageDraw.Draw(piso).ellipse((w * 0.04, h * 0.80, w * 0.96, h * 1.08), fill=120)
    img.alpha_composite(cp.capa_color(piso.filter(ImageFilter.GaussianBlur(30)), (210, 150, 120), 0.35))
    # rayos de luz suaves
    rayos = Image.new("L", (w, h), 0)
    dr = ImageDraw.Draw(rayos)
    for k in (-0.22, 0, 0.22):
        dr.polygon([(w / 2 + k * w * 0.2, -10), (w / 2 + k * w * 1.6 - w * 0.12, h), (w / 2 + k * w * 1.6 + w * 0.12, h)], fill=60)
    img.alpha_composite(cp.capa_color(rayos.filter(ImageFilter.GaussianBlur(40)), (255, 220, 200), 0.18))
    # destellos dorados (bokeh)
    capa = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    dc = ImageDraw.Draw(capa)
    for _ in range(38):
        x, y = rng.uniform(0, w), rng.uniform(0, h * 0.75)
        r = rng.uniform(3, 16)
        a = int(rng.uniform(40, 130))
        dc.ellipse((x - r, y - r, x + r, y + r), fill=(240, 200, 140, a))
    img.alpha_composite(capa.filter(ImageFilter.GaussianBlur(3)))
    for _ in range(60):
        x, y = rng.uniform(0, w), rng.uniform(0, h * 0.8)
        r = rng.uniform(0.8, 2.2)
        dc2 = ImageDraw.Draw(img)
        dc2.ellipse((x - r, y - r, x + r, y + r), fill=(255, 235, 200, int(rng.uniform(120, 230))))
    m = Image.new("L", (w, h), 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, w - 1, h - 1), radius=34, fill=255)
    img.putalpha(m)
    return img


def armar(spec, fotos, formato="post"):
    M = MEDIDAS[formato]
    W, H = M["size"]
    img = Image.new("RGBA", (W, H), BLANCO + (255,))
    d = ImageDraw.Draw(img)
    cx = W / 2

    logo = cp.logo_mascara("texto", M["logo_w"])
    img.alpha_composite(cp.capa_color(logo, cp.BORDO), (int(cx - logo.width / 2), M["logo_y"]))
    y = M["logo_y"] + logo.height + 18
    fc = cp.cursiva(M["cur"])
    cp.txt(d, cx, y, spec.get("linea", "Recién llegados"), fc, cp.MALVA)
    y += cp.alto_linea(fc, 0.95)
    for tam in range(M["tit"], 40, -2):
        ft = poppins("Bold", tam)
        if d.textlength(spec["titulo"].upper(), font=ft) <= W - 90:
            break
    cp.txt(d, cx, y, spec["titulo"].upper(), ft, cp.TINTA)
    y += cp.alto_linea(ft, 0.95) + 30

    pie_y = H - M["pie_y"] - M["pie"] * 2.1
    fb = poppins("SemiBold", M["cta"])
    alto_btn = cp.alto_linea(fb) + M["cta"] * 0.9
    y_btn = pie_y - M["pie"] * 1.3 - alto_btn

    n = len(spec["productos"])
    ancho_col = (W - 60) / n
    fp = cpf.fuente_precio(M["pre"])
    fm = poppins("Medium", M["mar"])
    alto_textos = cp.alto_linea(poppins("Bold", M["nom"]), 0.95) * 2 + cp.alto_linea(fm, 1.3) + cp.alto_linea(fp, 1.0)
    y_prod1 = y_btn - M["cta"] * 1.0 - alto_textos - 20
    facha = spec.get("fondo_facha")
    if facha:
        px0, py0, px1, py1 = 30, int(y) - 10, W - 30, int(y_prod1) + 40
        img.alpha_composite(panel_facha(px1 - px0, py1 - py0), (px0, py0))
        y += 30
    else:
        cp.marca_de_agua(img, (y + y_prod1) / 2)
    d = ImageDraw.Draw(img)

    for i, (datos, foto) in enumerate(zip(spec["productos"], fotos)):
        x = 30 + ancho_col * (i + 0.5)
        prod, _ = cp.cargar_producto(foto)
        pad = 50 if facha else 20
        pegar(img, prod, (x - ancho_col / 2 + pad, y + (10 if facha else 0), x + ancho_col / 2 - pad, y_prod1 - (10 if facha else 0)))
        d = ImageDraw.Draw(img)
        if i and not facha:
            lx = 30 + ancho_col * i
            d.line((lx, y + 40, lx, y_prod1 + alto_textos), fill=LINEA, width=2)
        yy = y_prod1 + (62 if facha else 24)
        for tam in range(M["nom"], 22, -2):
            fn = poppins("Bold", tam)
            ln = cp.envolver(d, datos["nombre"].upper(), fn, ancho_col - 40)
            if len(ln) <= 2:
                break
        for l in ln:
            cp.txt(d, x, yy, l, fn, cp.TINTA)
            yy += cp.alto_linea(fn, 0.95)
        cp.txt(d, x, yy + 2, datos["marca"].upper(), fm, cp.MALVA, esp=M["mar"] * 0.08)
        yy += cp.alto_linea(fm, 1.3) + 4
        if datos.get("precio"):
            cp.txt(d, x, yy, cp.guaranies(datos["precio"]), fp, cp.TINTA)

    cp.boton(img, cx, y_btn, spec.get("cta", "¡Pedí el tuyo!"), M["cta"], cp.BORDO)
    cp.pie(img, pie_y, M["pie"], cp.BORDO)
    return img.convert("RGB")


def main():
    if len(sys.argv) not in (3, 4) or (len(sys.argv) == 4 and sys.argv[3] not in MEDIDAS):
        print(__doc__)
        sys.exit(1)
    formato = sys.argv[3] if len(sys.argv) == 4 else "post"
    with open(sys.argv[1], encoding="utf-8") as fh:
        spec = json.load(fh)
    base = os.path.dirname(os.path.abspath(sys.argv[1]))
    os.makedirs(os.path.dirname(os.path.abspath(sys.argv[2])), exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        fotos = []
        for i, p in enumerate(spec["productos"]):
            s = dict(p)
            if not os.path.isabs(s["imagen"]):
                s["imagen"] = os.path.join(base, s["imagen"])
            sub = os.path.join(tmp, str(i))
            os.makedirs(sub)
            fotos.append(cpf.preparar_foto(s, sub))
        armar(spec, fotos, formato).save(sys.argv[2], "PNG")
    print(sys.argv[2])


if __name__ == "__main__":
    main()

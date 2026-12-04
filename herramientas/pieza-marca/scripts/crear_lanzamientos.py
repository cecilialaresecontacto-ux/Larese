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
  "cta": "¡Pedí el tuyo!"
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
    cp.marca_de_agua(img, (y + y_prod1) / 2)
    d = ImageDraw.Draw(img)

    for i, (datos, foto) in enumerate(zip(spec["productos"], fotos)):
        x = 30 + ancho_col * (i + 0.5)
        prod, _ = cp.cargar_producto(foto)
        pegar(img, prod, (x - ancho_col / 2 + 20, y, x + ancho_col / 2 - 20, y_prod1))
        d = ImageDraw.Draw(img)
        if i:
            lx = 30 + ancho_col * i
            d.line((lx, y + 40, lx, y_prod1 + alto_textos), fill=LINEA, width=2)
        yy = y_prod1 + 24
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

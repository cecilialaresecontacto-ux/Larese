#!/usr/bin/env python3
"""
Anuncio "importado vs dupe" de LARESE STORE (fondo blanco, estilo de marca).

Dos columnas: a la izquierda el perfume importado (etiqueta IMPORTADO) y a la derecha
su dupe (etiqueta DUPE, en bordó) con el precio abajo. Flecha en el medio, botón y pie.

Uso:
    python3 crear_dupe.py spec.json salida.png            # post 1080x1350
    python3 crear_dupe.py spec.json salida.png historia   # historia 1080x1920

Spec (JSON):
{
  "linea": "Si te gusta el importado, probá su dupe",
  "importado": {"nombre": "For Her", "marca": "Narciso Rodriguez", "imagen": "../fotos/narciso-for-her.jpg",
                "precio": 1204000},          # opcional: precio del importado (más chico, en malva)
  "dupe": {"nombre": "Narissa for Her", "marca": "Maison Alhambra", "imagen": "../fotos/narissa-for-her.jpg"},
  "precio": 83200,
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
    "post": dict(size=(1080, 1350), logo_w=190, logo_y=46, cur=48, eti=24, nom=44, mar=22, pre=62, cta=32, pie=22, pie_y=48),
    "historia": dict(size=(1080, 1920), logo_w=230, logo_y=170, cur=56, eti=28, nom=52, mar=26, pre=76, cta=38, pie=28, pie_y=190),
}


def poppins(peso, tam):
    return ImageFont.truetype(os.path.join(cp.FUENTES, f"Poppins-{peso}.ttf"), int(tam))


def pildora(img, cx, y, texto, tam, relleno):
    """Etiqueta tipo píldora: bordó lleno (DUPE) o con borde (IMPORTADO)."""
    d = ImageDraw.Draw(img)
    f = poppins("SemiBold", tam)
    esp = tam * 0.14
    w = sum(d.textlength(c, font=f) + esp for c in texto) - esp
    h = cp.alto_linea(f)
    px, py = tam * 1.0, tam * 0.35
    caja = (cx - w / 2 - px, y, cx + w / 2 + px, y + h + 2 * py)
    if relleno:
        d.rounded_rectangle(caja, radius=(h + 2 * py) / 2, fill=cp.BORDO)
        color = BLANCO
    else:
        d.rounded_rectangle(caja, radius=(h + 2 * py) / 2, outline=cp.MALVA, width=2)
        color = cp.MALVA
    x = cx - w / 2
    for c in texto:
        d.text((x, y + py - tam * 0.05), c, font=f, fill=color)
        x += d.textlength(c, font=f) + esp
    return caja[3]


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


def flecha(img, cx, cy, r):
    d = ImageDraw.Draw(img)
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=cp.BORDO)
    s = r * 0.42
    d.line((cx - s, cy, cx + s * 0.9, cy), fill=BLANCO, width=max(3, int(r * 0.13)))
    d.polygon([(cx + s * 1.05, cy), (cx + s * 0.35, cy - s * 0.6), (cx + s * 0.35, cy + s * 0.6)], fill=BLANCO)


def armar(spec, fotos, formato="post"):
    M = MEDIDAS[formato]
    W, H = M["size"]
    img = Image.new("RGBA", (W, H), BLANCO + (255,))
    d = ImageDraw.Draw(img)
    cx = W / 2

    logo = cp.logo_mascara("texto", M["logo_w"])
    img.alpha_composite(cp.capa_color(logo, cp.BORDO), (int(cx - logo.width / 2), M["logo_y"]))
    y = M["logo_y"] + logo.height + 18
    for tam in range(M["cur"], 24, -2):
        fc = cp.cursiva(tam)
        if d.textlength(spec.get("linea", ""), font=fc) <= W - 100:
            break
    cp.txt(d, cx, y, spec.get("linea", ""), fc, cp.MALVA)
    y += cp.alto_linea(fc, 0.95) + 14

    # abajo: botón y pie
    pie_y = H - M["pie_y"] - M["pie"] * 2.1
    fb = poppins("SemiBold", M["cta"])
    alto_btn = cp.alto_linea(fb) + M["cta"] * 0.9
    y_btn = pie_y - M["pie"] * 1.3 - alto_btn

    # columnas
    col = [W * 0.26, W * 0.74]
    ancho_col = W * 0.40
    fn = poppins("Bold", M["nom"])
    fm = poppins("Medium", M["mar"])
    fp = cpf.fuente_precio(M["pre"])
    alto_textos = cp.alto_linea(fn, 1.0) * 2 + cp.alto_linea(fm, 1.3) + cp.alto_linea(fp, 1.0)
    y_eti = y
    y_prod0 = y_eti + cp.alto_linea(poppins("SemiBold", M["eti"])) + M["eti"] * 1.6
    y_prod1 = y_btn - M["cta"] * 0.8 - alto_textos - 20

    lados = [("IMPORTADO", False, spec["importado"], fotos[0]), ("DUPE", True, spec["dupe"], fotos[1])]
    cp.marca_de_agua(img, (y_prod0 + y_prod1) / 2)
    d = ImageDraw.Draw(img)
    d.line((cx, y_eti, cx, y_prod1 + alto_textos), fill=LINEA, width=2)

    for (eti, lleno, datos, foto), x in zip(lados, col):
        pildora(img, x, y_eti, eti, M["eti"], lleno)
        prod, _ = cp.cargar_producto(foto)
        pegar(img, prod, (x - ancho_col / 2, y_prod0, x + ancho_col / 2, y_prod1))
        d = ImageDraw.Draw(img)
        yy = y_prod1 + 24
        for tam in range(M["nom"], 24, -2):
            fn2 = poppins("Bold", tam)
            ln = cp.envolver(d, datos["nombre"].upper(), fn2, ancho_col - 10)
            if len(ln) <= 2:
                break
        for l in ln:
            cp.txt(d, x, yy, l, fn2, cp.TINTA)
            yy += cp.alto_linea(fn2, 0.95)
        cp.txt(d, x, yy + 2, datos["marca"].upper(), fm, cp.MALVA, esp=M["mar"] * 0.08)
        yy += cp.alto_linea(fm, 1.3) + 4
        if lleno and spec.get("precio"):
            cp.txt(d, x, yy, cp.guaranies(spec["precio"]), fp, cp.TINTA)
        elif not lleno and datos.get("precio"):
            # precio del importado: más chico y en malva, para que el del dupe resalte
            fpi = cpf.fuente_precio(M["pre"] * 0.78)
            cp.txt(d, x, yy + M["pre"] * 0.12, cp.guaranies(datos["precio"]), fpi, cp.MALVA)

    flecha(img, cx, (y_prod0 + y_prod1) / 2, W * 0.042)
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
        for i, k in enumerate(("importado", "dupe")):
            s = dict(spec[k])
            if not os.path.isabs(s["imagen"]):
                s["imagen"] = os.path.join(base, s["imagen"])
            sub = os.path.join(tmp, str(i))
            os.makedirs(sub)
            fotos.append(cpf.preparar_foto(s, sub))
        armar(spec, fotos, formato).save(sys.argv[2], "PNG")
    print(sys.argv[2])


if __name__ == "__main__":
    main()

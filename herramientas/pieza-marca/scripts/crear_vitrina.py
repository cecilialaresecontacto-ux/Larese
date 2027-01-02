#!/usr/bin/env python3
"""
Pieza "vitrina" de un perfume de LARESE STORE (fondo blanco):

  logo larese arriba, la marca en letra serif, el nombre del perfume en Poppins
  negrita, un panel grande con una foto de sus notas (los ingredientes) de fondo
  y la foto real del perfume encima, y abajo el precio en Poppins semi gruesa y el pie.

Uso:
    python3 crear_vitrina.py spec.json salida.png            # post 1080x1350
    python3 crear_vitrina.py spec.json salida.png historia   # historia 1080x1920

Usa el mismo spec que crear_perfume.py, más:
  "fondo_notas": "../fondos-notas/khamrah-lattafa.png"   # foto de los ingredientes (sin el perfume)
"""
import json
import os
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import crear_perfume as cpf  # noqa: E402
import crear_pieza as cp  # noqa: E402
from crear_pieza import Image, ImageDraw, ImageFilter, ImageFont, ImageOps  # noqa: E402

BLANCO = (255, 255, 255)
MEDIDAS = {
    "post": dict(size=(1080, 1350), logo_w=190, logo_y=46, marca=40, tit=74, det=24, pre=64, pie=22, pie_y=48),
    "historia": dict(size=(1080, 1920), logo_w=230, logo_y=170, marca=48, tit=88, det=28, pre=80, pie=28, pie_y=190),
}


def fuente_serif(tam):
    f = ImageFont.truetype(os.path.join(cp.FUENTES, "PlayfairDisplay.ttf"), int(tam))
    try:
        f.set_variation_by_axes([500])
    except Exception:
        pass
    return f


def texto_espaciado(d, cx, y, texto, f, color, esp):
    w = sum(d.textlength(c, font=f) + esp for c in texto) - esp
    x = cx - w / 2
    for c in texto:
        d.text((x, y), c, font=f, fill=color)
        x += d.textlength(c, font=f) + esp


def ancho_espaciado(d, texto, f, esp):
    return sum(d.textlength(c, font=f) + esp for c in texto) - esp


def panel_notas(ruta_fondo, prod, caja):
    """Foto de las notas recortada al panel, con el perfume real encima y su sombra."""
    x0, y0, x1, y1 = (int(v) for v in caja)
    w, h = x1 - x0, y1 - y0
    fondo = ImageOps.fit(ImageOps.exif_transpose(Image.open(ruta_fondo)).convert("RGB"), (w, h),
                         Image.LANCZOS, centering=(0.5, 0.5)).convert("RGBA")
    # producto lo más grande posible dentro del centro del panel
    mw, mh = w * 0.62, h * 0.78
    esc = min(mw / prod.width, mh / prod.height)
    p = prod.resize((max(1, int(prod.width * esc)), max(1, int(prod.height * esc))), Image.LANCZOS)
    p = cp.nitido(p, esc)
    px = int((w - p.width) / 2)
    py = int(h * 0.56 - p.height / 2)
    # sombra de contacto debajo
    sombra = Image.new("L", (w, h), 0)
    sw = p.width * 0.85
    ImageDraw.Draw(sombra).ellipse((px + (p.width - sw) / 2, py + p.height - 22,
                                    px + (p.width + sw) / 2, py + p.height + 30), fill=210)
    sombra = sombra.filter(ImageFilter.GaussianBlur(24))
    fondo.alpha_composite(cp.capa_color(sombra, (0, 0, 0), 0.75))
    # sombra suave alrededor del producto, para que se despegue del fondo
    halo = Image.new("L", (w, h), 0)
    halo.paste(p.getchannel("A"), (px, py))
    halo = halo.filter(ImageFilter.GaussianBlur(18))
    fondo.alpha_composite(cp.capa_color(halo, (0, 0, 0), 0.45))
    fondo.alpha_composite(p, (px, py))
    # esquinas redondeadas
    m = Image.new("L", (w, h), 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, w, h), radius=28, fill=255)
    fondo.putalpha(m)
    return fondo


def armar(spec, foto, formato="post"):
    M = MEDIDAS[formato]
    W, H = M["size"]
    img = Image.new("RGBA", (W, H), BLANCO + (255,))
    d = ImageDraw.Draw(img)
    cx = W / 2

    logo = cp.logo_mascara("texto", M["logo_w"])
    img.alpha_composite(cp.capa_color(logo, cp.BORDO), (int(cx - logo.width / 2), M["logo_y"]))
    y = M["logo_y"] + logo.height + 26

    # marca en serif, mayúsculas espaciadas
    marca = spec.get("marca", "").upper()
    for tam in range(M["marca"], 20, -2):
        fm = fuente_serif(tam)
        esp = tam * 0.14
        if ancho_espaciado(d, marca, fm, esp) <= W - 120:
            break
    texto_espaciado(d, cx, y, marca, fm, cp.TINTA, esp)
    y += cp.alto_linea(fm, 1.05)

    # nombre del perfume en Poppins negrita
    ft, lt, _ = cp.ajustar(d, spec["titulo"].upper(), M["tit"], 44, W - 110, 2, b"Medium", 0.0)
    ft = ImageFont.truetype(os.path.join(cp.FUENTES, "Poppins-Bold.ttf"), ft.size)
    for tam in range(M["tit"], 40, -2):
        ft = ImageFont.truetype(os.path.join(cp.FUENTES, "Poppins-Bold.ttf"), tam)
        lt = cp.envolver(d, spec["titulo"].upper(), ft, W - 110)
        if len(lt) <= 2:
            break
    for l in lt:
        cp.txt(d, cx, y, l, ft, cp.TINTA)
        y += cp.alto_linea(ft, 0.88)

    # detalle (tipo y tamaño) chico, en malva
    det = " · ".join(p for p in (spec.get("tipo"), spec.get("para")) if p)
    if det:
        fd = cp.fuente(M["det"], b"Medium")
        cp.txt(d, cx, y + 4, det.upper(), fd, cp.MALVA, esp=M["det"] * 0.05)
        y += cp.alto_linea(fd, 1.2) + 4
    top = y + 18

    # abajo: precio y pie
    pie_y = H - M["pie_y"] - M["pie"] * 2.1
    fp = cpf.fuente_precio(M["pre"])
    alto_p = cp.alto_linea(fp, 1.0) if spec.get("precio") else 0
    y_precio = pie_y - M["pie"] * 1.4 - alto_p
    bottom = y_precio - 22

    prod, _ = cp.cargar_producto(foto)
    panel = panel_notas(spec["fondo_notas"], prod, (44, top, W - 44, bottom))
    img.alpha_composite(panel, (44, int(top)))

    d = ImageDraw.Draw(img)
    if spec.get("precio"):
        cp.txt(d, cx, y_precio, cp.guaranies(spec["precio"]), fp, cp.TINTA)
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
    for k in ("imagen", "fondo_notas"):
        if spec.get(k) and not os.path.isabs(spec[k]):
            spec[k] = os.path.join(base, spec[k])
    os.makedirs(os.path.dirname(os.path.abspath(sys.argv[2])), exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        foto = cpf.preparar_foto(spec, tmp)
        armar(spec, foto, formato).save(sys.argv[2], "PNG")
    print(sys.argv[2])


if __name__ == "__main__":
    main()

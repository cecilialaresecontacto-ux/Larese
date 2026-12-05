#!/usr/bin/env python3
"""
Pieza doble de LARESE STORE: dos perfumes juntos (por ejemplo uno importado y otro árabe),
fondo blanco y tipografía de la marca. Usa el armado de crear_pieza.py y reemplaza la foto
por los dos frascos, cada uno con su píldora granate y su nombre abajo.

Uso:
    python3 herramientas/pieza-duo/crear_duo.py spec.json salida.png

Spec: el mismo de crear_pieza.py (etiqueta, titulo, subtitulo, notas, precio, cta, formato)
más "frascos": [{"foto", "tipo", "nombre", "detalle", "escala"}, ...] y "tam_nombre".
Ejemplo: duo-angelique-beyond/post-273400.json
"""
import json
import os
import sys

from PIL import Image, ImageDraw, ImageFilter

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(AQUI, "..", "pieza-fondo-blanco", "scripts"))
import crear_pieza as cp  # noqa: E402


def frascos(spec, tam_txt, base_dir):
    """Los frascos lado a lado con la píldora granate y el nombre abajo (PNG transparente)."""
    items = []
    for f in spec["frascos"]:
        p, _ = cp.cargar_producto(os.path.join(base_dir, f["foto"]))
        alto = int(900 * f.get("escala", 1.0))
        p = p.resize((int(p.width * alto / p.height), alto), Image.LANCZOS)
        items.append((p, f))
    sep = int(tam_txt * 3.2)
    col = max(max(p.width for p, _ in items), int(tam_txt * 13))
    W = col * len(items) + sep * (len(items) - 1)
    base = 900
    fp = cp.fuente(tam_txt * 0.9, b"SemiBold")
    fn = cp.fuente(tam_txt, b"Bold")
    fm = cp.fuente(tam_txt * 0.8, b"Medium")
    H = int(base + tam_txt * 7.4)
    img = Image.new("RGBA", (W, H), (255, 255, 255, 0))
    d = ImageDraw.Draw(img)
    for i, (p, f) in enumerate(items):
        cx = i * (col + sep) + col / 2
        # sombra en el piso de cada frasco
        s = Image.new("L", img.size, 0)
        sw = p.width * 0.8
        ImageDraw.Draw(s).ellipse((cx - sw / 2, base - 22, cx + sw / 2, base + 22), fill=150)
        img.alpha_composite(cp.capa_color(s.filter(ImageFilter.GaussianBlur(20)), (0, 0, 0), 0.5))
        img.alpha_composite(p, (int(cx - p.width / 2), base - p.height))
        # píldora granate: IMPORTADO / ÁRABE
        y = base + tam_txt * 1.5
        t = f["tipo"].upper()
        esp = fp.size * 0.16
        w = cp.ancho_txt(d, t, fp, esp)
        h = cp.alto_linea(fp)
        px, py = fp.size * 1.1, fp.size * 0.45
        d.rounded_rectangle((cx - w / 2 - px, y, cx + w / 2 + px, y + h + 2 * py), radius=(h + 2 * py) / 2,
                            fill=cp.GRANATE)
        cp.txt(d, cx, y + py - fp.size * 0.08, t, fp, (255, 255, 255), esp=esp)
        y += h + 2 * py + tam_txt * 0.55
        cp.txt(d, cx, y, f["nombre"].upper(), fn, cp.TEXTO, esp=fn.size * 0.02)
        y += cp.alto_linea(fn, 1.05)
        if f.get("detalle"):
            cp.txt(d, cx, y, f["detalle"].upper(), fm, cp.GRIS, esp=fm.size * 0.06)
    return img.crop(img.getbbox())


def pegar_sin_sombra(img, prod, recortado, caja):
    x0, y0, x1, y1 = (int(v) for v in caja)
    esc = min((x1 - x0) / prod.width, (y1 - y0) / prod.height)
    p = prod.resize((int(prod.width * esc), int(prod.height * esc)), Image.LANCZOS)
    px, py = int(x0 + (x1 - x0 - p.width) / 2), int(y0 + (y1 - y0 - p.height) / 2)
    img.alpha_composite(p, (px, py))
    return (px, py, px + p.width, py + p.height)


def main():
    if len(sys.argv) != 3:
        print(__doc__)
        sys.exit(1)
    with open(sys.argv[1], encoding="utf-8") as fh:
        spec = json.load(fh)
    base_dir = os.path.dirname(os.path.abspath(sys.argv[1]))
    tmp = os.path.join(base_dir, f".frascos-{spec['formato']}.png")
    frascos(spec, spec.get("tam_nombre", 40), base_dir).save(tmp)
    spec["imagen"] = tmp
    cp.pegar_producto = pegar_sin_sombra
    cp.MEDIDAS[spec["formato"]]["lineas"] = 1  # título en un solo renglón, más lugar para los frascos
    cp.armar(spec).save(sys.argv[2], "PNG")
    os.remove(tmp)
    print(sys.argv[2])


if __name__ == "__main__":
    main()

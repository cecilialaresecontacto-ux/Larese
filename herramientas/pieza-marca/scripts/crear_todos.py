#!/usr/bin/env python3
"""
Genera TODOS los diseños guardados de un perfume, en post y en historia, para que la
dueña elija. Usa el mismo spec que crear_perfume.py.

Uso:
    python3 crear_todos.py piezas/specs/<perfume>.json piezas/disenos/<perfume>/

Salida (cada uno en post y -historia):
  1-color.png            estilo color: fondo del color del producto, texto blanco (skill larese-anuncios)
  2-notas-al-lado.png    fondo blanco, producto con las notas al lado, precio y botón
  3-carrusel-portada.png + 3-carrusel-notas.png   carrusel de 2 fotos (estilo Miss Dior)
  4-clasico-notas.png    fondo blanco clásico, marca en serif, notas a la derecha
  5-vitrina.png          producto sobre foto de sus ingredientes (solo si el spec tiene "fondo_notas")
  todos.png              hoja con todos juntos, para elegir de un vistazo

En el spec, "etiqueta" (opcional) es la línea chica del estilo color; por defecto "Nuevo lanzamiento".
"""
import json
import os
import shutil
import subprocess
import sys
import tempfile

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.normpath(os.path.join(AQUI, "..", "..", ".."))
sys.path.insert(0, AQUI)
import crear_perfume as cpf  # noqa: E402
from PIL import Image, ImageDraw  # noqa: E402

COLOR = os.path.join(RAIZ, "herramientas", "pieza-color", "scripts", "crear_pieza.py")
CLASICO = os.path.join(RAIZ, "herramientas", "pieza-fondo-blanco", "scripts", "crear_notas.py")
VITRINA = os.path.join(AQUI, "crear_vitrina.py")
PERFUME = os.path.join(AQUI, "crear_perfume.py")


def correr(*args):
    subprocess.run([sys.executable, *args], check=True, stdout=subprocess.DEVNULL)


def main():
    if len(sys.argv) != 3:
        print(__doc__)
        sys.exit(1)
    ruta_spec = os.path.abspath(sys.argv[1])
    base = os.path.dirname(ruta_spec)
    spec = json.load(open(ruta_spec, encoding="utf-8"))
    for k in ("imagen", "fondo_notas"):
        if spec.get(k) and not os.path.isabs(spec[k]):
            spec[k] = os.path.normpath(os.path.join(base, spec[k]))
    sal = os.path.abspath(sys.argv[2])
    os.makedirs(sal, exist_ok=True)
    hechos = []

    with tempfile.TemporaryDirectory() as tmp:
        foto = cpf.preparar_foto(spec, tmp)
        spec_abs = os.path.join(tmp, "spec.json")
        json.dump(spec, open(spec_abs, "w", encoding="utf-8"), ensure_ascii=False)

        for formato, suf in (("post", ""), ("historia", "-historia")):
            # 1. estilo color (skill larese-anuncios)
            sc = {
                "formato": formato,
                "etiqueta": spec.get("etiqueta", "Nuevo lanzamiento"),
                "titulo": spec["titulo"],
                "subtitulo": f'{spec.get("marca", "")} · Original',
                "precio": spec.get("precio"),
                "imagen": foto,
                "categoria": "perfume",
                "cta": "¡Pedí el tuyo!",
            }
            if spec.get("color"):
                sc["color"] = spec["color"]
            ruta_sc = os.path.join(tmp, f"color{suf}.json")
            json.dump(sc, open(ruta_sc, "w", encoding="utf-8"), ensure_ascii=False)
            correr(COLOR, ruta_sc, os.path.join(sal, f"1-color{suf}.png"))

            # 2 y 3. estilo marca: notas al lado + carrusel
            carpeta = os.path.join(tmp, "marca")
            args = [PERFUME, spec_abs, carpeta] + ([] if formato == "post" else ["historia"])
            correr(*args)
            shutil.copy(os.path.join(carpeta, f"pieza-completa{suf}.png"), os.path.join(sal, f"2-notas-al-lado{suf}.png"))
            shutil.copy(os.path.join(carpeta, f"1-portada{suf}.png"), os.path.join(sal, f"3-carrusel-portada{suf}.png"))
            shutil.copy(os.path.join(carpeta, f"2-notas{suf}.png"), os.path.join(sal, f"3-carrusel-notas{suf}.png"))

            # 4. clásico fondo blanco (solo post: es el formato que tiene)
            if formato == "post":
                scl = {k: spec[k] for k in ("titulo", "marca", "imagen", "precio", "notas", "recorte", "blanquear_fondo") if k in spec}
                scl["detalle"] = spec.get("tipo", "")
                ruta_cl = os.path.join(tmp, "clasico.json")
                json.dump(scl, open(ruta_cl, "w", encoding="utf-8"), ensure_ascii=False)
                correr(CLASICO, ruta_cl, os.path.join(sal, "4-clasico-notas.png"))

            # 5. vitrina (si hay foto de ingredientes)
            if spec.get("fondo_notas"):
                args = [VITRINA, spec_abs, os.path.join(sal, f"5-vitrina{suf}.png")] + ([] if formato == "post" else ["historia"])
                correr(*args)

    # hoja de contacto con todos los diseños
    archivos = sorted(f for f in os.listdir(sal) if f.endswith(".png") and f != "todos.png")
    th = []
    for f in archivos:
        im = Image.open(os.path.join(sal, f)).convert("RGB")
        im.thumbnail((300, 534))
        th.append((f, im))
    cols = 4
    filas = (len(th) + cols - 1) // cols
    hoja = Image.new("RGB", (cols * 320, filas * 580), "white")
    d = ImageDraw.Draw(hoja)
    for i, (f, im) in enumerate(th):
        x, y = (i % cols) * 320 + 10, (i // cols) * 580 + 10
        hoja.paste(im, (x, y))
        d.text((x, y + 540), f.replace(".png", ""), fill=(60, 30, 30))
    hoja.save(os.path.join(sal, "todos.png"))
    for f in archivos:
        print(os.path.join(sal, f))


if __name__ == "__main__":
    main()

"""Segundo carrusel de opiniones, mismo estilo bordo que carrusel-clientes:
26 capturas en dos carruseles de 13 (portada + 13 + cierre = 15 láminas cada uno)
y una historia por opinión.
Uso: python3 carrusel-clientes-2/armar.py
"""
import glob
import os
import shutil
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(AQUI, "..", "carrusel-clientes"))
import armar as A  # noqa: E402

PORTADA = os.path.join(AQUI, "..", "portada-clientes", "portada-deslizar-post.png")


def main():
    capturas = sorted(glob.glob(os.path.join(AQUI, "capturas", "*.jpg")))
    partes = [capturas[:13], capturas[13:]]
    for k, grupo in enumerate(partes, start=1):
        salida = os.path.join(AQUI, f"carrusel-{k}")
        os.makedirs(salida, exist_ok=True)
        total = len(grupo) + 2
        shutil.copy(PORTADA, os.path.join(salida, "01-portada.png"))
        for i, ruta in enumerate(grupo, start=2):
            A.lamina_captura(ruta, i, total).convert("RGB").save(os.path.join(salida, f"{i:02d}.png"))
        A.lamina_cierre().convert("RGB").save(os.path.join(salida, f"{total:02d}-cierre.png"))
        print(total, "láminas en", salida)
    A.usar_formato("historia")
    salida_h = os.path.join(AQUI, "historias")
    os.makedirs(salida_h, exist_ok=True)
    for i, ruta in enumerate(capturas, start=1):
        A.lamina_captura(ruta, i, 0).convert("RGB").save(os.path.join(salida_h, f"historia-{i:02d}.png"))
    A.usar_formato("post")
    print(len(capturas), "historias")


if __name__ == "__main__":
    main()

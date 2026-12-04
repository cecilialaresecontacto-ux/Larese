#!/usr/bin/env python3
"""Historia 1080x1920 de la entrega de kits (Cruz Roja · Filial Nueva Italia) a partir del post.

Se reacomodan los bloques del post (encabezado, títulos, ilustración, tarjetas y pie) con más aire,
dejando libres arriba y abajo las zonas que tapa Instagram. La ilustración se agranda apenas (sin cortarse en los bordes).
"""
import os

from PIL import Image

AQUI = os.path.dirname(os.path.abspath(__file__))
post = Image.open(os.path.join(AQUI, "cruz-roja-kits-post.png")).convert("RGB")
W, H = 1080, 1920
img = Image.new("RGB", (W, H), (255, 255, 255))

# (y0, y1 en el post, escala)
bloques = [(50, 170, 1.0),      # logo Cruz Roja + 107 años
           (210, 556, 1.0),     # capacitación · título · texto
           (570, 911, 1.06),    # ilustración
           (937, 1148, 1.0),    # día / hora / lugar
           (1195, 1303, 1.0)]   # ¡Te esperamos! · auspicia larese
piezas = []
for y0, y1, k in bloques:
    p = post.crop((0, y0, W, y1))
    if k != 1:
        p = p.resize((int(W * k), int((y1 - y0) * k)), Image.LANCZOS)
        x = (p.width - W) // 2
        p = p.crop((x, 0, x + W, p.height))
    piezas.append(p)

TOP, BOT = 190, 1680              # zona segura
libre = (BOT - TOP) - sum(p.height for p in piezas)
gap = libre // (len(piezas) - 1)
y = TOP
for p in piezas:
    img.paste(p, (0, y))
    y += p.height + gap
img.save(os.path.join(AQUI, "cruz-roja-kits-historia.png"))
print(gap)

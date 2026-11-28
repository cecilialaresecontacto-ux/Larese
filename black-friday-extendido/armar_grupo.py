# Arma una foto grupal de productos (fondo blanco) para las piezas de Black Friday extendido.
import numpy as np
from PIL import Image
def recorte(p, x0=0.0, x1=1.0):
    im = Image.open(p).convert("RGB"); w, h = im.size
    im = im.crop((int(w*x0), 0, int(w*x1), h))
    a = np.asarray(im).astype(int); m = (a.min(axis=2) < 235)
    ys, xs = np.where(m); return im.crop((xs.min(), ys.min(), xs.max()+1, ys.max()+1))
# (archivo, recorte horizontal, alto relativo)
items = [("lanzamientos/y-edp.jpg", 0, 1, 0.90),
         ("historias-dulces/scandal.png", 308/540, 1, 0.72),
         ("lanzamientos/ysl-libre-berry-crush-hd.png", 0, 1020/2200, 1.0),
         ("historias-dulces/lavie.jpg", 0, 260/540, 0.76)]
H = 900; gap = -10; ims = []
for p, a, b, k in items:
    im = recorte(p, a, b); s = H*k/im.height
    ims.append(im.resize((int(im.width*s), int(H*k)), Image.LANCZOS))
W = sum(i.width for i in ims) + gap*(len(ims)-1) + 80
lienzo = Image.new("RGB", (W, H+80), "white"); x = 40
for i in ims:
    lienzo.paste(i, (x, 40 + H - i.height)); x += i.width + gap
lienzo.save("black-friday-extendido/grupo.jpg", quality=95); print(lienzo.size)

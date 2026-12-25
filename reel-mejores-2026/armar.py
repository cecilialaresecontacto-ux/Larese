"""Reel "Las mejores fragancias del 2026": cuenta regresiva del 5 al 1 en el estilo bordo de la tienda.

    python3 reel-mejores-2026/armar.py            # arma reel-mejores-2026.mp4
    python3 reel-mejores-2026/armar.py --muestra  # solo cuadros de muestra (para revisar)
"""
import os, sys, math, random, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.dirname(AQUI)
sys.path.insert(0, os.path.join(RAIZ, "herramientas", "pieza-fondo-blanco", "scripts"))
sys.path.insert(0, os.path.join(RAIZ, "herramientas", "pieza-granate"))
import crear_pieza as cp
import crear_granate as g

W, H, FPS = 1080, 1920, 30
CREMA, ROSADO, DORADO = g.CREMA, g.ROSADO, (226, 190, 120)

# Del 5 al 1: (recorte, marca · para quién, nombre, detalle, notas, precio, acordes)
TOP = [
    ("club-de-nuit-intense-bordo/notas-recorte.png", "Armaf · Para él", "Club de Nuit", "Intense Man · EDT 105 ml",
     "Ananá · Limón · Abedul · Vainilla", 209000, "club-de-nuit-intense-bordo/post.json"),
    ("capri-in-love-homme-bordo/notas-recorte.png", "Dolce & Gabbana · Para él", "Capri in Love", "Light Blue Pour Homme · EDP 100 ml",
     "Pimienta negra · Higo · Pachulí", 534400, "capri-in-love-homme-bordo/post.json"),
    ("very-irresistible-bordo/notas-recorte.png", "Givenchy · Para ella", "Very Irrésistible", "Eau de Toilette · 75 ml",
     "Rosa · Peonía · Anís estrellado", 549000, "very-irresistible-bordo/post.json"),
    ("reel-mejores-2026/gg-blush-elixir.png", "Carolina Herrera · Para ella", "Good Girl Blush", "Elixir · Eau de Parfum",
     "Rosa · Vainilla · Pachulí", 594000, "good-girl-blush-elixir-tester-bordo/post.json"),
    ("prada-paradoxe-bordo/notas-recorte.png", "Prada · Para ella", "Paradoxe", "Eau de Parfum · 90 ml",
     "Pera · Azahar · Vainilla", 830000, "prada-paradoxe-bordo/post.json"),
]
T_INTRO, T_ITEM, T_OUTRO = 3.4, 5.4, 4.0


def ease(t):  # 0..1 suave
    t = max(0.0, min(1.0, t))
    return 1 - (1 - t) ** 3


def tramo(t, a, b):
    return ease((t - a) / (b - a))


def con_alpha(capa, a):
    if a >= 1:
        return capa
    c = capa.copy()
    c.putalpha(c.split()[3].point(lambda v: int(v * a)))
    return c


def texto_capa(texto, f, color, esp=0):
    d0 = ImageDraw.Draw(Image.new("RGBA", (10, 10)))
    w = int(cp.ancho_txt(d0, texto, f, esp) + 40)
    h = int(cp.alto_linea(f, 1.3) + 40)
    c = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    cp.txt(ImageDraw.Draw(c), w / 2, 20, texto, f, color, esp=esp)
    return c


def pegar(img, capa, cx, y, a=1.0, esc=1.0):
    if a <= 0.01:
        return
    if esc != 1.0:
        capa = capa.resize((max(1, int(capa.width * esc)), max(1, int(capa.height * esc))), Image.BICUBIC)
    img.alpha_composite(con_alpha(capa, a), (int(cx - capa.width / 2), int(y)))


# ---------- capas fijas ----------
FONDO = g.fondo_granate(W, H)
LOGO = cp.capa_color(cp.logo_mascara("texto", 300), CREMA)
random.seed(5)
CHISPAS = [(random.uniform(0, W), random.uniform(0, H), random.uniform(2, 5.5), random.uniform(18, 45), random.uniform(0, 6.3))
           for _ in range(46)]


def chispas(img, t):
    capa = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(capa)
    for x, y, r, vel, fase in CHISPAS:
        yy = (y - vel * t) % H
        a = 0.35 + 0.65 * (0.5 + 0.5 * math.sin(t * 2.4 + fase))
        d.ellipse((x - r, yy - r, x + r, yy + r), fill=DORADO + (int(170 * a),))
    img.alpha_composite(capa.filter(ImageFilter.GaussianBlur(1.6)))
    img.alpha_composite(capa)


def numero_capa(n, tam):
    return texto_capa(str(n), g.cinzel(tam, "Bold"), CREMA)


def barras_capa(acordes, ancho=800, alto=270, prog=1.0):
    c = Image.new("RGBA", (ancho, alto), (0, 0, 0, 0))
    ac = [[a[0], a[1], a[2] * prog] for a in acordes]
    if prog > 0.02:
        g.acordes_barras(c, (0, 0, ancho, alto), ac, 36)
    return c


def preparar_item(i, dato):
    ruta, linea, nombre, detalle, notas, precio, spec = dato
    import json
    acordes = json.load(open(os.path.join(RAIZ, spec)))["slides"][0]["acordes"]
    prod = Image.open(os.path.join(RAIZ, ruta)).convert("RGBA")
    caja_w, caja_h = 860, 615
    e = min(caja_w / prod.width, caja_h / prod.height)
    prod = prod.resize((int(prod.width * e), int(prod.height * e)), Image.LANCZOS)
    sombra = g.sombra_suave(prod)
    ft = g.cinzel(104)
    d0 = ImageDraw.Draw(Image.new("RGBA", (10, 10)))
    if cp.ancho_txt(d0, nombre.upper(), ft, 2) > W - 120:
        ft = g.cinzel(104 * (W - 120) / cp.ancho_txt(d0, nombre.upper(), ft, 2))
    return dict(
        n=5 - i, prod=sombra,
        linea=texto_capa(linea.upper(), cp.fuente(30, "Medium"), ROSADO, 11),
        nombre=texto_capa(nombre.upper(), ft, CREMA, ft.size * 0.02),
        detalle=texto_capa(detalle.upper(), cp.fuente(28, "Medium"), CREMA, 9),
        notas=texto_capa(notas, cp.fuente(64, "Cursiva"), ROSADO),
        precio=texto_capa(cp.guaranies(precio), cp.fuente(96, "Bold"), CREMA),
        acordes=acordes,
        num_grande=numero_capa(5 - i, 620),
        num_chico=texto_capa(f"NÚMERO {5 - i}", cp.fuente(34, "SemiBold"), DORADO, 14),
    )


def cuadro_item(it, t):
    img = FONDO.copy()
    chispas(img, t + it["n"] * 3)
    pegar(img, LOGO, W / 2, 150, 1.0)
    # número gigante: entra grande y queda de fondo
    a_num = tramo(t, 0, 0.45)
    esc = 1.35 - 0.35 * tramo(t, 0, 0.6)
    a_fondo = 1 - 0.82 * tramo(t, 0.9, 1.5)
    pegar(img, it["num_grande"], W / 2, 860 - it["num_grande"].height * esc / 2, a_num * a_fondo, esc)
    pegar(img, it["num_chico"], W / 2, 250, tramo(t, 0.1, 0.5))
    # nombre arriba
    a_t = tramo(t, 0.9, 1.4)
    pegar(img, it["linea"], W / 2, 320 - 20 * (1 - a_t), a_t)
    pegar(img, it["nombre"], W / 2, 368 - 20 * (1 - a_t), a_t)
    pegar(img, it["detalle"], W / 2, 512, tramo(t, 1.1, 1.6))
    # frasco con sus notas: sube y crece
    a_p = tramo(t, 0.6, 1.4)
    esc_p = 0.86 + 0.14 * a_p + 0.015 * math.sin(t * 1.6)
    p = it["prod"]
    y_p = 1225 - p.height * esc_p + 120 * (1 - a_p)
    pegar(img, p, W / 2, y_p, a_p, esc_p)
    # notas en cursiva, precio y acordes
    a_n = tramo(t, 1.7, 2.2)
    pegar(img, it["notas"], W / 2, 1222 + 14 * (1 - a_n), a_n)
    a_pr = tramo(t, 2.4, 2.8)
    pegar(img, it["precio"], W / 2, 1318, a_pr, 0.85 + 0.15 * a_pr)
    prog = tramo(t, 2.7, 3.7)
    if prog > 0:
        pegar(img, barras_capa(it["acordes"], prog=prog), W / 2, 1470, min(1, prog * 3))
    # transición: destello al entrar
    if t < 0.18:
        img.alpha_composite(Image.new("RGBA", (W, H), (255, 240, 225, int(200 * (1 - t / 0.18)))))
    return img


def preparar_intro():
    return dict(
        titulo1=texto_capa("LAS MEJORES", g.cinzel(110), CREMA, 3),
        titulo2=texto_capa("FRAGANCIAS", g.cinzel(132, "Bold"), CREMA, 3),
        titulo3=texto_capa("DEL 2026", g.cinzel(110), CREMA, 3),
        cursiva=texto_capa("Top 5 de Larese Store", cp.fuente(76, "Cursiva"), ROSADO),
        sub=texto_capa("¿CUÁL ES TU FAVORITO?", cp.fuente(32, "Medium"), CREMA, 11),
    )


def cuadro_intro(it, t):
    img = FONDO.copy()
    chispas(img, t)
    pegar(img, LOGO, W / 2, 300, tramo(t, 0, 0.5))
    pegar(img, it["cursiva"], W / 2, 520, tramo(t, 0.3, 0.8))
    for k, (cap, y) in enumerate([(it["titulo1"], 680), (it["titulo2"], 830), (it["titulo3"], 1010)]):
        a = tramo(t, 0.5 + 0.25 * k, 1.0 + 0.25 * k)
        pegar(img, cap, W / 2, y + 40 * (1 - a), a)
    # los 5 frascos en fila, apareciendo de a uno
    xs = [W * (k + 0.5) / 5 for k in range(5)]
    for k, prod in enumerate(MINIS):
        a = tramo(t, 1.4 + 0.15 * k, 1.9 + 0.15 * k)
        pegar(img, prod, xs[k], 1520 - prod.height + 60 * (1 - a), a)
    pegar(img, it["sub"], W / 2, 1585, tramo(t, 2.3, 2.8))
    return img


def preparar_outro():
    return dict(
        t1=texto_capa("¿CUÁL ES", g.cinzel(116), CREMA, 3),
        t2=texto_capa("TU FAVORITO?", g.cinzel(116, "Bold"), CREMA, 3),
        cursiva=texto_capa("Contanos en los comentarios", cp.fuente(70, "Cursiva"), ROSADO),
    )


def cuadro_outro(it, t):
    img = FONDO.copy()
    chispas(img, t + 40)
    if t < 0.18:
        img.alpha_composite(Image.new("RGBA", (W, H), (255, 240, 225, int(200 * (1 - t / 0.18)))))
    pegar(img, LOGO, W / 2, 230, 1.0)
    pegar(img, it["t1"], W / 2, 400, tramo(t, 0.1, 0.6))
    pegar(img, it["t2"], W / 2, 545, tramo(t, 0.3, 0.8))
    pegar(img, it["cursiva"], W / 2, 720, tramo(t, 0.6, 1.1))
    xs = [W * (k + 0.5) / 5 for k in range(5)]
    for k, prod in enumerate(MINIS):
        a = tramo(t, 0.8 + 0.12 * k, 1.3 + 0.12 * k)
        pegar(img, prod, xs[k], 1200 - prod.height + 50 * (1 - a), a)
    a = tramo(t, 1.6, 2.1)
    if a > 0:
        capa = Image.new("RGBA", (W, 260), (0, 0, 0, 0))
        g.boton_blanco(capa, W / 2, 10, "Pedí el tuyo por WhatsApp", 44)
        g.pie(capa, 150, 34)
        pegar(img, capa, W / 2, 1290, a)
    return img


def mini(ruta, alto=330, ancho=205):
    p = Image.open(os.path.join(RAIZ, ruta)).convert("RGBA")
    e = min(alto / p.height, ancho / p.width)
    return g.sombra_suave(p.resize((int(p.width * e), int(p.height * e)), Image.LANCZOS))


MINIS = [mini(d[0]) for d in TOP]


def main():
    muestra = "--muestra" in sys.argv
    intro, outro = preparar_intro(), preparar_outro()
    items = [preparar_item(i, d) for i, d in enumerate(TOP)]
    escenas = [(cuadro_intro, intro, T_INTRO)] + [(cuadro_item, it, T_ITEM) for it in items] + [(cuadro_outro, outro, T_OUTRO)]
    if muestra:
        sal = sys.argv[sys.argv.index("--muestra") + 1]
        cuadros = [cuadro_intro(intro, 3.0), cuadro_item(items[0], 0.4), cuadro_item(items[0], 1.6),
                   cuadro_item(items[4], 5.0), cuadro_outro(outro, 3.5)]
        c = Image.new("RGB", (5 * 380 + 40, 675), (200, 200, 200))
        for k, f in enumerate(cuadros):
            c.paste(f.convert("RGB").resize((380, 675)), (k * 390, 0))
        c.save(sal)
        return
    video = os.path.join(AQUI, "video-sin-audio.mp4")
    ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                           "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "19",
                           "-preset", "medium", video], stdin=subprocess.PIPE)
    inicios = []
    t0 = 0.0
    for fn, dat, dur in escenas:
        inicios.append(t0)
        for k in range(int(round(dur * FPS))):
            ff.stdin.write(fn(dat, k / FPS).convert("RGB").tobytes())
        t0 += dur
    ff.stdin.close()
    ff.wait()
    # sonidos: destello en cada número, campanita en cada precio y al final
    snd = "/usr/lib/libreoffice/share/gallery/sounds/"
    efectos = [(snd + "sparcle.wav", inicios[0] + 0.3)]
    for s in inicios[1:6]:
        efectos += [(snd + "sparcle.wav", s), (snd + "kling.wav", s + 2.4)]
    efectos.append((snd + "sparcle.wav", inicios[6]))
    args = ["ffmpeg", "-v", "error", "-y", "-i", video]
    filtros = []
    for k, (f, at) in enumerate(efectos):
        args += ["-i", f]
        filtros.append(f"[{k + 1}:a]aformat=sample_rates=44100:channel_layouts=stereo,volume=0.35,adelay={int(at * 1000)}|{int(at * 1000)}[a{k}]")
    filtros.append("".join(f"[a{k}]" for k in range(len(efectos))) + f"amix=inputs={len(efectos)}:normalize=0,apad[aout]")
    args += ["-filter_complex", ";".join(filtros), "-map", "0:v", "-map", "[aout]", "-shortest",
             "-c:v", "copy", "-c:a", "aac", "-b:a", "160k", os.path.join(AQUI, "reel-mejores-2026.mp4")]
    subprocess.run(args, check=True)
    os.remove(video)


if __name__ == "__main__":
    main()

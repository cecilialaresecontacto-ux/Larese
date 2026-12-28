"""Reel "¿Cuál es para vos? LIBRE, todas sus versiones" (mismo armado que el reel de Valentino).

python3 reel-libre-versiones/armar.py   ->  reel-libre-versiones/reel-libre-versiones.mp4
"""
import os, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(AQUI, "..", "herramientas", "pieza-fondo-blanco", "scripts"))
import crear_pieza as cp  # noqa: E402

W, H, FPS = 1080, 1920, 30
AUDIO = os.environ.get("REEL_AUDIO", "")  # pista de audio opcional (la del reel de referencia)

PERFUMES = [
    dict(foto="edp", fondo="EAU DE PARFUM", titulo=["Eau de", "Parfum"], dur=7.1, t_huele=1.7, t_usalo=5.3,
         centro=(150, 118, 58), borde=(26, 19, 8),
         huele="Lavanda, mandarina y azahar, con fondo de vainilla",
         usalo="Todos los días y en la oficina",
         detalle="", precio=""),
    dict(foto="intense", fondo="INTENSE", titulo=["Intense"], dur=7.3, t_huele=1.6, t_usalo=4.4,
         centro=(182, 88, 24), borde=(34, 13, 3),
         huele="Lavanda, orquídea y azahar, con fondo de vainilla y ámbar",
         usalo="De noche, en otoño e invierno",
         detalle="", precio=""),
    dict(foto="le-parfum", fondo="LE PARFUM", titulo=["Le Parfum"], dur=7.2, t_huele=1.7, t_usalo=4.4,
         centro=(140, 38, 26), borde=(30, 7, 5),
         huele="Azafrán, jengibre y azahar, con fondo de miel y vainilla",
         usalo="Noches especiales y eventos",
         detalle="", precio=""),
    dict(foto="flowers-flames", fondo="FLOWERS & FLAMES", titulo=["Flowers", "& Flames"], dur=7.1, t_huele=2.2, t_usalo=5.1,
         centro=(168, 122, 100), borde=(36, 24, 19),
         huele="Lirio, flor de coco y azahar, con fondo de vainilla",
         usalo="De día y con calor",
         detalle="", precio=""),
]

T_INTRO, T_CARTEL, T_FIN = 4.6, 1.2, 4.7
INICIOS = []
_t = T_INTRO + T_CARTEL
for _p in PERFUMES:
    INICIOS.append(_t)
    _t += _p["dur"]
T_CIERRE = _t
TOTAL = T_CIERRE + T_FIN
# voz: (archivo, segundo en que empieza)
VOCES = [("v0", 0.35), ("v1", T_INTRO + 0.05)] + [(f"v{k + 2}", INICIOS[k + 1] + 0.1) for k in range(len(PERFUMES) - 1)] + [("v5", T_CIERRE + 0.3)]


def ease(x):
    x = min(max(x, 0.0), 1.0)
    return 1 - (1 - x) ** 3


# ---------- piezas que se arman una sola vez ----------

def degrade(centro, borde, cx=560, cy=1000, r=1150):
    yy, xx = np.mgrid[0:H, 0:W]
    t = np.clip(np.sqrt((xx - cx) ** 2 + ((yy - cy) * 0.85) ** 2) / r, 0, 1)[..., None] ** 0.9
    arr = np.array(centro) * (1 - t) + np.array(borde) * t
    return Image.fromarray(arr.astype("uint8"), "RGB").convert("RGBA")


def tira_texto(palabra, tam=170):
    """Una fila de la palabra repetida (máscara L), más ancha que la pantalla para moverla."""
    f = cp.fuente(tam, "Bold")
    unidad = palabra + "  "
    ancho_u = f.getlength(unidad)
    n = int(3 * W / ancho_u) + 3
    texto = (unidad * n).strip()
    m = Image.new("L", (int(f.getlength(texto)) + 20, int(tam * 1.25)), 0)
    ImageDraw.Draw(m).text((0, 0), texto, font=f, fill=255)
    return m, int(ancho_u)


def fondo_con_filas(base, palabra, t, alfa=20, paso=172):
    img = base.copy()
    m, ancho_u = tira_texto_cache(palabra)
    capa = Image.new("RGBA", (W, H), (255, 255, 255, 0))
    for i, y in enumerate(range(-70, H, paso)):
        sentido = 1 if i % 2 == 0 else -1
        off = int((i * 0.37 * ancho_u + sentido * 38 * t) % ancho_u)
        trozo = m.crop((off, 0, off + W, m.height))
        capa.paste((255, 255, 255, 255), (0, y), trozo.point(lambda v: v * alfa // 255))
    img.alpha_composite(capa)
    return img


_TIRAS = {}


def tira_texto_cache(palabra):
    if palabra not in _TIRAS:
        _TIRAS[palabra] = tira_texto(palabra)
    return _TIRAS[palabra]


def capa_texto(lineas, ancho=W, sombra=True):
    """lineas: [(texto, peso, tam, alfa, interlinea)] -> capa RGBA recortada, alineada a la izquierda."""
    alto = int(sum(t * il for _, _, t, _, il in lineas)) + 40
    img = Image.new("RGBA", (ancho, alto), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    y = 10
    for texto, peso, tam, alfa, il in lineas:
        d.text((10, y), texto, font=cp.fuente(tam, peso), fill=(255, 255, 255, alfa))
        y += tam * il
    if sombra:
        s = Image.new("RGBA", img.size, (0, 0, 0, 0))
        s.putalpha(img.split()[3].point(lambda v: v * 90 // 255).filter(ImageFilter.GaussianBlur(7)))
        s.alpha_composite(img)
        img = s
    return img


def capa_centrada(lineas):
    alto = int(sum(t * il for _, _, t, _, il in lineas)) + 40
    img = Image.new("RGBA", (W, alto), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    y = 10
    for texto, peso, tam, alfa, il in lineas:
        f = cp.fuente(tam, peso)
        d.text(((W - f.getlength(texto)) / 2, y), texto, font=f, fill=(255, 255, 255, alfa))
        y += tam * il
    s = Image.new("RGBA", img.size, (0, 0, 0, 0))
    s.putalpha(img.split()[3].point(lambda v: v * 90 // 255).filter(ImageFilter.GaussianBlur(7)))
    s.alpha_composite(img)
    return s


def partir(texto, f, ancho):
    palabras, filas, act = texto.split(), [], ""
    for p in palabras:
        prueba = (act + " " + p).strip()
        if f.getlength(prueba) <= ancho:
            act = prueba
        else:
            filas.append(act)
            act = p
    filas.append(act)
    return filas


def logo_blanco(ancho):
    m = cp.logo_mascara("texto", ancho)
    img = Image.new("RGBA", m.size, (255, 255, 255, 0))
    img.putalpha(m)
    return img


def con_sombra(img, blur=22, alfa=110, dy=18):
    pad = blur * 3
    out = Image.new("RGBA", (img.width + 2 * pad, img.height + 2 * pad + dy), (0, 0, 0, 0))
    s = Image.new("RGBA", img.size, (0, 0, 0, 0))
    s.putalpha(img.split()[3].point(lambda v: v * alfa // 255))
    out.alpha_composite(s, (pad, pad + dy))
    out = out.filter(ImageFilter.GaussianBlur(blur))
    out.alpha_composite(img, (pad, pad))
    return out, pad


def frasco(nombre, alto):
    im = Image.open(os.path.join(AQUI, "fotos", f"{nombre}.png")).convert("RGBA")
    return im.resize((int(im.width * alto / im.height), alto), Image.LANCZOS)


def grupo(alto=500):
    orden = [("flowers-flames", 0.86), ("edp", 0.82), ("le-parfum", 0.80), ("intense", 1.0)]
    ims = [frasco(n, int(alto * e)) for n, e in orden]
    solape = 40
    ancho = sum(i.width for i in ims) - solape * (len(ims) - 1)
    g = Image.new("RGBA", (ancho, alto), (0, 0, 0, 0))
    x = 0
    for i in ims:
        g.alpha_composite(i, (x, alto - i.height))
        x += i.width - solape
    return con_sombra(g, 18, 120, 14)[0]


def pegar(img, capa, x, y, alfa=1.0):
    if alfa <= 0:
        return
    if alfa < 1:
        capa = capa.copy()
        capa.putalpha(capa.split()[3].point(lambda v: int(v * alfa)))
    img.alpha_composite(capa, (int(x), int(y)))


# ---------- escenas ----------

LOGO = logo_blanco(430)
GRUPO = grupo(600)
FONDO_GRIS = degrade((70, 70, 72), (12, 12, 13), cx=540, cy=820, r=1250)


def escena_intro(t):
    img = fondo_con_filas(FONDO_GRIS, "LIBRE", t)
    pegar(img, LOGO, (W - LOGO.width) / 2, 70)
    a = ease(t / 0.5)
    pegar(img, INTRO_TXT, 0, 600 + 30 * (1 - a), a)
    b = ease((t - 0.9) / 0.9)
    pegar(img, GRUPO, (W - GRUPO.width) / 2, 1060 + 420 * (1 - b), b)
    return img


def escena_cartel(t):
    img = fondo_con_filas(FONDO_GRIS, "PARA ELLA", t + T_INTRO)
    pegar(img, LOGO, (W - LOGO.width) / 2, 70)
    a = ease(t / 0.4)
    pegar(img, CARTEL_TXT, 0, 820 + 30 * (1 - a), a)
    return img


def preparar_perfume(p):
    p["base"] = degrade(p["centro"], p["borde"])
    alto = 900
    p["frasco"], p["pad"] = con_sombra(frasco(p["foto"], alto), 26, 120, 22)
    p["x_frasco"] = W - 30 - p["frasco"].width + p["pad"]
    lineas = [("Para ella", "Light", 66, 255, 1.12), ("YSL Libre", "Light", 66, 255, 1.12)]
    lineas += [(l, "Bold", 96, 255, 1.08) for l in p["titulo"]]
    p["c_nombre"] = capa_texto(lineas)
    fb = cp.fuente(50, "Bold")
    p["c_huele"] = capa_texto([("HUELE A", "Light", 36, 235, 1.5)] + [(l, "Bold", 50, 255, 1.17) for l in partir(p["huele"], fb, 430)])
    p["c_usalo"] = capa_texto([("ÚSALO", "Light", 30, 235, 1.5)] + [(l, "Bold", 42, 255, 1.2) for l in partir(p["usalo"], cp.fuente(42, "Bold"), 430)])
    if p["precio"]:
        det = partir(p["detalle"], cp.fuente(28, "Light"), 430)
        p["c_precio"] = capa_texto([(l, "Light", 28, 225, 1.4) for l in det] + [(p["precio"], "SemiBold", 62, 255, 1.2)])
    else:
        p["c_precio"] = None
    p["y_nombre"] = 320
    p["y_huele"] = p["y_nombre"] + p["c_nombre"].height + 18
    p["y_usalo"] = p["y_huele"] + p["c_huele"].height + 22
    p["y_precio"] = p["y_usalo"] + p["c_usalo"].height + 22


def escena_perfume(p, t, t_abs):
    img = fondo_con_filas(p["base"], p["fondo"], t_abs)
    pegar(img, LOGO, (W - LOGO.width) / 2, 70)
    # frasco: entra desde la derecha y se acerca apenas
    a = ease(t / 0.75)
    esc = 1 + 0.035 * (t / p["dur"])
    fr = p["frasco"]
    if esc != 1:
        fr = fr.resize((int(fr.width * esc), int(fr.height * esc)), Image.BILINEAR)
    x = p["x_frasco"] - p["pad"] + (W * 0.9) * (1 - a) - (fr.width - p["frasco"].width) / 2
    y = 640 - p["pad"] - (fr.height - p["frasco"].height) / 2
    pegar(img, fr, x, y)
    for capa, y0, t0 in [(p["c_nombre"], p["y_nombre"], 0.15), (p["c_huele"], p["y_huele"], p["t_huele"]),
                         (p["c_usalo"], p["y_usalo"], p["t_usalo"]), (p["c_precio"], p["y_precio"], 3.7)]:
        if capa is None:
            continue
        k = ease((t - t0) / 0.4)
        pegar(img, capa, 55, y0 + 26 * (1 - k), k)
    return img


def escena_fin(t, t_abs):
    img = fondo_con_filas(FONDO_GRIS, "LARESE", t_abs)
    a = ease(t / 0.6)
    lg = logo_blanco(int(560 * (0.9 + 0.1 * a)))
    pegar(img, lg, (W - lg.width) / 2, 300, a)
    b = ease((t - 0.5) / 0.5)
    pegar(img, FIN_TXT, 0, 560 + 26 * (1 - b), b)
    c = ease((t - 0.9) / 0.9)
    pegar(img, GRUPO, (W - GRUPO.width) / 2, 1130 + 420 * (1 - c), c)
    return img


INTRO_TXT = capa_centrada([("¿cuál es para vos?", "Light", 56, 255, 1.25), ("LIBRE", "Bold", 190, 255, 1.18),
                           ("todas sus versiones", "Light", 50, 255, 1.2)])
CARTEL_TXT = capa_centrada([("las versiones", "Light", 56, 255, 1.3), ("Para ella", "Bold", 150, 255, 1.1)])
FIN_TXT = capa_centrada([("¿no sabés cuál elegir?", "Light", 50, 240, 1.35), ("Escribinos y te ayudamos", "SemiBold", 62, 255, 1.6),
                         ("lareseparfums.com.py", "SemiBold", 50, 255, 1.3), ("WhatsApp 0972 736 002", "Light", 44, 240, 1.4),
                         ("100% originales · Envíos a todo Paraguay", "Light", 34, 225, 1.3)])


def cuadro(t):
    """Imagen del segundo t del reel, con un fundido corto entre escenas."""
    def base(t):
        if t < T_INTRO:
            return escena_intro(t)
        t2 = t - T_INTRO
        if t2 < T_CARTEL:
            return escena_cartel(t2)
        for i in range(len(PERFUMES) - 1, -1, -1):
            if t >= INICIOS[i] and t < T_CIERRE:
                return escena_perfume(PERFUMES[i], t - INICIOS[i], t)
        return escena_fin(t - T_CIERRE, t)
    img = base(t)
    # fundido de 0.25 s al empezar cada escena
    cortes = [T_INTRO] + INICIOS + [T_CIERRE]
    for c in cortes:
        if c <= t < c + 0.25:
            prev = base(c - 0.001)
            return Image.blend(prev, img, (t - c) / 0.25)
    return img


def main():
    for p in PERFUMES:
        preparar_perfume(p)
    salida = os.path.join(AQUI, "reel-libre-versiones.mp4")
    n = int(round(TOTAL * FPS))
    cmd = ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-"]
    aud = os.path.join(AQUI, "audio")
    if os.path.exists(os.path.join(aud, "musica.wav")):
        cmd += ["-i", os.path.join(aud, "musica.wav")]
        for nombre, _ in VOCES:
            cmd += ["-i", os.path.join(aud, f"{nombre}.mp3")]
        filtros = [f"[1:a]volume=0.32,afade=t=out:st={TOTAL - 1.5:.2f}:d=1.5[m]"]
        for k, (_, t0) in enumerate(VOCES):
            ms = int(t0 * 1000)
            filtros.append(f"[{k + 2}:a]aresample=48000,adelay={ms}|{ms},volume=1.15[v{k}]")
        filtros.append("[m]" + "".join(f"[v{k}]" for k in range(len(VOCES))) + f"amix=inputs={len(VOCES) + 1}:normalize=0:duration=first,atrim=0:{TOTAL:.2f}[a]")
        cmd += ["-filter_complex", ";".join(filtros), "-map", "0:v", "-map", "[a]", "-c:a", "aac", "-b:a", "192k"]
    elif AUDIO:
        cmd += ["-i", AUDIO, "-map", "0:v", "-map", "1:a", "-af", f"afade=t=out:st={TOTAL - 1.6:.2f}:d=1.6", "-c:a", "aac", "-b:a", "192k", "-shortest"]
    cmd += ["-c:v", "libx264", "-preset", "medium", "-crf", "19", "-pix_fmt", "yuv420p", "-movflags", "+faststart", salida]
    pr = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for k in range(n):
        pr.stdin.write(cuadro(k / FPS).convert("RGB").tobytes())
    pr.stdin.close()
    pr.wait()
    print(salida, f"{TOTAL:.1f}s")


if __name__ == "__main__":
    if len(sys.argv) > 1:  # vista previa: python3 armar.py 12.5 salida.png
        for p in PERFUMES:
            preparar_perfume(p)
        cuadro(float(sys.argv[1])).convert("RGB").save(sys.argv[2])
    else:
        main()

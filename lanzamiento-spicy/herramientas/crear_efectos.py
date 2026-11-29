#!/usr/bin/env python3
"""Genera los efectos de sonido del video (whoosh, pop, clic y campanita) sin depender de internet.
Uso: python3 herramientas/crear_efectos.py   -> escribe public/sonidos/*.wav"""
import wave
from pathlib import Path

import numpy as np

SR = 44100
SALIDA = Path(__file__).resolve().parents[1] / "public/sonidos"
rng = np.random.default_rng(7)


def guardar(nombre, izq, der=None):
    der = izq if der is None else der
    x = np.stack([izq, der], axis=1)
    x = x / (np.abs(x).max() + 1e-9) * 0.9
    with wave.open(str(SALIDA / f"{nombre}.wav"), "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((x * 32767).astype(np.int16).tobytes())


def whoosh(dur=0.7):
    n = int(SR * dur)
    t = np.linspace(0, 1, n)
    ruido = rng.standard_normal(n)
    # filtro pasa bajos que se abre y se cierra (barrido)
    corte = 0.02 + 0.25 * np.sin(np.pi * t) ** 2
    y = np.zeros(n)
    acc = 0.0
    for i in range(n):
        acc += corte[i] * (ruido[i] - acc)
        y[i] = acc
    env = np.sin(np.pi * t) ** 1.5
    y *= env
    pan = t                       # de izquierda a derecha
    return y * (1 - pan * 0.6), y * (0.4 + pan * 0.6)


def pop(dur=0.12):
    t = np.arange(int(SR * dur)) / SR
    f = 700 * np.exp(-t * 18) + 260
    fase = 2 * np.pi * np.cumsum(f) / SR
    return np.sin(fase) * np.exp(-t * 30)


def clic(dur=0.08):
    t = np.arange(int(SR * dur)) / SR
    golpe = rng.standard_normal(len(t)) * np.exp(-t * 400)
    tono = np.sin(2 * np.pi * 2200 * t) * np.exp(-t * 90)
    return golpe * 0.6 + tono


def campanita(dur=1.8):
    t = np.arange(int(SR * dur)) / SR
    y = np.zeros_like(t)
    for f, a, d in [(1318.5, 1.0, 2.2), (2637, 0.45, 3.5), (3951, 0.25, 5.0), (1975.5, 0.3, 3.0)]:
        y += a * np.sin(2 * np.pi * f * t) * np.exp(-t * d)
    ataque = np.minimum(1, t / 0.004)
    return y * ataque


SALIDA.mkdir(parents=True, exist_ok=True)
guardar("whoosh", *whoosh())
guardar("pop", pop())
guardar("clic", clic())
guardar("campanita", campanita())
print("ok")

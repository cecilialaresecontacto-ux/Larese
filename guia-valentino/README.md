# Guía Valentino

Video vertical (1080×1920, 39 s, 30 fps) narrado con la voz "Brian" (Pletor/ElevenLabs, `public/sonidos/voz-brian.mp3`) con todas las versiones Valentino de la tienda: para quién es cada una,
a qué huele, cuándo usarla y el precio. Logo Larese, letras Poppins blancas (fina y semigruesa), sin estrellas.

```console
npx remotion render GuiaValentino out/guia-valentino.mp4   # usa node_modules de ../lanzamiento-spicy
```

- **Textos y precios:** `src/datos.ts` (sacados de Shopify).
- **Frascos:** `recortes/` (se generan desde `fotos/` con `python3 herramientas/recortar_frascos.py`; copiar a `public/recortes/`).
- **Momentos de cada escena (sincronizados con la voz):** `cortes` en `src/GuiaValentino.tsx`; los de cada dato, `tHuele` y `tUsalo` en `src/datos.ts`.

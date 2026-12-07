# Guía Valentino

Video vertical (1080×1920, 37 s, 30 fps) con todas las versiones Valentino de la tienda: para quién es cada una,
a qué huele, cuándo usarla y el precio. Logo Larese, letras Poppins blancas (fina y semigruesa), sin estrellas.

```console
npx remotion render GuiaValentino out/guia-valentino.mp4   # usa node_modules de ../lanzamiento-spicy
```

- **Textos y precios:** `src/datos.ts` (sacados de Shopify).
- **Frascos:** `recortes/` (se generan desde `fotos/` con `python3 herramientas/recortar_frascos.py`; copiar a `public/recortes/`).
- **Duraciones:** al principio de `src/GuiaValentino.tsx`.

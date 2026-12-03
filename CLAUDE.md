# LARESE STORE: reglas de diseño

## Tipografía de la marca SIEMPRE

Todas las piezas (posts, historias, carruseles, portadas, tablas) usan esta tipografía, sin excepción. La dueña la eligió y pidió que se use siempre:

- **Cursiva granate** (Pinyon Script) para la línea de acento arriba del título: la marca del perfume ("Victoria's Secret", "Carolina Herrera") o frases como "Combo limitado". Sin mayúsculas.
- **Título y precio en serif** (Playfair Display Medium), en marrón muy oscuro. Sin mayúsculas: "Body Splash", "Trío de lujo", "Gs. 97.000".
- **Poppins** para todo lo demás: píldoras ("SOLO POR HOY", en mayúsculas con letras separadas), detalle o subtítulo en mayúsculas, botón ("¡Pedí el tuyo!"), precio anterior tachado y el pie con WhatsApp y envíos.
- **Colores:** granate `#420A10` para el logo larese, la cursiva, las píldoras, los botones, los sellos y los círculos del pie; marrón muy oscuro `#341816` para títulos y textos.

Las fuentes están en `herramientas/fuentes-extra/` (licencia OFL). En los scripts se piden con `fuente(tam, "Serif")` y `fuente(tam, "Cursiva")` de `crear_pieza.py`. Los scripts de fondo blanco, de foto completa y de la tabla comparativa ya la usan. Si armás una pieza a mano o con otra herramienta, usá las mismas fuentes y colores.

## Fondo blanco SIEMPRE

Todas las piezas para redes (posts, historias, carruseles, portadas) van con **fondo blanco puro**. La dueña lo pidió así.

- No uses el script de la skill `larese-anuncios` tal cual: arma el fondo con el color del producto, el texto en blanco y otra tipografía.
- Usá la versión de fondo blanco del repo, que tiene el mismo armado con la tipografía de la marca y textos oscuros:

  ```bash
  python3 herramientas/pieza-fondo-blanco/scripts/crear_pieza.py spec.json salida.png
  ```

  El spec es el mismo que el de la skill. Los campos `color` y `categoria` se ignoran, porque el fondo siempre es blanco. La `etiqueta` sale en cursiva, así que conviene que sea la marca ("Victoria's Secret").
- Si armás una pieza a mano o con otra herramienta, también va con fondo blanco y textos oscuros.

### Excepción: foto completa

Cuando la usuaria manda su propia foto y pide la pieza "completa", con la foto de fondo (como "Combo limitado / Trío de lujo"), usá:

```bash
python3 herramientas/pieza-foto-completa/crear_pieza_foto.py spec.json historia salida.png
python3 herramientas/pieza-foto-completa/crear_pieza_foto.py spec.json post salida.png
```

La foto ocupa toda la pieza con los productos abajo y el texto arriba. Si falta lugar arriba, el script estira la tela o la pared de la foto, sin usar IA. El formato del spec está explicado al principio del script.

# LARESE STORE: reglas de diseño

## Fondo blanco SIEMPRE

Todas las piezas para redes (posts, historias, carruseles, portadas) van con **fondo blanco puro**, sin excepción. La dueña lo pidió así.

- No uses el script de la skill `larese-anuncios` tal cual: arma el fondo con el color del producto y el texto en blanco.
- Usá la versión de fondo blanco del repo, que tiene el mismo estilo pero con texto negro y grises:

  ```bash
  python3 herramientas/pieza-fondo-blanco/scripts/crear_pieza.py spec.json salida.png
  ```

  El spec es el mismo que el de la skill. Los campos `color` y `categoria` se ignoran, porque el fondo siempre es blanco.
- Si armás una pieza a mano o con otra herramienta, también va con fondo blanco y textos oscuros.

## Diseño de producto: SIEMPRE "con notas"

Para un perfume (post o historia), usá **siempre** el diseño "con notas" que eligió la dueña
(ejemplos: `anuncios/versace-eros/versace-eros-notas.png` y `versace-eros-notas-historia.png`):
logo arriba, etiqueta en cursiva ("Perfume · Para él / Para ella"), nombre grande, marca y tamaño,
frasco a la izquierda, notas de salida, corazón y fondo a la derecha, precio, botón y pie.
El color de acento (logo, título, botón, íconos) es un tono oscuro que combina con el frasco.

```bash
python3 herramientas/pieza-fondo-blanco/scripts/crear_notas.py spec.json post.png
python3 herramientas/pieza-fondo-blanco/scripts/crear_notas.py spec.json historia historia.png
```

El spec está explicado al principio del script (`anuncios/versace-eros/notas.json` es un ejemplo).
Entregá siempre el post **y** la historia.

## Comparación "Si te gusta ESTE / Amarás ESTE": SIEMPRE post + historia

Cuando la dueña manda un perfume con su original (dupe), además del diseño "con notas" va la comparación,
y **siempre en los dos formatos** (post e historia):

```bash
python3 si-te-gusta/comparar.py anuncios/<perfume>/par.json anuncios/<perfume>/<perfume>-vs-<original>
# -> <...>.png (post) y <...>-historia.png
```

`par.json` tiene `original`, `dupe` (nombre, marca, imagen) y `precio` (ejemplo: `anuncios/hawas-verde/par.json`).

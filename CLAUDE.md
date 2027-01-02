# LARESE STORE: reglas de diseño

## Productos nuevos: solo la página web (pedido de la dueña, 17/12/2026)

Cuando la dueña manda un producto con su precio, **solo cargalo en la tienda** (Shopify: foto recortada sobre fondo blanco, precio, descripción con notas, publicado). **No hagas los diseños ni los anuncios** salvo que ella los pida. Las reglas de diseño de abajo valen para cuando los pida.

## Para cada perfume nuevo: mandá TODOS los diseños

La dueña quiere elegir ella. A cada perfume nuevo, armá su spec en `piezas/specs/<perfume>.json` y generá todos los estilos guardados de una vez, en post y en historia:

```bash
python3 herramientas/pieza-marca/scripts/crear_todos.py piezas/specs/<perfume>.json piezas/disenos/<perfume>/
```

Genera: 1) estilo color, 2) notas al lado, 3) carrusel portada + notas, 4) clásico fondo blanco con notas y 5) vitrina con fondo de ingredientes (solo si el spec tiene `fondo_notas`, que se hace con Pletor). También genera `todos.png`, una hoja con todos juntos. Mandale `todos.png` y todos los archivos.

## Fondo blanco (salvo el estilo color aprobado)

Todas las piezas para redes (posts, historias, carruseles, portadas) van con **fondo blanco puro**. La única excepción es el **estilo color** de más abajo, que la dueña aprobó después.

- No uses el script de la skill `larese-anuncios` tal cual: arma el fondo con el color del producto y el texto en blanco.
- Usá la versión de fondo blanco del repo, que tiene el mismo estilo pero con texto negro y grises:

  ```bash
  python3 herramientas/pieza-fondo-blanco/scripts/crear_pieza.py spec.json salida.png
  ```

  El spec es el mismo que el de la skill. Los campos `color` y `categoria` se ignoran, porque el fondo siempre es blanco.
- Si armás una pieza a mano o con otra herramienta, también va con fondo blanco y textos oscuros.

## Estilo color (también aprobado por la dueña)

La dueña también quiere este estilo para las próximas piezas: **fondo del color del producto** (por ejemplo, caramelo para Khamrah Mira), copias del producto desenfocadas en las esquinas, el logo "larese" gigante y transparente detrás, logo larese blanco arriba, una línea chica en mayúsculas ("NUEVO LANZAMIENTO"), el nombre grande en blanco, "MARCA · ORIGINAL" debajo, el frasco grande al centro con **algunos ingredientes de sus notas al pie** (sin lista de notas), y abajo el precio grande en blanco, el botón píldora "¡Pedí el tuyo!" y el pie con WhatsApp y envíos.

Es el estilo de la skill `larese-anuncios` tal cual (su `crear_pieza.py`, sin la versión de fondo blanco). Siempre en post y en historia.

**Fondo granate (pedido de la dueña, 8/12/2026):** a partir del producto siguiente al Anua Spot Cover Patch, el estilo color va siempre con fondo **granate `#5A1020`** (el del set Devotion), sin importar el color del producto. Poné `"color": "#5A1020"` en el spec (perfumes y cosméticos). Los productos anteriores quedan como están, no se rehacen.

## Estilo preferido para perfumes: vitrina con fondo de notas

**Desde ahora, todos los perfumes van en este estilo** (la dueña lo pidió): fondo blanco, logo larese bordó arriba, la marca en letra serif, el nombre en Poppins negrita, un panel grande con una foto de las notas del perfume (los ingredientes) de fondo y la foto real del perfume encima, y abajo el precio en Poppins semi gruesa y el pie.

1. Buscá las notas y cargalas en `piezas/specs/<perfume>.json` (mismo formato que abajo).
2. Generá con Pletor solo el fondo de ingredientes, SIN el perfume (para no deformar la etiqueta): naturaleza muerta de lujo con el centro vacío y los ingredientes en los bordes, 4:5, sin texto. Guardalo en `piezas/fondos-notas/<perfume>.png` y poné `"fondo_notas": "../fondos-notas/<perfume>.png"` en el spec. Cuesta unos 6 créditos.
3. Armá la pieza:

```bash
python3 herramientas/pieza-marca/scripts/crear_vitrina.py piezas/specs/<perfume>.json piezas/carruseles/<perfume>/vitrina.png
python3 herramientas/pieza-marca/scripts/crear_vitrina.py piezas/specs/<perfume>.json piezas/carruseles/<perfume>/vitrina-historia.png historia
```

**Siempre mandá las dos: el post y la historia** (la dueña lo pidió).

## Otros formatos de perfume (si los pide)

La dueña prefiere el estilo de marca (logo bordó, línea en cursiva, título en Poppins negrita y mayúsculas, precio en Poppins semi gruesa (SemiBold), notas en Poppins fina, botón "¡Pedí el tuyo!" bordó), siempre con fondo blanco. Para un perfume con notas, armá un carrusel de 2 fotos (portada + notas):

```bash
python3 herramientas/pieza-marca/scripts/crear_perfume.py piezas/specs/<perfume>.json piezas/carruseles/<perfume>/            # post
python3 herramientas/pieza-marca/scripts/crear_perfume.py piezas/specs/<perfume>.json piezas/carruseles/<perfume>/ historia   # historia
```

El mismo comando genera también `pieza-completa.png`: una sola foto con el producto, las notas al lado, el precio y el botón.

Las fotos y los datos de cada perfume están en `piezas/fotos/` y `piezas/specs/`.

## Cuotas en la tienda (Shopify)

- **Perfumes árabes** (tipo "Árabes Premium"): **sin cuotas**. Una sola variante con el precio de contado y en la descripción solo `Precio: X Gs` (la dueña lo pidió).
- **Perfumes de diseñador** (Botellas Enteras, Testers): opción "Forma de pago" con "Contado" y "2 cuotas de X Gs" (+10%).
- **Recién llegados**: colección automática por la etiqueta `Recién llegado` (está en el menú principal). Poné esa etiqueta **solo a los productos que la dueña diga que son recién llegados**, no a todo lo que se carga.

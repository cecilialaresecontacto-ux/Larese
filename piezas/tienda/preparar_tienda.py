#!/usr/bin/env python3
"""
Prepara los perfumes de esta tanda para cargarlos en Shopify con el formato de la tienda:
foto 1400x1400 con fondo blanco (tienda/<slug>.jpg) y los datos de cada producto
(tienda/productos.json): título, tipo, marca, etiquetas, descripción con precio y notas,
variantes "Contado" y "2 cuotas" (+10%).
"""
import json
import os
import sys
import tempfile

AQUI = os.path.dirname(os.path.abspath(__file__))
PIEZAS = os.path.dirname(AQUI)
sys.path.insert(0, os.path.join(PIEZAS, "..", "herramientas", "pieza-marca", "scripts"))
import crear_perfume as cpf  # noqa: E402
import crear_pieza as cp  # noqa: E402
from PIL import Image, ImageDraw  # noqa: E402


def gs(n):
    return f"{int(n):,}".replace(",", ".")


def cuotas(precio):
    total = int(round(precio * 1.1 / 100.0) * 100)
    return total, total // 2


# slug, spec (o None), título, marca, tipo, tamaño, etiquetas, precio, descripción, notas (None = las del spec)
P = [
    ("pharaoh-rayhaan", "Pharaoh", "RAYHAAN PHARAOH EDP 100 ML", "Rayhaan", "Árabes Premium", "100 ml",
     ["Botella entera", "Familia: Oriental", "Unisex"], 96000,
     "Pharaoh de Rayhaan es un ámbar especiado, cálido y con carácter: abre con azafrán y cardamomo, pasa a un corazón de café tostado y gamuza, y termina en maderas, haba tonka y vainilla."),
    ("now-women-rave", None, "RAVE NOW WOMEN EDP 100 ML", "Rave", "Árabes Premium", "100 ml",
     ["Botella entera", "Estilo: Dulce floral", "Familia: Floral", "Femenino"], 102500,
     "Now Women de Rave (Lattafa) es un floral frutal gourmand: frutos rojos y naranja de entrada, un corazón suave de malvavisco y flores blancas, y un fondo cremoso de vainilla y almizcle."),
    ("now-white-rave", None, "RAVE NOW WHITE EDP 100 ML", "Rave", "Árabes Premium", "100 ml",
     ["Botella entera", "Estilo: Fresco", "Familia: Fresca", "Unisex"], 103500,
     "Now White de Rave (Lattafa) es un cítrico fresco y limpio: pomelo y bergamota, manzana verde, y un fondo suave de almizcle, cashmeran y ámbar. Ideal para el día y el calor."),
    ("tommy-hilfiger-tommy", None, "TOMMY HILFIGER TOMMY EDT 100 ML · TESTER", "Tommy Hilfiger", "Testers", "100 ml",
     ["Botella entera", "Estilo: Fresco", "Familia: Fresca", "Masculino"], 106450,
     "<strong>Tester original · Eau de Toilette 100 ml</strong>. Mismo perfume que la versión de tienda, a mejor precio.</p><p>Tommy es el clásico fresco de Tommy Hilfiger: menta, bergamota y lavanda, un corazón de manzana verde y arándano, y un fondo limpio de flor de algodón y ámbar."),
    ("tommy-now-girl", None, "TOMMY HILFIGER TOMMY NOW GIRL EDT 100 ML · TESTER", "Tommy Hilfiger", "Testers", "100 ml",
     ["Botella entera", "Estilo: Fresco", "Familia: Floral", "Femenino"], 141800,
     "<strong>Tester original · Eau de Toilette 100 ml</strong>. Mismo perfume que la versión de tienda, a mejor precio.</p><p>Tommy Now Girl es un floral fresco y alegre: bergamota y mandarina, magnolia con un toque de menta, y un fondo suave de cashmeran y almizcle."),
    ("euphoria-calvin-klein", None, "CALVIN KLEIN EUPHORIA EDP", "Calvin Klein", "Botellas Enteras", None,
     ["Botella entera", "Familia: Oriental", "Femenino"], 312830,
     "Euphoria de Calvin Klein es un ámbar floral sensual y misterioso: granada y caqui de salida, orquídea negra y flor de loto en el corazón, y un fondo de caoba, ámbar y violeta."),
    ("the-one-dolce-gabbana", None, "DOLCE & GABBANA THE ONE EDP", "Dolce & Gabbana", "Botellas Enteras", None,
     ["Botella entera", "Estilo: Dulce floral", "Familia: Oriental", "Femenino"], 290250,
     "The One de Dolce &amp; Gabbana es un ámbar floral luminoso y elegante: bergamota, lichi y durazno, un corazón de azucena y jazmín, y un fondo cálido de vainilla, ámbar y almizcle."),
    ("the-one-for-men", None, "DOLCE & GABBANA THE ONE FOR MEN EDP 100 ML · TESTER", "Dolce & Gabbana", "Testers", "100 ml",
     ["Botella entera", "Familia: Oriental", "Masculino"], 309600,
     "<strong>Tester original · Eau de Parfum 100 ml</strong>. Mismo perfume que la versión de tienda, a mejor precio.</p><p>The One for Men es un clásico especiado y elegante: pomelo, cilantro y albahaca, un corazón cálido de cardamomo y jengibre, y un fondo de tabaco, ámbar y cedro."),
    ("pour-homme-dolce-gabbana", None, "DOLCE & GABBANA POUR HOMME EDT · TESTER", "Dolce & Gabbana", "Testers", None,
     ["Botella entera", "Familia: Aromática", "Masculino"], 361200,
     "<strong>Tester original · Eau de Toilette</strong>. Mismo perfume que la versión de tienda, a mejor precio.</p><p>Dolce &amp; Gabbana Pour Homme es un fougère clásico: neroli, mandarina y bergamota, un corazón aromático de lavanda y salvia, y un fondo de tabaco, cedro y haba tonka."),
    ("club-de-nuit-maleka", None, "ARMAF CLUB DE NUIT MALEKA EDP 105 ML", "Armaf", "Árabes Premium", "105 ml",
     ["Botella entera", "Estilo: Dulce floral", "Familia: Floral", "Femenino"], 172800,
     "Club de Nuit Maleka de Armaf es un floral gourmand delicado: lichi, bergamota y pimienta rosa, un corazón empolvado de iris, y un fondo dulce de praliné, sándalo y ambroxan."),
    ("urban-man-elixir", None, "ARMAF CLUB DE NUIT URBAN MAN ELIXIR EDP 105 ML", "Armaf", "Árabes Premium", "105 ml",
     ["Botella entera", "Familia: Aromática", "Masculino"], 182400,
     "Club de Nuit Urban Man Elixir de Armaf es fresco, especiado y con mucha proyección: bergamota y pimienta rosa, lavanda y geranio, y un fondo de ambroxan, pachulí y cedro. Inspirado en Dior Sauvage."),
    ("paradoxe-virtual-flower", None, "PRADA PARADOXE VIRTUAL FLOWER EDP", "Prada", "Botellas Enteras", None,
     ["Botella entera", "Estilo: Floral", "Familia: Floral", "Femenino"], 684800,
     "Paradoxe Virtual Flower de Prada es un floral almizclado, luminoso y limpio: bergamota verde italiana, jazmín y neroli, y un fondo de almizcle y ambreta."),
    ("paradoxe-intense", None, "PRADA PARADOXE INTENSE EDP", "Prada", "Botellas Enteras", None,
     ["Botella entera", "Estilo: Floral", "Familia: Floral", "Femenino"], 768000,
     "Paradoxe Intense de Prada es un floral ambarado intenso: neroli, jazmín y ámbar, con un fondo envolvente de musgo, vainilla bourbon y almizcle blanco."),
    ("haya-lattafa", None, "LATTAFA HAYA EDP 100 ML", "Lattafa", "Árabes Premium", "100 ml",
     ["Botella entera", "Estilo: Dulce floral", "Familia: Floral", "Femenino"], 141900,
     "Haya de Lattafa es un floral frutal burbujeante: naranja sanguina, frutilla y champagne, un corazón de gardenia y jazmín, y un fondo cálido de castaña, sándalo y ámbar."),
    ("tharwah-gold-set", None, "LATTAFA PRIDE THARWAH GOLD SET DE REGALO", "Lattafa Pride", "Árabes Premium", "Set",
     ["Botella entera", "Familia: Oriental", "Unisex"], 298000,
     "Set de regalo Tharwah Gold de Lattafa Pride: Eau de Parfum 100 ml, Eau de Parfum 20 ml, spray perfumado 200 ml y atomizador de viaje. Un floral cálido con lavanda, bergamota, azahar, jazmín y un fondo de vainilla, vetiver y ámbar."),
    ("very-good-girl-glam", None, "CAROLINA HERRERA VERY GOOD GIRL GLAM PARFUM 80 ML", "Carolina Herrera", "Botellas Enteras", "80 ml",
     ["Botella entera", "Estilo: Dulce floral", "Familia: Floral", "Femenino"], 524000,
     "Very Good Girl Glam de Carolina Herrera es un floral frutal glamoroso: cereza negra y almendra amarga, rosa y lirio, y un fondo de vainilla bourbon y vetiver."),
    ("very-good-girl-elixir", None, "CAROLINA HERRERA VERY GOOD GIRL ELIXIR EDP 80 ML", "Carolina Herrera", "Botellas Enteras", "80 ml",
     ["Botella entera", "Estilo: Dulce floral", "Familia: Floral", "Femenino"], 588800,
     "Very Good Girl Elixir de Carolina Herrera es un floral gourmand intenso: cereza negra y almendra amarga, rosa roja y nardo, y un fondo de vainilla y cacao."),
    ("ameerat-al-arab-sugar-crown", None, "ASDAAF AMEERAT AL ARAB SUGAR CROWN EDP 100 ML", "Asdaaf", "Árabes Premium", "100 ml",
     ["Botella entera", "Estilo: Dulce", "Familia: Gourmand", "Femenino"], 140000,
     "Ameerat Al Arab Sugar Crown de Asdaaf (Lattafa) es un gourmand dulce y alegre: naranja confitada y pera, jazmín y algodón de azúcar, y un fondo de crema de vainilla, haba tonka y pachulí."),
    ("khamrah-lattafa", None, "LATTAFA KHAMRAH EDP 100 ML", "Lattafa", "Árabes Premium", "100 ml",
     ["Botella entera", "Estilo: Dulce", "Familia: Oriental", "Unisex"], 153600,
     "Khamrah de Lattafa es un oriental especiado y dulce, ideal para la noche: canela, nuez moscada y bergamota, dátiles y praliné, y un fondo de vainilla, haba tonka, mirra y benjuí."),
    ("hayaati-gold-elixir", None, "LATTAFA HAYAATI GOLD ELIXIR EDP 100 ML", "Lattafa", "Árabes Premium", "100 ml",
     ["Botella entera", "Familia: Oriental", "Unisex"], 83200,
     "Hayaati Gold Elixir de Lattafa es cálido y luminoso: bergamota, pomelo y cassis, un corazón de cuero, durazno y azafrán, y un fondo de vainilla, ámbar, almizcle y vetiver."),
    ("narissa-for-her", None, "MAISON ALHAMBRA NARISSA FOR HER EDP 100 ML", "Maison Alhambra", "Árabes Premium", "100 ml",
     ["Botella entera", "Estilo: Floral", "Familia: Floral", "Femenino"], 110000,
     "Narissa for Her de Maison Alhambra es un floral almizclado elegante, inspirado en Narciso Rodriguez For Her: pimienta rosa, durazno y pera, rosa, nardo y jazmín, y un fondo de almizcle, cedro y vainilla."),
    ("club-de-nuit-untold", None, "ARMAF CLUB DE NUIT UNTOLD EDP 105 ML", "Armaf", "Árabes Premium", "105 ml",
     ["Botella entera", "Familia: Amaderada", "Unisex"], 193800,
     "Club de Nuit Untold de Armaf es un ámbar amaderado envolvente: azafrán y jazmín, madera ambarada y ámbar gris, y un fondo de resina de abeto y cedro. Comparado con Baccarat Rouge 540."),
    # dupes sin notas propias: solo descripción
    ("so-candid-pour-homme", "dupe", "MAISON ALHAMBRA SO CANDID POUR HOMME EDP 100 ML", "Maison Alhambra", "Árabes Premium", "100 ml",
     ["Botella entera", "Familia: Oriental", "Masculino"], 122400,
     "So Candid Pour Homme de Maison Alhambra es un perfume masculino dulce y seductor, inspirado en Scandal Pour Homme de Jean Paul Gaultier. Eau de Parfum 100 ml."),
    ("odyssey-mandarin-sky", "dupe", "ARMAF ODYSSEY MANDARIN SKY EDP 100 ML", "Armaf", "Árabes Premium", "100 ml",
     ["Botella entera", "Familia: Oriental", "Masculino"], 137200,
     "Odyssey Mandarin Sky de Armaf es un masculino dulce y cítrico, con mandarina y caramelo, inspirado en Scandal Pour Homme de Jean Paul Gaultier. Edición limitada, Eau de Parfum 100 ml."),
    ("vulcan-feu", "dupe", "FRENCH AVENUE VULCAN FEU EDP 100 ML", "French Avenue", "Árabes Premium", "100 ml",
     ["Botella entera", "Familia: Frutal", "Unisex"], 185600,
     "Vulcan Feu de French Avenue es un perfume frutal y especiado, inspirado en God of Fire de Stéphane Humbert Lucas. Eau de Parfum 100 ml."),
    ("rayhaan-azul", "dupe", "RAYHAAN AZUL EDP 100 ML", "Rayhaan", "Árabes Premium", "100 ml",
     ["Botella entera", "Estilo: Fresco", "Familia: Fresca", "Masculino"], 180000,
     "Azul de Rayhaan es un masculino fresco, limpio y elegante, inspirado en Dior Homme Cologne. Eau de Parfum 100 ml."),
    ("club-de-nuit-intense-man", "dupe", "ARMAF CLUB DE NUIT INTENSE MAN EDT 105 ML", "Armaf", "Árabes Premium", "105 ml",
     ["Botella entera", "Familia: Frutal", "Masculino"], 290000,
     "Club de Nuit Intense Man de Armaf es el clásico frutal y ahumado, con limón, ananá y abedul, inspirado en Creed Aventus."),
    ("club-de-nuit-woman", "dupe", "ARMAF CLUB DE NUIT WOMAN EDP 105 ML", "Armaf", "Árabes Premium", "105 ml",
     ["Botella entera", "Estilo: Dulce floral", "Familia: Oriental", "Femenino"], 215000,
     "Club de Nuit Woman de Armaf es un oriental floral elegante, con cítricos, rosa, jazmín y pachulí, inspirado en Coco Mademoiselle de Chanel. Eau de Parfum 105 ml."),
    ("cedrus-blanc", "dupe", "RAYHAAN CEDRUS BLANC EDP 100 ML", "Rayhaan", "Árabes Premium", "100 ml",
     ["Botella entera", "Familia: Amaderada", "Unisex"], 285000,
     "Cedrus Blanc de Rayhaan es un amaderado blanco, cremoso y elegante, inspirado en Cedar Chic de Carolina Herrera. Eau de Parfum 100 ml."),
]

FOTO_DUPE = {
    "so-candid-pour-homme": "so-candid-pour-homme.jpg", "odyssey-mandarin-sky": "odyssey-mandarin-sky.jpg",
    "vulcan-feu": "vulcan-feu.png", "rayhaan-azul": "rayhaan-azul.png",
    "club-de-nuit-intense-man": "club-de-nuit-intense-man.jpg", "club-de-nuit-woman": "club-de-nuit-woman.png",
    "cedrus-blanc": "cedrus-blanc.png",
}


def foto_tienda(spec_img, recorte, blanquear, salida):
    s = {"imagen": spec_img}
    if recorte:
        s["recorte"] = recorte
    with tempfile.TemporaryDirectory() as tmp:
        ruta = cpf.preparar_foto(s, tmp)
        if blanquear:
            im = Image.open(ruta).convert("RGB")
            w, h = im.size
            for p in [(0, 0), (w - 1, 0), (0, h - 1), (w - 1, h - 1)]:
                ImageDraw.floodfill(im, p, (255, 255, 255), thresh=14)
            im.save(ruta)
        prod, ok = cp.cargar_producto(ruta)
    S = 1400
    lienzo = Image.new("RGBA", (S, S), (255, 255, 255, 255))
    if not ok:
        prod = prod.convert("RGBA")
    esc = min(S * 0.82 / prod.width, S * 0.82 / prod.height)
    p = prod.resize((int(prod.width * esc), int(prod.height * esc)), Image.LANCZOS)
    lienzo.alpha_composite(p, ((S - p.width) // 2, (S - p.height) // 2))
    lienzo.convert("RGB").save(salida, quality=92)


def notas_html(notas):
    return "<p><strong>Notas olfativas</strong></p><ul>" + "".join(
        f"<li><strong>{et}:</strong> {', '.join(ns)}.</li>" for et, ns in notas) + "</ul>"


def main():
    salida = []
    for slug, tipo_spec, titulo, marca, tipo, tam, tags, precio, desc in P:
        notas = None
        recorte = None
        blanquear = False
        if tipo_spec == "dupe":
            img = os.path.join(PIEZAS, "fotos", FOTO_DUPE[slug])
        else:
            sp = json.load(open(os.path.join(PIEZAS, "specs", f"{slug}.json"), encoding="utf-8"))
            img = os.path.normpath(os.path.join(PIEZAS, "specs", sp["imagen"]))
            recorte = sp.get("recorte")
            blanquear = sp.get("blanquear_fondo", False) or slug == "paradoxe-intense"
            notas = sp.get("notas")
        foto_tienda(img, recorte, blanquear, os.path.join(AQUI, f"{slug}.jpg"))
        total, cuota = cuotas(precio)
        arabe = tipo == "Árabes Premium"  # los árabes van sin cuotas
        pago = f"<p><strong>Precio:</strong> {gs(precio)} Gs</p>" if arabe else f"<p><strong>Precio contado:</strong> {gs(precio)} Gs<br><strong>En 2 cuotas:</strong> 2 pagos de {gs(cuota)} Gs (total {gs(total)} Gs, incluye 10% de interés)</p>"
        cuerpo = desc if desc.startswith("<strong>") else desc
        html = pago + f"<p>{cuerpo}</p>" + (notas_html(notas) if notas else "") + \
            "<p>Perfume 100% original. Envíos a todo Paraguay.</p>"
        opciones = [] if arabe else [{"name": "Forma de pago", "values": [{"name": "Contado"}, {"name": f"2 cuotas de {gs(cuota)} Gs"}]}]
        def var(pg, pr, sku):
            ov = [] if arabe else [{"optionName": "Forma de pago", "name": pg}]
            if tam:
                ov = [{"optionName": "Tamaño", "name": tam}] + ov
            return {"optionValues": ov, "price": str(pr), "sku": sku, "taxable": True, "inventoryPolicy": "DENY",
                    "inventoryItem": {"tracked": False, "requiresShipping": True}}
        if tam:
            opciones = [{"name": "Tamaño", "values": [{"name": tam}]}] + opciones
        base = slug + (("-" + tam.replace(" ", "")) if tam else "")
        salida.append({
            "slug": slug,
            "input": {
                "title": titulo, "vendor": marca, "productType": tipo, "tags": tags, "status": "ACTIVE",
                "descriptionHtml": html, "productOptions": opciones,
                "variants": [var("Contado", precio, base)] if arabe else
                            [var("Contado", precio, base + "-contado"),
                             var(f"2 cuotas de {gs(cuota)} Gs", total, base + "-2cuotas")],
            },
        })
    json.dump(salida, open(os.path.join(AQUI, "productos.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(len(salida), "productos")


if __name__ == "__main__":
    main()

// Textos, precios y colores del lanzamiento. Para cambiar un precio o un nombre, editá esto.
export const perfumes = [
  { id: "bloody-hot", nombre: "Bloody Hot!", precio: "Gs. 236.800", color: "#E8402A", foto: "productos/armaf-odyssey-bloody-hot.jpg" },
  { id: "ring-my-bell", nombre: "Ring My Bell", precio: "Gs. 236.400", color: "#36B83A", foto: "productos/armaf-odyssey-ring-my-bell.jpg" },
  { id: "jalapeach-o", nombre: "Jalapeach-O", precio: "Gs. 234.500", color: "#F39A1E", foto: "productos/armaf-odyssey-jalapeach-o.jpg" },
] as const;

export const textos = {
  intro: "Nuevo en Larese",
  eyebrow: "Armaf Odyssey",
  titulo: "Llegó la\nSpicy Collection",
  tarjetas: "Tres perfumes,\nun toque picante",
  web: "Elegí el tuyo\nen la web",
  frase1: "Comprá tus favoritos",
  frase2: "con un solo",
  frase2Destacado: "clic",
  web_url: "lareseparfums.com.py",
  pie: "100% originales · Envíos a todo Paraguay",
};

export const marca = {
  negro: "#141414",
  gris: "#6b6b6b",
  logo: "marca/logo-negro.png",
  logoProporcion: 1200 / 322,
  isotipo: "marca/isotipo-negro.png",
};

// Tramos de la grabación de la compra (en segundos)
export const tramos = {
  grilla: { desde: 1.0, hasta: 5.0 },
  ficha: { desde: 5.6, hasta: 11.0 },
};

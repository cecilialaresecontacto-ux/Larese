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
  tarjetas: "Los tres,\nya disponibles",
  pedido: "Así hacés\ntu pedido",
  bolsa: "Agregá\na la bolsa",
  datos: "Completá\ntus datos",
  entrega: "Datos\nde entrega",
  pago: "Envío\ny pago",
  frase1: "Finalizá tu pedido",
  frase2: "con un solo",
  frase2Destacado: "clic",
  web_url: "lareseparfums.com.py",
  pie: "100% originales · Envíos a todo Paraguay",
  contacto: "Te escribimos para\ncoordinar tu compra 🤍",
};

export const marca = {
  negro: "#141414",
  gris: "#6b6b6b",
  logo: "marca/logo-negro.png",
  logoProporcion: 1200 / 322,
  isotipo: "marca/isotipo-negro.png",
};

// La grabación (public/compra.mp4) corre sincronizada con la voz: la voz empieza en el segundo
// DESFASE_VOZ de la grabación, que es el segundo 0 del video.
export const DESFASE_VOZ = 0.6;

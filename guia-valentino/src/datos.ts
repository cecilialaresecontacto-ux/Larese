// Datos de cada perfume (sacados de la tienda). Para cambiar un texto o un precio, editá esto.
export type Perfume = {
  id: string;
  para: string;
  nombre: string[]; // renglones del nombre
  frasco: string;
  color: string; // color de fondo de su escena
  oscuro: string;
  huele: string;
  usalo: string;
  precio: string;
  precioNota: string;
  // segundos dentro de su escena en que la voz empieza a decir las notas y el "para…"
  tHuele: number;
  tUsalo: number;
};

export const perfumes: Perfume[] = [
  {
    id: "donna",
    para: "Para ella",
    nombre: ["Born in Roma", "Donna"],
    frasco: "recortes/donna.png",
    color: "#e8899f",
    oscuro: "#3a0f1c",
    huele: "Arándanos, jazmín y pimienta rosa, con fondo de almizcle",
    usalo: "Todos los días: floral frutal, moderno y urbano",
    precio: "Gs. 50.000",
    precioNota: "Desde · decant 3 ml",
    tHuele: 1.9,
    tUsalo: 4.85,
  },
  {
    id: "green-stravaganza",
    para: "Para ella",
    nombre: ["Born in Roma", "Green Stravaganza"],
    frasco: "recortes/green-stravaganza.png",
    color: "#9ccf4a",
    oscuro: "#14260a",
    huele: "Té ahumado, jazmín y vainilla",
    usalo: "Tarde y noche, cuando querés sorprender",
    precio: "Gs. 70.000",
    precioNota: "Desde · decant 5 ml",
    tHuele: 1.8,
    tUsalo: 4.35,
  },
  {
    id: "intense",
    para: "Para él",
    nombre: ["Born in Roma", "Uomo Intense"],
    frasco: "recortes/intense.png",
    color: "#b0476a",
    oscuro: "#100508",
    huele: "Vainilla, jengibre, lavanda y vetiver ahumado",
    usalo: "De noche, en otoño e invierno",
    precio: "Gs. 65.000",
    precioNota: "Desde · decant 3 ml",
    tHuele: 1.9,
    tUsalo: 3.65,
  },
  {
    id: "uomo-edt",
    para: "Para él",
    nombre: ["Valentino", "Uomo"],
    frasco: "recortes/uomo-edt.png",
    color: "#c69a6a",
    oscuro: "#1e1208",
    huele: "Avellana, chocolate y café, con fondo de cuero",
    usalo: "De noche y en invierno",
    precio: "Gs. 530.000",
    precioNota: "Eau de Toilette · 100 ml",
    tHuele: 1.6,
    tUsalo: 3.85,
  },
  {
    id: "yellow-dream",
    para: "Para él",
    nombre: ["Born in Roma", "Yellow Dream"],
    frasco: "recortes/yellow-dream.png",
    color: "#e6cf4f",
    oscuro: "#262008",
    huele: "Mandarina, ananá, lavanda y vainilla",
    usalo: "De día y con calor",
    precio: "Gs. 680.000",
    precioNota: "Eau de Toilette · 100 ml",
    tHuele: 1.4,
    tUsalo: 2.85,
  },
];

export const marca = {
  logo: "marca/logo-negro.png",
  logoProporcion: 1200 / 322,
  web: "lareseparfums.com.py",
  whatsapp: "WhatsApp 0972 736 002",
  pie: "100% originales · Envíos a todo Paraguay",
};

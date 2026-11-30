import { Video } from "@remotion/media";
import { AbsoluteFill, Img, interpolate, spring, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import { poppins } from "../fuentes";
import { DESFASE_VOZ, marca } from "../datos";
import { Estallido, Patron, neon } from "./efectos";
import { palabras } from "./subtitulos";

// Letras: Poppins fina (300) y semigruesa (600), en blanco con sombra suave
const SOMBRA = "0 6px 28px rgba(0,0,0,0.55), 0 2px 6px rgba(0,0,0,0.35)";

// achica la letra si la palabra es larga, para que entre en el ancho del video
const ajustar = (texto: string, tam: number) => {
  const renglon = Math.max(...texto.split("\n").map((r) => r.length));
  return Math.min(tam, 960 / (renglon * 0.68));
};

const ent = (frame: number, desde: number, dur = 8) =>
  interpolate(frame, [desde, desde + dur], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });

// Tu grabación de corrido, con zoom a la pantalla de la compu y un tono violeta-naranja como la referencia
export const Toma: React.FC<{ oscuro: number }> = ({ oscuro }) => {
  const { fps } = useVideoConfig();
  return (
    <AbsoluteFill style={{ backgroundColor: "#12051c" }}>
      <Video
        src={staticFile("compra.mp4")}
        trimBefore={Math.round(DESFASE_VOZ * fps)}
        muted
        style={{ width: "100%", height: "100%", objectFit: "cover", scale: "1.3", transformOrigin: "50% 24%" }}
      />
      <AbsoluteFill style={{ background: `linear-gradient(180deg, ${neon.violeta} 0%, #ff3fd4 45%, ${neon.naranja} 100%)`, mixBlendMode: "soft-light", opacity: 0.55 }} />
      <AbsoluteFill style={{ background: "radial-gradient(ellipse at 50% 40%, rgba(0,0,0,0) 40%, rgba(10,0,20,0.75) 100%)" }} />
      <AbsoluteFill style={{ backgroundColor: "#12051c", opacity: oscuro }} />
    </AbsoluteFill>
  );
};

// Título grande: renglón chico en cursiva de color + palabra enorme blanca con brillo
export const TituloGrande: React.FC<{
  desde: number;
  hasta: number;
  chico: string;
  grande: string;
  color?: string;
  y?: number;
  tam?: number;
  estallidos?: { color: string; x: number; y: number; tam: number; giro?: number }[];
}> = ({ desde, hasta, chico, grande, color = neon.lima, y = 760, tam = 230, estallidos = [] }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  if (frame < desde - 1 || frame > hasta + 6) return null;
  const e = spring({ frame: frame - desde, fps, config: { damping: 12, mass: 0.7 } });
  const sale = ent(frame, hasta, 6);
  return (
    <AbsoluteFill style={{ opacity: 1 - sale }}>
      {estallidos.map((s, i) => (
        <Estallido key={i} {...s} desde={desde + 2 + i * 3} />
      ))}
      <AbsoluteFill style={{ alignItems: "center", top: y }}>
        <div
          style={{
            fontFamily: poppins,
            fontWeight: 300,
            fontSize: 70,
            color: "white",
            textShadow: SOMBRA,
            opacity: ent(frame, desde, 6),
            translate: `${interpolate(ent(frame, desde, 10), [0, 1], [-60, 0])}px 0`,
            marginBottom: 4,
          }}
        >
          {chico}
        </div>
        <div
          style={{
            fontFamily: poppins,
            fontWeight: 600,
            fontSize: ajustar(grande, tam * 0.6),
            lineHeight: 1.02,
            letterSpacing: -2,
            color: "white",
            textAlign: "center",
            whiteSpace: "pre-line",
            maxWidth: 1000,
            textShadow: SOMBRA,
            scale: String(interpolate(e, [0, 1], [1.6, 1])),
            opacity: e,
          }}
        >
          {grande}
        </div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

// Subtítulos palabra por palabra (de a 3-4 palabras, la que se está diciendo en lima)
export const Subtitulos: React.FC<{ ocultar: [number, number][] }> = ({ ocultar }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const t = frame / fps;
  if (ocultar.some(([a, b]) => frame >= a && frame <= b)) return null;
  const i = palabras.findIndex((p) => t >= p.ini && t < p.fin + 0.25);
  if (i < 0) return null;
  const actual = palabras[i];
  // grupo de hasta 4 palabras de la misma frase
  const deFrase = palabras.map((p, k) => ({ ...p, k })).filter((p) => p.frase === actual.frase);
  const pos = deFrase.findIndex((p) => p.k === i);
  const inicio = Math.floor(pos / 4) * 4;
  const grupo = deFrase.slice(inicio, inicio + 4);
  return (
    <AbsoluteFill style={{ alignItems: "center", top: 1560 }}>
      <div style={{ display: "flex", gap: 22, flexWrap: "wrap", justifyContent: "center", width: 940 }}>
        {grupo.map((p) => {
          const dicha = t >= p.ini;
          const es = p.k === i;
          return (
            <span
              key={p.k}
              style={{
                fontFamily: poppins,
                fontWeight: es ? 600 : 300,
                fontSize: 64,
                color: "white",
                opacity: dicha ? 1 : 0.45,
                textShadow: SOMBRA,
                scale: es ? "1.1" : "1",
                display: "inline-block",
              }}
            >
              {p.texto}
            </span>
          );
        })}
      </div>
    </AbsoluteFill>
  );
};

// Corte rápido a un frasco: fondo de su color con la palabra repetida, nombre enorme DETRÁS del frasco
export const Corte: React.FC<{
  desde: number;
  hasta: number;
  frasco: string;
  color: string;
  oscuro: string;
  nombre: string;
  precio?: string;
  acercar?: boolean;
}> = ({ desde, hasta, frasco, color, oscuro, nombre, precio, acercar = false }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  if (frame < desde || frame >= hasta) return null;
  const f = frame - desde;
  const dur = hasta - desde;
  const e = spring({ frame: f, fps, config: { damping: 14, mass: 0.6 } });
  return (
    <AbsoluteFill style={{ background: `radial-gradient(circle at 50% 45%, ${color} 0%, ${oscuro} 55%, #0d0412 100%)` }}>
      <Patron palabra="SPICY" opacidad={0.16} />
      <Estallido color={neon.lima} x={190} y={430} tam={330} desde={desde + 1} />
      <Estallido color={neon.rosa} x={900} y={1350} tam={280} desde={desde + 4} rayos={7} giro={20} />
      {/* nombre enorme detrás del frasco */}
      <AbsoluteFill style={{ alignItems: "center", top: 250 }}>
        <div
          style={{
            fontFamily: poppins,
            fontWeight: 600,
            fontSize: ajustar(nombre, 150),
            letterSpacing: -2,
            color: "white",
            textShadow: SOMBRA,
            whiteSpace: "nowrap",
            scale: String(interpolate(e, [0, 1], [1.5, 1])),
            translate: `${interpolate(f, [0, dur], [40, -40])}px 0`,
          }}
        >
          {nombre}
        </div>
      </AbsoluteFill>
      <AbsoluteFill style={{ alignItems: "center", top: acercar ? 0 : 430 }}>
        <Img
          src={staticFile(frasco)}
          style={{
            height: acercar ? 1700 : 980,
            objectFit: "contain",
            filter: "drop-shadow(0 40px 60px rgba(0,0,0,0.55))",
            scale: String(interpolate(f, [0, dur], acercar ? [1.0, 1.25] : [1.1, 1.0])),
            rotate: `${interpolate(f, [0, dur], [-7, 4])}deg`,
            translate: acercar ? `0 ${interpolate(f, [0, dur], [380, 300])}px` : `0 ${interpolate(e, [0, 1], [300, 0])}px`,
            transformOrigin: "50% 100%",
          }}
        />
      </AbsoluteFill>
      {precio ? (
        <AbsoluteFill style={{ alignItems: "center", top: 1530 }}>
          <div
            style={{
              fontFamily: poppins,
              fontWeight: 300,
              fontSize: 84,
              color: "white",
              textShadow: SOMBRA,
              opacity: ent(f, 4, 6),
            }}
          >
            {precio}
          </div>
        </AbsoluteFill>
      ) : null}
    </AbsoluteFill>
  );
};

// Cierre: fondo violeta con SPICY repetido, logo blanco con brillo y los tres frascos
export const Cierre: React.FC<{ desde: number; frascos: string[] }> = ({ desde, frascos }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  if (frame < desde) return null;
  const f = frame - desde;
  const e = spring({ frame: f, fps, config: { damping: 13 } });
  return (
    <AbsoluteFill style={{ background: "radial-gradient(circle at 50% 40%, #4a1170 0%, #1a0628 60%, #0d0412 100%)", opacity: ent(f, 0, 6) }}>
      <Patron palabra="SPICY" opacidad={0.14} />
      <Estallido color={neon.lima} x={160} y={300} tam={260} desde={desde + 3} />
      <Estallido color={neon.rojo} x={930} y={520} tam={220} desde={desde + 6} rayos={7} />
      <AbsoluteFill style={{ alignItems: "center", top: 300 }}>
        <div
          style={{
            width: 700,
            height: 700 / marca.logoProporcion,
            backgroundColor: "white",
            WebkitMaskImage: `url(${staticFile(marca.logo)})`,
            WebkitMaskSize: "contain",
            WebkitMaskRepeat: "no-repeat",
            filter: "drop-shadow(0 6px 24px rgba(0,0,0,0.45))",
            scale: String(interpolate(e, [0, 1], [0.6, 1])),
            opacity: e,
          }}
        />
        <div style={{ fontFamily: poppins, fontWeight: 600, fontSize: 62, color: "white", marginTop: 50, textShadow: SOMBRA, opacity: ent(f, 10, 8) }}>
          lareseparfums.com.py
        </div>
        <div style={{ fontFamily: poppins, fontWeight: 300, fontSize: 40, color: "white", marginTop: 14, opacity: ent(f, 16, 8) }}>
          100% originales · Envíos a todo Paraguay
        </div>
      </AbsoluteFill>
      <AbsoluteFill style={{ flexDirection: "row", justifyContent: "center", alignItems: "flex-end", gap: 10, top: 0, paddingBottom: 170 }}>
        {frascos.map((fr, i) => {
          const s = spring({ frame: f - 6 - i * 5, fps, config: { damping: 11 } });
          return (
            <Img
              key={fr}
              src={staticFile(fr)}
              style={{
                height: i === 1 ? 640 : 560,
                objectFit: "contain",
                filter: "drop-shadow(0 30px 40px rgba(0,0,0,0.6))",
                translate: `0 ${interpolate(s, [0, 1], [500, 0])}px`,
                rotate: `${(i - 1) * 6}deg`,
              }}
            />
          );
        })}
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

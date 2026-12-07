import { AbsoluteFill, interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";
import { poppins } from "./fuentes";

// Estrellas siempre en grises (la dueña no las quiere de colores)
export const gris = { claro: "#e6e6e6", medio: "#b5b5b5", oscuro: "#8a8a8a" };

// Letras blancas con sombra suave
export const SOMBRA = "0 6px 28px rgba(0,0,0,0.5), 0 2px 6px rgba(0,0,0,0.35)";

export const ent = (frame: number, desde: number, dur = 8) =>
  interpolate(frame, [desde, desde + dur], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });

export const Estrella: React.FC<{ color: string; x: number; y: number; tam: number; desde: number; rayos?: number; giro?: number }> = ({
  color,
  x,
  y,
  tam,
  desde,
  rayos = 9,
  giro = 0,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  if (frame < desde) return null;
  const e = spring({ frame: frame - desde, fps, config: { damping: 9, mass: 0.6 } });
  const puntos: string[] = [];
  for (let i = 0; i < rayos * 2; i++) {
    const r = i % 2 === 0 ? 50 : 14;
    const a = (i / (rayos * 2)) * Math.PI * 2;
    puntos.push(`${50 + r * Math.cos(a)},${50 + r * Math.sin(a)}`);
  }
  return (
    <svg
      viewBox="0 0 100 100"
      style={{
        position: "absolute",
        left: x - tam / 2,
        top: y - tam / 2,
        width: tam,
        height: tam,
        scale: String(e),
        rotate: `${giro + interpolate(frame - desde, [0, 60], [-40, 15])}deg`,
        filter: "drop-shadow(0 6px 16px rgba(0,0,0,0.35))",
      }}
    >
      <polygon points={puntos.join(" ")} fill={color} />
    </svg>
  );
};

// Palabra repetida llenando el fondo, en Poppins semigruesa blanca y transparente
export const Patron: React.FC<{ palabra: string; opacidad?: number }> = ({ palabra, opacidad = 0.06 }) => {
  const frame = useCurrentFrame();
  return (
    <AbsoluteFill style={{ opacity: opacidad, overflow: "hidden" }}>
      {Array.from({ length: 12 }).map((_, i) => (
        <div
          key={i}
          style={{
            position: "absolute",
            top: -30 + i * 170,
            left: ((frame * (i % 2 === 0 ? 3 : -3)) % 500) - 500,
            whiteSpace: "nowrap",
            fontFamily: poppins,
            fontWeight: 600,
            fontSize: 150,
            lineHeight: 1.1,
            letterSpacing: -3,
            color: "white",
          }}
        >
          {(palabra + "  ").repeat(8)}
        </div>
      ))}
    </AbsoluteFill>
  );
};

export const Logo: React.FC<{ ancho: number; style?: React.CSSProperties; logo: string; proporcion: number }> = ({
  ancho,
  style,
  logo,
  proporcion,
}) => (
  <div
    style={{
      width: ancho,
      height: ancho / proporcion,
      backgroundColor: "white",
      WebkitMaskImage: `url(${logo})`,
      WebkitMaskSize: "contain",
      WebkitMaskRepeat: "no-repeat",
      filter: "drop-shadow(0 4px 14px rgba(0,0,0,0.4))",
      ...style,
    }}
  />
);

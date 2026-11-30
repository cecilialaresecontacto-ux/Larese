import { AbsoluteFill, interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";
import { poppins } from "../fuentes";

export const neon = { rosa: "#ff3fd4", violeta: "#a35bff", lima: "#c8ff2e", rojo: "#ff2e4d", naranja: "#ff8a1f" };

// Estrellas: en grises (la dueña no quiere estrellas de colores)
export const gris = { claro: "#e6e6e6", medio: "#b5b5b5", oscuro: "#8a8a8a" };

export const brillo = (color: string, fuerza = 1) =>
  [`0 0 ${8 * fuerza}px #fff`, `0 0 ${22 * fuerza}px ${color}`, `0 0 ${46 * fuerza}px ${color}`, `0 0 ${90 * fuerza}px ${color}`].join(", ");

// Estrella de rayos que entra de golpe girando
export const Estallido: React.FC<{ color: string; x: number; y: number; tam: number; desde: number; rayos?: number; giro?: number }> = ({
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
  const e = spring({ frame: frame - desde, fps, config: { damping: 9, mass: 0.6 } });
  if (frame < desde) return null;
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

// Palabra repetida en neón llenando el fondo, corriendo de costado
export const Patron: React.FC<{ palabra: string; opacidad?: number; colores?: string[] }> = ({
  palabra,
  opacidad = 1,
  colores = ["#ffffff"],
}) => {
  const frame = useCurrentFrame();
  const filas = 11;
  return (
    <AbsoluteFill style={{ opacity: opacidad, overflow: "hidden" }}>
      {Array.from({ length: filas }).map((_, i) => {
        const c = colores[i % colores.length];
        const dx = ((frame * (i % 2 === 0 ? 4 : -4)) % 400) - 400;
        return (
          <div
            key={i}
            style={{
              position: "absolute",
              top: -40 + i * 190,
              left: dx,
              whiteSpace: "nowrap",
              fontFamily: poppins,
              fontWeight: 600,
              fontSize: 170,
              lineHeight: 1.1,
              letterSpacing: -4,
              color: c,
            }}
          >
            {(palabra + " ").repeat(8)}
          </div>
        );
      })}
    </AbsoluteFill>
  );
};

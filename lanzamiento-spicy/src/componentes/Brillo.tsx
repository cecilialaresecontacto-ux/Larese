import { AbsoluteFill, interpolate, useCurrentFrame } from "remotion";
import { perfumes } from "../datos";

// Manchas de luz de los tres colores sobre fondo blanco, girando despacio detrás del contenido
export const Brillo: React.FC<{ x?: number; y?: number; tam?: number; intensidad?: number; colores?: string[] }> = ({
  x = 540,
  y = 960,
  tam = 760,
  intensidad = 0.55,
  colores = perfumes.map((p) => p.color),
}) => {
  const frame = useCurrentFrame();
  return (
    <AbsoluteFill style={{ pointerEvents: "none" }}>
      {colores.map((c, i) => {
        const ang = (frame / 90) * Math.PI * 0.6 + (i * Math.PI * 2) / colores.length;
        const r = tam * 0.16;
        const pulso = 1 + 0.06 * Math.sin(frame / 14 + i);
        return (
          <div
            key={c + i}
            style={{
              position: "absolute",
              left: x + Math.cos(ang) * r - (tam * pulso) / 2,
              top: y + Math.sin(ang) * r - (tam * pulso) / 2,
              width: tam * pulso,
              height: tam * pulso,
              borderRadius: "50%",
              background: `radial-gradient(circle, ${c} 0%, ${c}00 65%)`,
              opacity: intensidad,
              filter: "blur(40px)",
              mixBlendMode: "multiply",
            }}
          />
        );
      })}
    </AbsoluteFill>
  );
};

export const aparecer = (frame: number, desde: number, dur = 18) =>
  interpolate(frame, [desde, desde + dur], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });

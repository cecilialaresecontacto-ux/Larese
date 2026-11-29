import { AbsoluteFill, interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";
import { Brillo, aparecer } from "../componentes/Brillo";
import { Telefono } from "../componentes/Telefono";
import { marca } from "../datos";
import { poppins } from "../fuentes";

// Celular que entra girando en 3D, con texto arriba. lado = 1 entra desde la derecha, -1 desde la izquierda.
export const EscenaTelefono: React.FC<{
  eyebrow?: string;
  titulo: string;
  desde: number;
  hasta: number;
  velocidad?: number;
  lado?: 1 | -1;
}> = ({ eyebrow, titulo, desde, hasta, velocidad = 1, lado = 1 }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const e = spring({ frame: frame - 4, fps, config: { damping: 16, mass: 1.1 } });
  const flota = Math.sin(frame / 22);
  return (
    <AbsoluteFill style={{ backgroundColor: "white" }}>
      <Brillo y={1130} tam={980} intensidad={0.5} />
      <AbsoluteFill style={{ alignItems: "center", paddingTop: 150 }}>
        {eyebrow ? (
          <div
            style={{
              fontFamily: poppins,
              fontWeight: 600,
              fontSize: 38,
              letterSpacing: 9,
              textTransform: "uppercase",
              color: marca.gris,
              opacity: aparecer(frame, 6),
            }}
          >
            {eyebrow}
          </div>
        ) : null}
        <div
          style={{
            fontFamily: poppins,
            fontWeight: 700,
            fontSize: 88,
            lineHeight: 1.05,
            textAlign: "center",
            color: marca.negro,
            width: 900,
            whiteSpace: "pre-line",
            marginTop: 18,
            opacity: aparecer(frame, 10),
            translate: `0 ${interpolate(aparecer(frame, 10, 20), [0, 1], [40, 0])}px`,
          }}
        >
          {titulo}
        </div>
      </AbsoluteFill>
      <AbsoluteFill style={{ perspective: 1800, alignItems: "center", paddingTop: 560 }}>
        <div
          style={{
            transformStyle: "preserve-3d",
            transform: [
              `translateY(${interpolate(e, [0, 1], [700, 0])}px)`,
              `rotateY(${interpolate(e, [0, 1], [55 * lado, -7 * lado]) + flota * 3}deg)`,
              `rotateX(${interpolate(e, [0, 1], [25, 7])}deg)`,
              `rotateZ(${interpolate(e, [0, 1], [-18 * lado, -3 * lado])}deg)`,
            ].join(" "),
          }}
        >
          <Telefono desde={desde} hasta={hasta} velocidad={velocidad} />
        </div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

import { AbsoluteFill, interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";
import { Brillo, aparecer } from "../componentes/Brillo";
import { Telefono } from "../componentes/Telefono";
import { marca } from "../datos";
import { poppins } from "../fuentes";

// Celular que entra girando en 3D, con texto arriba. lado = 1 entra desde la derecha, -1 desde la izquierda.
// titulos: cada uno aparece en su frame (contado desde el inicio de la escena) y reemplaza al anterior
export const EscenaTelefono: React.FC<{
  eyebrow?: string;
  titulos: { frame: number; texto: string }[];
  desde: number;
  hasta: number;
  velocidad?: number;
  lado?: 1 | -1;
}> = ({ eyebrow, titulos, desde, hasta, velocidad = 1, lado = 1 }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const e = spring({ frame: frame - 4, fps, config: { damping: 16, mass: 1.1 } });
  const flota = Math.sin(frame / 22);
  return (
    <AbsoluteFill style={{ backgroundColor: "white" }}>
      <Brillo y={1120} tam={1150} intensidad={0.5} />
      <AbsoluteFill style={{ alignItems: "center", paddingTop: 120 }}>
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
        <div style={{ position: "relative", width: 900, height: 200, marginTop: 18 }}>
          {titulos.map((t, i) => {
            const fin = titulos[i + 1]?.frame ?? Infinity;
            const entra = aparecer(frame, t.frame, 12);
            const sale = fin === Infinity ? 0 : aparecer(frame, fin, 8);
            return (
              <div
                key={t.texto}
                style={{
                  position: "absolute",
                  inset: 0,
                  fontFamily: poppins,
                  fontWeight: 700,
                  fontSize: 88,
                  lineHeight: 1.05,
                  textAlign: "center",
                  color: marca.negro,
                  whiteSpace: "pre-line",
                  opacity: entra * (1 - sale),
                  translate: `0 ${interpolate(entra, [0, 1], [40, 0]) - sale * 30}px`,
                }}
              >
                {t.texto}
              </div>
            );
          })}
        </div>
      </AbsoluteFill>
      <AbsoluteFill style={{ perspective: 2200, alignItems: "center", paddingTop: 455 }}>
        <div
          style={{
            transformStyle: "preserve-3d",
            transform: [
              `translateY(${interpolate(e, [0, 1], [700, 0])}px)`,
              `rotateY(${interpolate(e, [0, 1], [50 * lado, -5 * lado]) + flota * 2}deg)`,
              `rotateX(${interpolate(e, [0, 1], [22, 4])}deg)`,
              `rotateZ(${interpolate(e, [0, 1], [-16 * lado, -2 * lado])}deg)`,
            ].join(" "),
          }}
        >
          <Telefono desde={desde} hasta={hasta} velocidad={velocidad} />
        </div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

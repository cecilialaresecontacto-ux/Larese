import { AbsoluteFill, Img, interpolate, spring, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import { Brillo, aparecer } from "../componentes/Brillo";
import { marca, perfumes, textos } from "../datos";
import { poppins } from "../fuentes";

const posiciones = [
  { x: 70, y: 500, giro: -5 },
  { x: 570, y: 590, giro: 4 },
  { x: 320, y: 1205, giro: -2 },
];

export const Tarjetas: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  return (
    <AbsoluteFill style={{ backgroundColor: "white" }}>
      <AbsoluteFill style={{ alignItems: "center", paddingTop: 150 }}>
        <div
          style={{
            fontFamily: poppins,
            fontWeight: 700,
            fontSize: 84,
            lineHeight: 1.05,
            textAlign: "center",
            color: marca.negro,
            width: 900,
            whiteSpace: "pre-line",
            opacity: aparecer(frame, 4),
            translate: `0 ${interpolate(aparecer(frame, 4, 20), [0, 1], [40, 0])}px`,
          }}
        >
          {textos.tarjetas}
        </div>
      </AbsoluteFill>
      {perfumes.map((p, i) => {
        const pos = posiciones[i];
        const e = spring({ frame: frame - 10 - i * 9, fps, config: { damping: 13, mass: 0.9 } });
        const flota = Math.sin(frame / 20 + i * 1.7) * 10;
        return (
          <div key={p.id} style={{ position: "absolute", left: pos.x, top: pos.y }}>
            <Brillo x={220} y={280} tam={620} intensidad={0.45 * e} colores={[p.color]} />
            <div
              style={{
                position: "relative",
                width: 440,
                borderRadius: 40,
                background: "white",
                boxShadow: `0 40px 90px rgba(0,0,0,0.16), 0 0 0 1px rgba(0,0,0,0.04)`,
                overflow: "hidden",
                opacity: e,
                translate: `0 ${interpolate(e, [0, 1], [260, 0]) + flota}px`,
                rotate: `${pos.giro * e}deg`,
                scale: String(interpolate(e, [0, 1], [0.8, 1])),
              }}
            >
              <Img src={staticFile(p.foto)} style={{ width: 440, height: 400, objectFit: "contain", background: "white" }} />
              <div style={{ padding: "6px 30px 30px", fontFamily: poppins }}>
                <div style={{ fontWeight: 700, fontSize: 42, color: marca.negro }}>{p.nombre}</div>
                <div style={{ display: "flex", alignItems: "center", gap: 14, marginTop: 6 }}>
                  <div style={{ width: 18, height: 18, borderRadius: 9, background: p.color }} />
                  <div style={{ fontWeight: 500, fontSize: 36, color: marca.gris }}>{p.precio}</div>
                </div>
              </div>
            </div>
          </div>
        );
      })}
    </AbsoluteFill>
  );
};

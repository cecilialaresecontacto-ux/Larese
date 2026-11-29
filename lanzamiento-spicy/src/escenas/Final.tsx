import { AbsoluteFill, Img, interpolate, spring, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import { Brillo, aparecer } from "../componentes/Brillo";
import { marca, textos } from "../datos";
import { poppins } from "../fuentes";

export const Final: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const e = spring({ frame: frame - 4, fps, config: { damping: 14 } });
  const ancho = 660;
  return (
    <AbsoluteFill style={{ backgroundColor: "white", justifyContent: "center", alignItems: "center" }}>
      <Brillo tam={interpolate(frame, [0, 30], [400, 1000], { extrapolateRight: "clamp" })} intensidad={0.5} />
      <Img
        src={staticFile(marca.logo)}
        style={{ width: ancho, height: ancho / marca.logoProporcion, opacity: e, scale: String(interpolate(e, [0, 1], [0.7, 1])) }}
      />
      <div
        style={{
          fontFamily: poppins,
          fontWeight: 600,
          fontSize: 50,
          color: marca.negro,
          marginTop: 70,
          opacity: aparecer(frame, 20),
          translate: `0 ${interpolate(aparecer(frame, 20), [0, 1], [30, 0])}px`,
        }}
      >
        {textos.web_url}
      </div>
      <div style={{ fontFamily: poppins, fontWeight: 400, fontSize: 36, color: marca.gris, marginTop: 18, opacity: aparecer(frame, 30) }}>
        {textos.pie}
      </div>
      <div
        style={{
          fontFamily: poppins,
          fontWeight: 600,
          fontSize: 46,
          lineHeight: 1.2,
          textAlign: "center",
          color: marca.negro,
          marginTop: 90,
          width: 860,
          whiteSpace: "pre-line",
          opacity: aparecer(frame, 50),
          translate: `0 ${interpolate(aparecer(frame, 50), [0, 1], [30, 0])}px`,
        }}
      >
        {textos.contacto}
      </div>
    </AbsoluteFill>
  );
};

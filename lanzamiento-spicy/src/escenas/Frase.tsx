import { AbsoluteFill, interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";
import { Brillo, aparecer } from "../componentes/Brillo";
import { marca, perfumes, textos } from "../datos";
import { playfair, poppins } from "../fuentes";

export const Frase: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const clic = spring({ frame: frame - 12, fps, config: { damping: 10 } });
  const onda = interpolate(frame, [16, 40], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  return (
    <AbsoluteFill style={{ backgroundColor: "white", justifyContent: "center", alignItems: "center" }}>
      <Brillo tam={820} intensidad={0.45} />
      <div
        style={{
          fontFamily: poppins,
          fontWeight: 600,
          fontSize: 84,
          color: marca.negro,
          opacity: aparecer(frame, 0, 8),
          translate: `0 ${interpolate(aparecer(frame, 0, 10), [0, 1], [40, 0])}px`,
        }}
      >
        {textos.frase1}
      </div>
      <div style={{ display: "flex", alignItems: "baseline", gap: 26, marginTop: 10, opacity: aparecer(frame, 6, 10) }}>
        <span style={{ fontFamily: poppins, fontWeight: 600, fontSize: 84, color: marca.negro }}>{textos.frase2}</span>
        <span style={{ position: "relative", display: "inline-block" }}>
          <span
            style={{
              fontFamily: playfair,
              fontStyle: "italic",
              fontSize: 140,
              color: perfumes[0].color,
              display: "inline-block",
              scale: String(interpolate(clic, [0, 1], [0.3, 1])),
              opacity: clic,
            }}
          >
            {textos.frase2Destacado}
          </span>
          {/* onda del clic */}
          <span
            style={{
              position: "absolute",
              left: "50%",
              top: "55%",
              width: 260,
              height: 260,
              marginLeft: -130,
              marginTop: -130,
              borderRadius: "50%",
              border: `5px solid ${perfumes[0].color}`,
              scale: String(interpolate(onda, [0, 1], [0.2, 1.6])),
              opacity: interpolate(onda, [0, 0.1, 1], [0, 0.8, 0]),
            }}
          />
        </span>
      </div>
    </AbsoluteFill>
  );
};

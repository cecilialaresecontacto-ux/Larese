import { AbsoluteFill, Img, interpolate, spring, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import { Brillo, aparecer } from "../componentes/Brillo";
import { Telefono } from "../componentes/Telefono";
import { marca, perfumes } from "../datos";
import { playfair, poppins } from "../fuentes";

// El celular entra girando, se agranda hasta ocupar toda la pantalla y la grabación sigue de corrido.
// Los textos aparecen abajo, sobre la zona del teclado, para no tapar la web.
// Todos los frames de este archivo se cuentan desde el inicio de la escena.

type Titulo = { frame: number; texto: string };

const ESCALA_PANTALLA = 1.65; // tamaño del celular cuando ocupa toda la pantalla (tapa los bordes)

const Titulos: React.FC<{ titulos: Titulo[]; hasta: number }> = ({ titulos, hasta }) => {
  const frame = useCurrentFrame();
  return (
    <AbsoluteFill style={{ alignItems: "center", top: 1270 }}>
      {titulos.map((t, i) => {
        if (!t.texto) return null;
        const fin = titulos[i + 1]?.frame ?? hasta;
        // el anterior sale en 6 frames y recién ahí entra el nuevo, para que no se encimen
        const entra = aparecer(frame, t.frame + (i > 0 ? 4 : 0), 10);
        const sale = aparecer(frame, fin - 2, 6);
        return (
          <div
            key={t.texto}
            style={{
              position: "absolute",
              padding: "22px 46px",
              borderRadius: 40,
              background: "rgba(255,255,255,0.96)",
              boxShadow: "0 24px 60px rgba(0,0,0,0.22)",
              fontFamily: poppins,
              fontWeight: 700,
              fontSize: 72,
              lineHeight: 1.08,
              textAlign: "center",
              color: marca.negro,
              whiteSpace: "pre-line",
              opacity: entra * (1 - sale),
              translate: `0 ${interpolate(entra, [0, 1], [40, 0]) - sale * 30}px`,
              scale: String(interpolate(entra, [0, 1], [0.92, 1])),
            }}
          >
            {t.texto}
          </div>
        );
      })}
    </AbsoluteFill>
  );
};

const FilaTarjetas: React.FC<{ desde: number; hasta: number }> = ({ desde, hasta }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const sale = aparecer(frame, hasta - 8, 8);
  return (
    <AbsoluteFill style={{ top: 1500, flexDirection: "row", justifyContent: "center", gap: 22 }}>
      {perfumes.map((p, i) => {
        const e = spring({ frame: frame - desde - i * 7, fps, config: { damping: 13, mass: 0.8 } });
        return (
          <div
            key={p.id}
            style={{
              width: 310,
              height: 330,
              borderRadius: 30,
              background: "white",
              boxShadow: "0 24px 60px rgba(0,0,0,0.25)",
              overflow: "hidden",
              opacity: e * (1 - sale),
              translate: `0 ${interpolate(e, [0, 1], [200, 0]) + sale * 60}px`,
              rotate: `${(i - 1) * 3 * e}deg`,
            }}
          >
            <Img src={staticFile(p.foto)} style={{ width: 310, height: 220, objectFit: "contain", background: "white" }} />
            <div style={{ padding: "4px 20px", fontFamily: poppins }}>
              <div style={{ fontWeight: 700, fontSize: 32, color: marca.negro }}>{p.nombre}</div>
              <div style={{ display: "flex", alignItems: "center", gap: 10, marginTop: 2 }}>
                <div style={{ width: 14, height: 14, borderRadius: 7, background: p.color }} />
                <div style={{ fontWeight: 500, fontSize: 27, color: marca.gris }}>{p.precio}</div>
              </div>
            </div>
          </div>
        );
      })}
    </AbsoluteFill>
  );
};

const Clic: React.FC<{ desde: number; linea1: string; linea2: string; destacado: string }> = ({ desde, linea1, linea2, destacado }) => {
  const frame = useCurrentFrame() - desde;
  const { fps } = useVideoConfig();
  if (frame < 0) return null;
  const caja = spring({ frame, fps, config: { damping: 15 } });
  const clic = spring({ frame: frame - 10, fps, config: { damping: 10 } });
  const onda = interpolate(frame, [14, 38], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  return (
    <AbsoluteFill style={{ alignItems: "center", top: 1250 }}>
      <div
        style={{
          padding: "34px 56px 30px",
          borderRadius: 48,
          background: "rgba(255,255,255,0.97)",
          boxShadow: "0 30px 70px rgba(0,0,0,0.25)",
          textAlign: "center",
          opacity: caja,
          scale: String(interpolate(caja, [0, 1], [0.85, 1])),
        }}
      >
        <div style={{ fontFamily: poppins, fontWeight: 700, fontSize: 72, color: marca.negro }}>{linea1}</div>
        <div style={{ display: "flex", alignItems: "baseline", justifyContent: "center", gap: 22 }}>
          <span style={{ fontFamily: poppins, fontWeight: 600, fontSize: 64, color: marca.negro }}>{linea2}</span>
          <span style={{ position: "relative", display: "inline-block" }}>
            <span
              style={{
                fontFamily: playfair,
                fontStyle: "italic",
                fontSize: 118,
                color: perfumes[0].color,
                display: "inline-block",
                scale: String(interpolate(clic, [0, 1], [0.3, 1])),
                opacity: clic,
              }}
            >
              {destacado}
            </span>
            <span
              style={{
                position: "absolute",
                left: "50%",
                top: "55%",
                width: 220,
                height: 220,
                marginLeft: -110,
                marginTop: -110,
                borderRadius: "50%",
                border: `5px solid ${perfumes[0].color}`,
                scale: String(interpolate(onda, [0, 1], [0.2, 1.6])),
                opacity: interpolate(onda, [0, 0.1, 1], [0, 0.8, 0]),
              }}
            />
          </span>
        </div>
      </div>
    </AbsoluteFill>
  );
};

export const Pantalla: React.FC<{
  desde: number; // segundo de la grabación en que arranca la escena
  hasta: number;
  duracion: number;
  titulos: Titulo[];
  tarjetas: { desde: number; hasta: number };
  clic: { desde: number; linea1: string; linea2: string; destacado: string };
}> = ({ desde, hasta, duracion, titulos, tarjetas, clic }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const e = spring({ frame, fps, config: { damping: 16, mass: 1 } });
  const z = spring({ frame: frame - 16, fps, config: { damping: 20, mass: 1.1 } });
  // centro del celular: 455 (arriba) + 1317 / 2 (alto) = 1113,5; centro de la pantalla: 960
  return (
    <AbsoluteFill style={{ backgroundColor: "white" }}>
      <Brillo y={1120} tam={1150} intensidad={0.5 * (1 - z)} />
      <AbsoluteFill style={{ perspective: 2200, alignItems: "center", paddingTop: 455 }}>
        <div
          style={{
            transformStyle: "preserve-3d",
            transform: [
              `translateY(${interpolate(e, [0, 1], [700, 0]) + interpolate(z, [0, 1], [0, 960 - 1113.5])}px)`,
              `rotateY(${interpolate(e, [0, 1], [50, -5]) * (1 - z)}deg)`,
              `rotateX(${interpolate(e, [0, 1], [22, 4]) * (1 - z)}deg)`,
              `rotateZ(${interpolate(e, [0, 1], [-16, -2]) * (1 - z)}deg)`,
              `scale(${interpolate(z, [0, 1], [1, ESCALA_PANTALLA])})`,
            ].join(" "),
          }}
        >
          <Telefono desde={desde} hasta={hasta} />
        </div>
      </AbsoluteFill>
      <Titulos titulos={titulos} hasta={duracion} />
      <FilaTarjetas desde={tarjetas.desde} hasta={tarjetas.hasta} />
      <Clic {...clic} />
    </AbsoluteFill>
  );
};

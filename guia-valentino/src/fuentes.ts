import { loadFont } from "@remotion/fonts";
import { staticFile } from "remotion";

// Poppins (Google Fonts, licencia OFL): fina (300) y semigruesa (600), como pidió la dueña
export const poppins = "Poppins";
for (const peso of ["300", "400", "600"]) {
  loadFont({ family: poppins, url: staticFile(`fuentes/Poppins-${peso}.woff2`), weight: peso });
}

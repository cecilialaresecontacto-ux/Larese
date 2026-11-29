import { loadFont } from "@remotion/fonts";
import { staticFile } from "remotion";

// Poppins (Google Fonts, licencia OFL) y Playfair Display Italic (OFL), guardadas en public/fuentes
// para que el render no dependa de internet
export const poppins = "Poppins";
export const playfair = "Playfair Display";

for (const peso of ["300", "400", "500", "600", "700"]) {
  loadFont({ family: poppins, url: staticFile(`fuentes/Poppins-${peso}.woff2`), weight: peso });
}
loadFont({ family: playfair, url: staticFile("fuentes/PlayfairDisplay-Italic.woff"), style: "italic", weight: "400" });

import { loadFont } from "@remotion/fonts";
import { staticFile } from "remotion";

// Poppins, Playfair Display Italic y Anton (Google Fonts, licencia OFL), guardadas en public/fuentes
// para que el render no dependa de internet
export const poppins = "Poppins";
export const playfair = "Playfair Display";
export const anton = "Anton";

for (const peso of ["300", "400", "500", "600", "700"]) {
  loadFont({ family: poppins, url: staticFile(`fuentes/Poppins-${peso}.woff2`), weight: peso });
}
loadFont({ family: playfair, url: staticFile("fuentes/PlayfairDisplay-Italic.woff"), style: "italic", weight: "400" });
loadFont({ family: anton, url: staticFile("fuentes/Anton-Regular.woff2"), weight: "400" });

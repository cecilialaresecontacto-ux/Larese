// Renderiza escena.html a PNG 1080x1920.
// Uso: node render.js frasco.png logo.png salida.png
const { chromium } = require('playwright');
const fs = require('fs');
const path = require('path');

const dataUrl = f => 'data:image/png;base64,' + fs.readFileSync(f).toString('base64');

(async () => {
  const [frasco, logo, salida] = process.argv.slice(2);
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 1080, height: 1920 }, deviceScaleFactor: 1 });
  await page.addInitScript(([f, l]) => { window.FRASCO = f; window.LOGO = l; }, [dataUrl(frasco), dataUrl(logo)]);
  await page.goto('file://' + path.resolve(__dirname, 'escena.html'));
  await page.waitForFunction(() => window.LISTO === true, null, { timeout: 60000 });
  const b64 = await page.evaluate(() => document.getElementById('c').toDataURL('image/png').split(',')[1]);
  fs.writeFileSync(salida, Buffer.from(b64, 'base64'));
  await browser.close();
})();

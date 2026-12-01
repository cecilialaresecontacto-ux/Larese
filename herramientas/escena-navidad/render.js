// Renderiza escena.html a PNG 1080x1920.
// Uso: node render.js frasco.png logo.png salida.png [tema.json]
const { chromium } = require('playwright');
const fs = require('fs');
const path = require('path');

const dataUrl = f => 'data:image/png;base64,' + fs.readFileSync(f).toString('base64');

(async () => {
  const [frasco, logo, salida, tema] = process.argv.slice(2);
  const T = tema ? JSON.parse(fs.readFileSync(tema, 'utf8')) : {};
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 1080, height: 1920 }, deviceScaleFactor: 1 });
  await page.addInitScript(([f, l, t]) => { window.FRASCO = f; window.LOGO = l; window.TEMA = t; }, [dataUrl(frasco), dataUrl(logo), T]);
  await page.goto('file://' + path.resolve(__dirname, 'escena.html'));
  await page.waitForFunction(() => window.LISTO === true, null, { timeout: 60000 });
  const b64 = await page.evaluate(() => document.getElementById('c').toDataURL('image/png').split(',')[1]);
  fs.writeFileSync(salida, Buffer.from(b64, 'base64'));
  await browser.close();
})();

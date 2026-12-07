// Convertit chaque SVG du dossier en PNG transparent à sa taille exacte (300 dpi).
// Usage : node render_impression.js <dossier>
const { chromium } = require('playwright');
const fs = require('fs'); const path = require('path');
const dir = process.argv[2];
(async () => {
  const b = await chromium.launch();
  const p = await b.newPage({ deviceScaleFactor: 1 });
  for (const f of fs.readdirSync(dir).filter((x) => x.endsWith('.svg')).sort()) {
    const svg = fs.readFileSync(path.join(dir, f), 'utf8');
    const w = +svg.match(/width="(\d+)"/)[1]; const h = +svg.match(/height="(\d+)"/)[1];
    await p.setViewportSize({ width: w, height: h });
    await p.setContent(`<html><body style="margin:0;background:transparent">${svg}</body></html>`);
    await p.screenshot({ path: path.join(dir, f.replace('.svg', '.png')), omitBackground: true, clip: { x: 0, y: 0, width: w, height: h } });
    console.log(f, w + 'x' + h);
  }
  await b.close();
})();

// Rend les textures 3D (PNG transparents) : node render_textures3d.js <dossier>
const { chromium } = require('playwright');
const path = require('path'); const fs = require('fs');
const dir = process.argv[2];
(async () => {
  const b = await chromium.launch();
  for (const f of fs.readdirSync(dir).filter(n => /^olave-3d-.*\.html$/.test(n))) {
    const p = await b.newPage({ viewport: { width: 1800, height: 1100 }, deviceScaleFactor: 1 });
    await p.goto('file://' + path.join(dir, f));
    await p.waitForFunction(() => window.__ready === true, null, { timeout: 15000 });
    await p.waitForTimeout(150);
    const { w, h } = await p.evaluate(() => ({ w: document.body.offsetWidth, h: document.body.offsetHeight }));
    await p.screenshot({ path: path.join(dir, f.replace('.html', '.png')), omitBackground: true, clip: { x: 0, y: 0, width: w, height: h } });
    await p.close();
  }
  await b.close(); console.log('ok');
})();

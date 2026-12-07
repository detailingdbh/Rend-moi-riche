const { chromium } = require('playwright');
const fs = require('fs'); const path = require('path');
const [inDir, outDir, scale] = [process.argv[2], process.argv[3], +(process.argv[4] || 2)];
fs.mkdirSync(outDir, { recursive: true });
(async () => {
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 1080, height: 1350 }, deviceScaleFactor: scale });
  for (const f of fs.readdirSync(inDir).filter((x) => x.endsWith('.html')).sort()) {
    await p.goto('file://' + path.join(inDir, f));
    await p.waitForFunction(() => window.__ready === true, null, { timeout: 15000 });
    const missing = await p.evaluate(() => [...document.fonts].filter((x) => x.status !== 'loaded').map((x) => x.family + ' ' + x.weight + ' ' + x.status));
    await p.waitForTimeout(150);
    await p.screenshot({ path: path.join(outDir, f.replace('.html', '.png')) });
    console.log(f, 'fonts not loaded:', JSON.stringify(missing.slice(0, 4)));
  }
  await b.close();
})();

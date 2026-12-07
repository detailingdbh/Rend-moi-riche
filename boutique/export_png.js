const { chromium } = require('playwright'); const fs = require('fs'); const path = require('path');
const [inDir, outDir] = [process.argv[2], process.argv[3]];
(async () => {
  const b = await chromium.launch(); const p = await b.newPage({ deviceScaleFactor: 1 });
  for (const f of fs.readdirSync(inDir).filter((x) => x.endsWith('.svg'))) {
    const svg = fs.readFileSync(path.join(inDir, f), 'utf8');
    const [, , , w, h] = svg.match(/viewBox="([-\d.]+) ([-\d.]+) ([\d.]+) ([\d.]+)"/).map(Number);
    const W = 3000, H = Math.round(W * h / w);
    await p.setViewportSize({ width: W, height: H });
    await p.setContent(`<html><body style="margin:0;background:transparent">${svg.replace('<svg ', `<svg width="${W}" height="${H}" `)}</body></html>`);
    await p.screenshot({ path: path.join(outDir, f.replace('.svg', '.png')), omitBackground: true });
  }
  await b.close();
})();

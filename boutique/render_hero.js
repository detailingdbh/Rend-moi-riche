const { chromium } = require('playwright');
const path = require('path');
const [dir] = [process.argv[2]];
(async () => {
  const b = await chromium.launch();
  for (const [f, w, h, s] of [['olave-hero-bureau-v2', 1440, 800, 2], ['olave-hero-mobile-v2', 720, 960, 1.5]]) {
    const p = await b.newPage({ viewport: { width: w, height: h }, deviceScaleFactor: s });
    await p.goto('file://' + path.join(dir, f + '.html'));
    await p.waitForFunction(() => window.__ready === true, null, { timeout: 15000 });
    await p.waitForTimeout(200);
    await p.screenshot({ path: path.join(dir, f + '.jpg'), type: 'jpeg', quality: 88 });
    await p.close();
  }
  await b.close(); console.log('ok');
})();

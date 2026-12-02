const { chromium } = require('playwright'); const path = require('path');
(async () => { const b = await chromium.launch({ args: ['--allow-file-access-from-files'] }); const p = await b.newPage({ viewport: { width: 1080, height: 1920 } });
  await p.goto('file://' + path.join(__dirname, 'board.html')); await p.evaluate(() => window.ready);
  for (let n = 0; n <= 8; n++) { await p.evaluate(n => draw(n, 'ov'), n); console.log('frame', n + 1, 'overlay px on head:', await p.evaluate(() => window.HIT)); }
  await b.close(); })();

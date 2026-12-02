const { chromium } = require('playwright'); const path = require('path');
(async () => { const b = await chromium.launch({ args: ['--allow-file-access-from-files'] }); const p = await b.newPage({ viewport: { width: 1080, height: 1920 } });
  p.on('pageerror', e => console.error('ERR', e.message));
  await p.goto('file://' + path.join(__dirname, 'scene.html')); await p.evaluate(() => window.ready);
  let worst = 0, at = 0; for (let f = 0; f < 21.6 * 30; f += 2) { const n = await p.evaluate(t => render(t, true), f / 30); if (n > worst) { worst = n; at = f / 30; } }
  console.log('max overlay px on head:', worst, 'at', at.toFixed(2)); await b.close(); })();

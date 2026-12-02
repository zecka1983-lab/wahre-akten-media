const { chromium } = require('playwright'); const path = require('path');
(async () => { const b = await chromium.launch({ args: ['--allow-file-access-from-files'] }); const p = await b.newPage({ viewport: { width: 1080, height: 1920 } });
  await p.goto('file://' + path.join(__dirname, 'scene.html')); await p.evaluate(() => window.ready);
  for (const t of [34.0, 44.3, 56.0]) { const hb = await p.evaluate(async t => { await prepare(t); render(t, true); const h = HEAD; render(t); const c = document.getElementById('c').getContext('2d'); c.strokeStyle = '#0f0'; c.lineWidth = 6; if (h) c.strokeRect(h[0], h[1], h[2] - h[0], h[3] - h[1]); return h; }, t); console.log(t, hb); await p.screenshot({ path: `dbg_${t}.jpg` }); }
  await b.close(); })();

const { chromium } = require('playwright'); const path = require('path');
(async () => { const b = await chromium.launch({ args: ['--allow-file-access-from-files'] }); const p = await b.newPage({ viewport: { width: 1080, height: 1920 } });
  p.on('pageerror', e => console.error('ERR', e.message));
  await p.goto('file://' + path.join(__dirname, 'scene.html')); await p.evaluate(() => window.ready);
  const dur = await p.evaluate(() => D.duration); const bad = [];
  for (let f = 0; f < dur * 30; f += 3) { const t = f / 30; const n = await p.evaluate(async t => { await prepare(t); return render(t, true); }, t); if (n > 0) bad.push(t.toFixed(2) + ':' + n); }
  console.log('frames with overlay on head:', bad.length, bad.slice(0, 40).join(' ')); await b.close(); })();

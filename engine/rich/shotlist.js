const { chromium } = require('playwright'); const path = require('path');
(async () => {const b = await chromium.launch({ args: ['--allow-file-access-from-files'] }); const p = await b.newPage({ viewport: { width: 1080, height: 1920 } });
  await p.goto('file://' + path.join(__dirname, 'scene.html')); await p.evaluate(() => window.ready);
  const ts = await p.evaluate(() => { render(0); const out = []; for (let i = 0; i < SHOTS.length - 1; i++) { const a = SHOTS[i].t, b2 = Math.min(SHOTS[i + 1].t, TL.duration); out.push((a + 0.12).toFixed(2), (b2 - 0.06).toFixed(2)); } return out; });
  console.log(ts.join(',')); await b.close();})();

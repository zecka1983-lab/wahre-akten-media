const { chromium } = require('playwright'); const path = require('path');
(async () => {
  const b = await chromium.launch({ args: ['--allow-file-access-from-files'] }); const p = await b.newPage({ viewport: { width: 1080, height: 1920 } });
  await p.goto('file://' + path.join(__dirname, 'scene.html')); await p.evaluate(() => window.ready);
  const res = await p.evaluate(() => {
    const bad = {}; const SAFE = { l: 60, r: 1020, t: 170, b: 1440 };
    for (let f = 0; f <= TL.duration * 30; f++) {
      const t = f / 30; render(t); const n = window.CUR_SHOT; const bx = FACE_BOX[n]; if (!bx || !FACES[n]) continue;
      const [x, y, w, h] = bx; const out = [];
      if (x < SAFE.l) out.push('left ' + Math.round(x)); if (x + w > SAFE.r) out.push('right ' + Math.round(x + w));
      if (y < SAFE.t) out.push('top ' + Math.round(y)); if (y + h > SAFE.b) out.push('bottom ' + Math.round(y + h));
      if (out.length) { const k = n + ' ' + out.map(s => s.split(' ')[0]).join('+'); (bad[k] = bad[k] || []).push(t.toFixed(2) + ':' + out.join(',')); }
    }
    return bad;
  });
  const keys = Object.keys(res); if (!keys.length) console.log('ALL FACES INSIDE SAFE AREA');
  for (const k of keys) console.log(k, res[k].length, 'frames, e.g.', res[k][0], res[k][res[k].length - 1]);
  await b.close();
})();

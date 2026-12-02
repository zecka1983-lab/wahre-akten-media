const { chromium } = require('playwright'); const path = require('path'); const fs = require('fs');
(async () => { const b = await chromium.launch({ args: ['--allow-file-access-from-files'] }); const p = await b.newPage({ viewport: { width: 1080, height: 1920 } });
  p.on('pageerror', e => console.error(e.message));
  await p.goto('file://' + path.join(__dirname, 'board.html')); await p.evaluate(() => window.ready); fs.mkdirSync('board', { recursive: true });
  for (let n = 0; n <= 8; n++) { await p.evaluate(([n,q]) => draw(n,q), [n, !!process.env.QA]); await p.screenshot({ path: `board/${n}.jpg`, type: 'jpeg', quality: 88 }); }
  await b.close(); })();

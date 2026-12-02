// usage: node render.js collect                -> tiles.txt
//        node render.js still t1,t2,...        -> stills/t.jpg
//        node render.js video [fps] [t0] [t1]  -> frames piped to ffmpeg -> video_noaudio.mp4
const { chromium } = require('playwright');
const { spawn } = require('child_process');
const fs = require('fs'), path = require('path');
const P = __dirname;
(async () => {
  const mode = process.argv[2];
  const browser = await chromium.launch({ args: ['--allow-file-access-from-files'] });
  const page = await browser.newPage({ viewport: { width: 1080, height: 1920 }, deviceScaleFactor: 1 });
  page.on('console', m => console.log('[page]', m.text()));
  page.on('pageerror', e => { console.error('[pageerror]', e.message); });
  await page.goto('file://' + path.join(P, 'scene.html') + '?src=' + (process.env.SRC || 'tiles_sat'));
  await page.evaluate(() => window.ready);
  if (mode === 'collect') {
    const list = await page.evaluate(() => collect(30));
    fs.writeFileSync(path.join(P, 'tiles.txt'), list.join('\n'));
    console.log('tiles_sat', list.length);
  } else if (mode === 'still') {
    fs.mkdirSync(path.join(P, 'stills_' + (process.env.SRC || 'tiles_sat')), { recursive: true });
    for (const t of process.argv[3].split(',').map(Number)) {
      await page.evaluate(async t => { await prepare(t); render(t); }, t);
      await page.screenshot({ path: path.join(P, 'stills_' + (process.env.SRC || 'tiles_sat'), `${t.toFixed(2)}.jpg`), type: 'jpeg', quality: 85 });
    }
  } else if (mode === 'video') {
    const fps = Number(process.argv[4] || 30);
    const dur = await page.evaluate(() => TL.duration);
    const t0 = Number(process.argv[5] || 0), t1 = Number(process.argv[6] || dur);
    const out = path.join(P, process.argv[3] || 'video_noaudio.mp4');
    const ff = spawn('ffmpeg', ['-v', 'error', '-y', '-f', 'image2pipe', '-framerate', String(fps), '-c:v', 'mjpeg', '-i', '-',
      '-c:v', 'libx264', '-preset', 'medium', '-crf', '17', '-pix_fmt', 'yuv420p', '-r', String(fps), out], { stdio: ['pipe', 'inherit', 'inherit'] });
    const n = Math.round((t1 - t0) * fps); const st = Date.now();
    for (let f = 0; f < n; f++) {
      const t = t0 + f / fps;
      await page.evaluate(async t => { await prepare(t); render(t); }, t);
      const buf = await page.screenshot({ type: 'jpeg', quality: 95 });
      if (!ff.stdin.write(buf)) await new Promise(r => ff.stdin.once('drain', r));
      if (f % 150 === 0) console.log(`frame ${f}/${n} ${((Date.now() - st) / 1000).toFixed(0)}s`);
    }
    ff.stdin.end(); await new Promise(r => ff.on('close', r));
    console.log('done', out, ((Date.now() - st) / 1000).toFixed(0) + 's');
  }
  await browser.close();
})();

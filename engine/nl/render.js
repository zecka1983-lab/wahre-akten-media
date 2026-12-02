// usage: node render.js still t1,t2,...        -> stills/t.jpg
//        node render.js video out.mp4 [t0] [t1] -> frames piped to ffmpeg
const { chromium } = require('playwright');
const { spawn } = require('child_process');
const fs = require('fs'), path = require('path');
const P = __dirname; const MODE = process.env.MODE || 'h';
(async () => {
  const mode = process.argv[2];
  const browser = await chromium.launch({ args: ['--allow-file-access-from-files'] });
  const page = await browser.newPage({ viewport: { width: MODE==='h'?1920:1080, height: MODE==='h'?1080:1920 }, deviceScaleFactor: 1 });
  page.on('pageerror', e => console.error('[pageerror]', e.message));
  await page.goto('file://' + path.join(P, 'scene.html') + '?mode=' + MODE + '&data=' + (process.env.DATA || 'data.js'));
  await page.evaluate(() => window.ready);
  const shot = async t => { await page.evaluate(async t => { await prepare(t); render(t); }, t); return page.screenshot({ type: 'jpeg', quality: 92 }); };
  if (mode === 'still') {
    fs.mkdirSync(path.join(P, 'stills'), { recursive: true });
    for (const t of process.argv[3].split(',').map(Number)) fs.writeFileSync(path.join(P, 'stills', `${t.toFixed(2)}.jpg`), await shot(t));
  } else {
    const dur = await page.evaluate(() => D.duration);
    const out = path.join(P, process.argv[3] || 'video_noaudio.mp4');
    const t0 = Number(process.argv[4] || 0), t1 = Number(process.argv[5] || dur);
    const ff = spawn('ffmpeg', ['-v', 'error', '-y', '-f', 'image2pipe', '-framerate', '30', '-c:v', 'mjpeg', '-i', '-',
      '-c:v', 'libx264', '-preset', 'medium', '-crf', '16', '-pix_fmt', 'yuv420p', '-r', '30', out], { stdio: ['pipe', 'inherit', 'inherit'] });
    const st = Date.now();
    for (let f = Math.round(t0 * 30); f < Math.round(t1 * 30); f++) {
      const buf = await shot(f / 30);
      if (!ff.stdin.write(buf)) await new Promise(r => ff.stdin.once('drain', r));
    }
    ff.stdin.end(); await new Promise(r => ff.on('close', r));
    console.log('done', out, Math.round((Date.now() - st) / 1000) + 's');
  }
  await browser.close();
})();

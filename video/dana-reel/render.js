// node render.js V out.mp4 | node render.js V outdir stills t1,t2,...   (also writes <out>.sfx.json)
const { chromium } = require('playwright'); const { spawn } = require('child_process'); const path = require('path'); const fs = require('fs');
(async () => {
  const [V, out, mode, ts] = process.argv.slice(2); const FPS = 30;
  const b = await chromium.launch(); const pg = await b.newPage({ viewport: { width: 1080, height: 1920 }, deviceScaleFactor: 1 });
  pg.on('pageerror', e => console.log('ERR', e.message));
  await pg.goto('file://' + path.join(__dirname, process.env.PAGE || 'reel.html'), { waitUntil: 'networkidle' });
  await pg.evaluate(() => document.fonts.ready);
  const meta = await pg.evaluate(() => ({ DUR: window.DUR, BPM: window.BPM, SFX: window.SFX }));
  if (mode === 'stills') {
    for (const t of ts.split(',').map(Number)) { await pg.evaluate(async t => { await window.renderAt(t); }, t); await pg.screenshot({ path: path.join(out, `v${V}-${t}.jpg`), type: 'jpeg', quality: 80 }); }
    await b.close(); return;
  }
  fs.writeFileSync(out + '.sfx.json', JSON.stringify(meta));
  const ff = spawn('ffmpeg', ['-y', '-loglevel', 'error', '-f', 'image2pipe', '-framerate', String(FPS), '-i', '-', '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '17', '-preset', 'fast', out], { stdio: ['pipe', 'inherit', 'inherit'] });
  for (let i = 0; i < FPS * meta.DUR; i++) {
    await pg.evaluate(async t => { await window.renderAt(t); }, i / FPS);
    const buf = await pg.screenshot({ type: 'jpeg', quality: 92 });
    if (!ff.stdin.write(buf)) await new Promise(r => ff.stdin.once('drain', r));
  }
  ff.stdin.end(); await new Promise(r => ff.on('close', r)); await b.close(); console.log('done', out);
})();

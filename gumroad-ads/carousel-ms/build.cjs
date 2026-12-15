// Renders every slide of carousel.html to its own silent 1080x1080 MP4 (30 fps)
// and writes the sound-effect timings to events.json for make_audio.py.
// Usage:
//   node gumroad-ads/carousel-ms/build.cjs out/            -> out/silent/slide-01.mp4 ... + out/events.json
//   node gumroad-ads/carousel-ms/build.cjs out/ stills 0.5 3 5.5   -> PNG stills of every slide at those seconds
const { chromium } = require('playwright');
const { spawn } = require('child_process');
const path = require('path');
const fs = require('fs');

const FPS = 30;
const HTML = path.join(__dirname, 'carousel.html');
const [outDir, mode, ...times] = process.argv.slice(2);
if (!outDir) { console.error('usage: build.cjs outDir [stills t1 t2 ...]'); process.exit(1); }

async function open(page, n) {
  await page.goto('file://' + HTML + `?still&slide=${n}`, { waitUntil: 'networkidle' });
  await page.evaluate(() => document.fonts.ready);
  await page.waitForFunction(() => [...document.querySelectorAll('.cover')].every(d => true) && [...document.images].every(i => i.complete));
  return page.evaluate(() => ({ duration: window.DURATION, events: window.EVENTS, total: window.SLIDE_COUNT }));
}

(async () => {
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 1080, height: 1080 }, deviceScaleFactor: 1 });
  const first = await open(page, 1);
  const meta = [];
  for (let n = 1; n <= first.total; n++) {
    const info = await open(page, n);
    const id = String(n).padStart(2, '0');
    meta.push({ slide: n, duration: info.duration, events: info.events });
    if (mode === 'stills') {
      fs.mkdirSync(path.join(outDir, 'stills'), { recursive: true });
      for (const t of times) {
        await page.evaluate(x => render(x), Math.min(Number(t), info.duration - 0.01));
        await page.screenshot({ path: path.join(outDir, 'stills', `s${id}-t${t}.png`) });
      }
      continue;
    }
    fs.mkdirSync(path.join(outDir, 'silent'), { recursive: true });
    const out = path.join(outDir, 'silent', `slide-${id}.mp4`);
    const ff = spawn('ffmpeg', ['-y', '-loglevel', 'error', '-f', 'image2pipe', '-framerate', String(FPS), '-i', '-',
      '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-preset', 'medium', '-crf', '19', '-r', String(FPS), '-movflags', '+faststart', out],
      { stdio: ['pipe', 'inherit', 'inherit'] });
    const frames = Math.round(info.duration * FPS);
    for (let f = 0; f < frames; f++) {
      await page.evaluate(x => render(x), f / FPS);
      const buf = await page.screenshot({ type: 'jpeg', quality: 93 });
      if (!ff.stdin.write(buf)) await new Promise(r => ff.stdin.once('drain', r));
    }
    ff.stdin.end();
    await new Promise((res, rej) => ff.on('close', c => c === 0 ? res() : rej(new Error('ffmpeg exit ' + c))));
    console.log(`slide ${n}: ${frames} frames, ${info.duration}s`);
  }
  fs.mkdirSync(outDir, { recursive: true });
  fs.writeFileSync(path.join(outDir, 'events.json'), JSON.stringify(meta, null, 1));
  await browser.close();
})();

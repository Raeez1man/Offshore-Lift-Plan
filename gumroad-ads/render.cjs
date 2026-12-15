// Turns an ad.html into a 1080x1920 MP4 (or still PNGs) using the browser and ffmpeg.
// Usage:
//   node gumroad-ads/render.cjs gumroad-ads/payday-sorted/ad.html out.mp4
//   node gumroad-ads/render.cjs gumroad-ads/payday-sorted/ad.html stills/ 1 5 9 12 15   (PNG at those seconds)
const { chromium } = require('playwright');
const { spawn } = require('child_process');
const path = require('path');
const fs = require('fs');

const FPS = 30;
const [html, out, ...times] = process.argv.slice(2);
if (!html || !out) { console.error('usage: render.cjs ad.html out.mp4 | outdir/ seconds...'); process.exit(1); }

(async () => {
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 1080, height: 1920 }, deviceScaleFactor: 1 });
  await page.goto('file://' + path.resolve(html) + '?still', { waitUntil: 'networkidle' });
  await page.evaluate(() => document.fonts.ready);
  await page.waitForFunction(() => [...document.images].every(i => i.complete));

  if (times.length) {
    fs.mkdirSync(out, { recursive: true });
    for (const t of times) {
      await page.evaluate(x => render(x), Number(t));
      await page.screenshot({ path: path.join(out, `t${t}.png`) });
    }
  } else {
    const duration = await page.evaluate(() => window.DURATION);
    const ff = spawn('ffmpeg', ['-y', '-loglevel', 'error', '-f', 'image2pipe', '-framerate', String(FPS), '-i', '-',
      '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-preset', 'medium', '-crf', '20', '-movflags', '+faststart', out],
      { stdio: ['pipe', 'inherit', 'inherit'] });
    const total = Math.round(duration * FPS);
    for (let f = 0; f < total; f++) {
      await page.evaluate(x => render(x), f / FPS);
      const buf = await page.screenshot({ type: 'jpeg', quality: 92 });
      if (!ff.stdin.write(buf)) await new Promise(r => ff.stdin.once('drain', r));
    }
    ff.stdin.end();
    await new Promise((res, rej) => ff.on('close', c => c === 0 ? res() : rej(new Error('ffmpeg exit ' + c))));
    console.log(`wrote ${out}: ${total} frames, ${duration}s`);
  }
  await browser.close();
})();

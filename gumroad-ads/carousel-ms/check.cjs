// Layout check for every slide: text inside the frame, no text under the robot
// (at any frame), and no two text blocks overlapping.
const { chromium } = require('playwright');
const path = require('path');
const HTML = process.env.CAROUSEL || path.join(__dirname, 'carousel.html');

(async () => {
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 1080, height: 1080 } });
  let problems = 0;
  for (let n = 1; n <= 9; n++) {
    await page.goto('file://' + HTML + `?still&slide=${n}`, { waitUntil: 'networkidle' });
    await page.evaluate(() => document.fonts.ready);
    const res = await page.evaluate(() => {
      const issues = [];
      const D = window.DURATION, FPS = 30;
      const sel = '.w, .chip, .tchip, .label, .hand, .serif:not(.coin), .cover, .coin, #bubble, #content div[style*="font-weight:600"]';
      const rect = e => e.getBoundingClientRect();
      const visible = e => { let o = 1, x = e; while (x && x !== document.body) { o *= parseFloat(getComputedStyle(x).opacity); x = x.parentElement; } return o > 0.05; };
      const hit = (a, b, pad = 0) => a.left < b.right + pad && a.right > b.left - pad && a.top < b.bottom + pad && a.bottom > b.top - pad;
      const robotBox = () => { const r = document.querySelector('#robot').getBoundingClientRect(); return { left:r.left + 10, right:r.right - 10, top:r.top + 8, bottom:r.bottom - 10 }; };
      // 1) every frame: robot vs visible elements
      for (let f = 0; f < Math.round(D * FPS); f++) {
        render(f / FPS);
        const rb = robotBox();
        for (const e of document.querySelectorAll('#content ' + sel.split(', ').join(', #content '))) {
          if (!visible(e)) continue;
          if (e.id === 'bubble') continue;   // the bubble belongs to the robot
          const r = rect(e); if (!r.width) continue;
          if (hit(r, rb)) { issues.push(`t=${(f/FPS).toFixed(2)} robot touches "${(e.textContent || e.className).slice(0, 30)}"`); break; }
        }
        if (issues.length > 3) break;
      }
      // 2) final layout (all visible, robot resting)
      render(D - 1.0);
      const els = [...document.querySelectorAll('#content .w, #content .chip, #content .tchip, #content .label, #content .hand, #content .cover, #content .coin, #content > div > div')]
        .filter(e => rect(e).width > 0);
      for (const e of els) {
        const r = rect(e);
        if (r.left < 20 || r.right > 1060 || r.top < 20 || r.bottom > 1060) issues.push(`outside frame: "${(e.textContent || e.className).slice(0, 30)}" ${Math.round(r.left)},${Math.round(r.top)},${Math.round(r.right)},${Math.round(r.bottom)}`);
      }
      // text blocks overlapping each other (words in the same line are siblings and are skipped)
      const blocks = [...document.querySelectorAll('#content > div')].filter(e => rect(e).width > 0 && e.textContent.trim());
      for (let i = 0; i < blocks.length; i++) for (let j = i + 1; j < blocks.length; j++) {
        const a = blocks[i], b = blocks[j];
        if (a.contains(b) || b.contains(a)) continue;
        if (a.classList.contains('coin') || b.classList.contains('coin')) continue;   // the price coin sits on the cover corner by design
        // compare the real text lines, not the full-width containers
        const ra = [...a.querySelectorAll('.w, .chip, .tchip, div, span')].concat([a]).filter(x => x.textContent.trim()).map(rect);
        const rbs = [...b.querySelectorAll('.w, .chip, .tchip, div, span')].concat([b]).filter(x => x.textContent.trim()).map(rect);
        const tight = x => ({ left:x.left, right:x.right, top:x.top + 4, bottom:x.bottom - 4 });
        if (ra.some(x => rbs.some(y => hit(tight(x), tight(y)) && x.width < 1000 && y.width < 1000)))
          issues.push(`overlap: "${a.textContent.trim().slice(0, 25)}" / "${b.textContent.trim().slice(0, 25)}"`);
      }
      return { D, issues };
    });
    const ok = res.issues.length === 0;
    if (!ok) problems++;
    console.log(`slide ${n} (${res.D}s): ${ok ? 'OK' : res.issues.join(' | ')}`);
  }
  await browser.close();
  process.exit(problems ? 1 : 0);
})();

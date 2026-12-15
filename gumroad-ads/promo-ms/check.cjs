// Layout check for promo.html (every 3rd frame): text inside the frame, robot and hands never
// on text or books, subtitles never on other text.
const { chromium } = require('playwright');
const path = require('path');
const HTML = process.env.PROMO || path.join(__dirname, 'promo.html');

(async () => {
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 1080, height: 1920 } });
  await page.goto('file://' + HTML + '?still', { waitUntil: 'networkidle' });
  await page.evaluate(() => document.fonts.ready);
  const issues = await page.evaluate(() => {
    const out = [], seen = new Set();
    const note = (key, msg) => { if (!seen.has(key)) { seen.add(key); out.push(msg); } };
    const op = e => { let o = 1, x = e; while (x && x !== document.body) { o *= parseFloat(getComputedStyle(x).opacity); x = x.parentElement; } return o; };
    const R = e => e.getBoundingClientRect();
    const hit = (a, b) => a.left < b.right && a.right > b.left && a.top < b.bottom && a.bottom > b.top;
    const shrink = (r, d) => ({ left:r.left + d, right:r.right - d, top:r.top + d, bottom:r.bottom - d });
    const name = e => (e.textContent || e.className || e.id).trim().slice(0, 28);
    for (let f = 0; f < Math.round(DURATION * 30); f += 3) {
      const t = f / 30; render(t);
      const texts = [...document.querySelectorAll('.scene .w, .scene .chip, .scene .tchip, .scene .label, .scene .foot > div, .scene .coin, #subIn, #url, #brand')]
        .filter(e => op(e) > 0.05 && R(e).width > 0);
      const books = [...document.querySelectorAll('.scene .card, .scene .gcover')].filter(e => op(e) > 0.05);
      const bot = [shrink(R(document.getElementById('robot')), 14), R(document.getElementById('handL')), R(document.getElementById('handR')), R(document.getElementById('ptrL'))];
      const pIn = op(document.getElementById('ptrL')) > 0.05;
      for (const e of texts) {
        const r = R(e);
        if (r.left < 24 || r.right > 1056 || r.top < 24 || r.bottom > 1896) note('frame' + name(e), `t=${t.toFixed(1)} outside frame: "${name(e)}"`);
        for (const [k, b] of bot.entries()) { if (k === 3 && !pIn) continue; if (b.left > 1080 || b.right < 0) continue;
          if (hit(r, b)) note('bot' + name(e), `t=${t.toFixed(1)} robot/hand touches "${name(e)}"`); }
      }
      for (const e of books) for (const [k, b] of bot.entries()) { if (k === 3 && !pIn) continue; if (hit(shrink(R(e), 4), b)) note('book' + k, `t=${t.toFixed(1)} robot/hand touches a book`); }
      const sub = document.getElementById('subIn');
      if (op(sub) > 0.05) for (const e of texts.concat(books)) {
        if (e === sub || sub.contains(e) || e.id === 'url' || e.id === 'brand') continue;
        if (hit(shrink(R(sub), 2), shrink(R(e), 4))) note('sub' + name(e), `t=${t.toFixed(1)} subtitle overlaps "${name(e)}"`);
      }
      // text blocks of the active scene against each other
      const blocks = [...document.querySelectorAll('.scene .chip, .scene .tchip, .scene .foot > div, .scene .label')].filter(e => op(e) > 0.05);
      for (let i = 0; i < blocks.length; i++) for (let j = i + 1; j < blocks.length; j++)
        if (hit(shrink(R(blocks[i]), 3), shrink(R(blocks[j]), 3))) note('ov' + name(blocks[i]) + name(blocks[j]), `t=${t.toFixed(1)} overlap "${name(blocks[i])}" / "${name(blocks[j])}"`);
    }
    return out;
  });
  console.log(issues.length ? issues.join('\n') : 'OK: no problems found');
  await browser.close();
  process.exit(issues.length ? 1 : 0);
})();

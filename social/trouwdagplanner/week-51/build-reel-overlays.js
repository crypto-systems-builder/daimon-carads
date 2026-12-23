// Renders the text overlays (1080x1920, transparent) for the week 51 Reel. Run: node build-reel-overlays.js <outdir>
const { chromium } = require('playwright');
const path = require('path');
const OUT = process.argv[2] || path.join(__dirname, 'reel-overlays');
const CSS = `
@import url('https://fonts.googleapis.com/css2?family=Cormorant+Garamond:wght@500;600;700&family=Inter:wght@400;500;600&display=swap');
*{box-sizing:border-box;margin:0;padding:0}
html,body{background:transparent}
body{width:1080px;height:1920px;font-family:Inter,Arial,sans-serif;color:#faf7ef;overflow:hidden;position:relative}
.edge{position:absolute;left:0;right:0;top:940px;height:82px;background:linear-gradient(180deg,rgba(47,87,51,0) 0%,rgba(47,87,51,1) 100%)}
.panel{position:absolute;left:0;right:0;top:1020px;bottom:0;background:#2f5733}
.kick{position:absolute;left:72px;top:250px;font-size:30px;letter-spacing:.14em;text-transform:uppercase;color:#e3b54f;font-weight:600;background:rgba(20,38,22,.75);padding:12px 22px;border-radius:40px}
.credit{position:absolute;right:72px;top:262px;font-size:22px;opacity:.8;text-shadow:0 1px 6px rgba(0,0,0,.6)}
.mark{position:absolute;left:72px;top:1580px;font-family:'Cormorant Garamond',Georgia,serif;font-size:40px;font-weight:600;opacity:.85}
.t{position:absolute;left:72px;right:72px;top:1060px;height:480px}
h1{font-family:'Cormorant Garamond',Georgia,serif;font-weight:600;font-size:100px;line-height:1.02;margin-bottom:22px}
h1 b{color:#e3b54f;font-weight:600}
p{font-size:52px;line-height:1.32}
.src{position:absolute;left:0;right:0;bottom:0;font-size:26px;line-height:1.35;opacity:.75}
.cta{display:inline-block;background:#c08a1a;color:#fff;border-radius:60px;padding:24px 40px;font-size:44px;font-weight:600;margin-top:30px}
`;
const base = `<div class="edge"></div><div class="panel"></div><div class="kick">De droom</div><div class="credit">Video: Pexels</div><div class="mark">Trouwdagplanner</div>`;
const texts = [
  `<h1>Trouwjurk uitzoeken?</h1><p>Begin eerder dan je denkt. Een jurk wordt meestal op bestelling gemaakt.</p>`,
  `<h1><b>9 tot 12 maanden</b> vooraf</h1><p>beginnen met passen. Dat raden bruidsmodezaken aan.</p><div class="src">Bron: Bruidsmode van Os, veelgestelde vragen (2026). Voorbeeld van één winkel.</div>`,
  `<h1><b>4 tot 6 maanden</b> levertijd</h1><p>Zo lang duurt een bestelde jurk meestal.</p><div class="src">Bron: Mariage Bruidsmode, veelgestelde vragen (2026). Voorbeeld van één winkel.</div>`,
  `<h1><b>6 tot 8 weken</b> vermaken</h1><p>Dat komt er daarna nog bij.</p><div class="src">Bron: Atelier Speksnijder, wanneer een trouwjurk kopen (2026). Voorbeeld van één winkel.</div>`,
  `<h1>En het pak?</h1><p>De levertijd verschilt per winkel en per soort pak. Vraag ernaar bij het eerste bezoek.</p>`,
  `<h1>Lees de hele gids</h1><p>Gratis, met richtprijzen en vijf vragen voor de winkel.</p><div><span class="cta">trouwdagplanner.com/gidsen</span></div>`,
];
const CHECK = () => {
  const issues = [];
  const box = document.querySelector('.t').getBoundingClientRect();
  const src = document.querySelector('.src');
  const limit = src ? src.getBoundingClientRect().top - 10 : box.bottom;
  document.querySelectorAll('.t h1,.t p,.t .cta').forEach((el) => {
    const r = el.getBoundingClientRect();
    if (r.right > 1080 - 60 || r.left < 60) issues.push('x-overflow: ' + el.textContent.slice(0, 30));
    if (r.bottom > limit) issues.push(`y-overflow (${Math.round(r.bottom)} > ${Math.round(limit)}): ` + el.textContent.slice(0, 30));
  });
  return issues;
};
(async () => {
  require('fs').mkdirSync(OUT, { recursive: true });
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 1080, height: 1920 }, deviceScaleFactor: 1 });
  const shoot = async (body, file) => {
    await page.setContent(`<!doctype html><html lang="nl"><head><meta charset="utf-8"><style>${CSS}</style></head><body>${body}</body></html>`, { waitUntil: 'networkidle' });
    await page.evaluate(() => document.fonts.ready);
    await page.screenshot({ path: path.join(OUT, file), omitBackground: true });
  };
  await shoot(base, 'base.png');
  let bad = 0;
  for (let i = 0; i < texts.length; i++) {
    await shoot(`<div class="t">${texts[i]}</div>`, `text${i + 1}.png`);
    const issues = await page.evaluate(CHECK);
    if (issues.length) { bad++; console.log(`text${i + 1}:`, issues.join(' | ')); }
  }
  await browser.close();
  console.log(bad ? `LAYOUT ISSUES on ${bad} overlay(s)` : 'overlay layout check: OK');
})();

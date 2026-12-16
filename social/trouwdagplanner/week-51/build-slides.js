// Renders the week 51 carousel slides (1080x1350) for Trouwdagplanner.
// Run: node build-slides.js   (needs Playwright, preinstalled in the cloud container)
// Same house style as week 49. Photos: Pexels (free licence), no people. App crops: demo wedding, no names.
const { chromium } = require('playwright');
const fs = require('fs');
const path = require('path');

const OUT = __dirname;
const data = (dir, f, mime) => `data:${mime};base64,` + fs.readFileSync(path.join(__dirname, dir, f)).toString('base64');
const shot = (f) => data('crops', f, 'image/png');
const photo = (f) => data('photos', f, 'image/jpeg');

const CSS = `
@import url('https://fonts.googleapis.com/css2?family=Cormorant+Garamond:wght@500;600;700&family=Inter:wght@400;500;600&display=swap');
*{box-sizing:border-box;margin:0;padding:0}
body{width:1080px;height:1350px;font-family:Inter,Arial,sans-serif;color:#22301f;background:#faf7ef;overflow:hidden}
.s{position:relative;width:1080px;height:1350px;padding:100px 96px 120px;display:flex;flex-direction:column}
.dark{background:#2f5733;color:#faf7ef}
.kick{font-size:30px;letter-spacing:.14em;text-transform:uppercase;color:#c08a1a;font-weight:600;margin-bottom:34px}
.dark .kick,.ph .kick{color:#e3b54f}
h1{font-family:'Cormorant Garamond',Georgia,serif;font-weight:600;font-size:118px;line-height:1.02}
h2{font-family:'Cormorant Garamond',Georgia,serif;font-weight:600;font-size:96px;line-height:1.05;margin-bottom:44px}
p{font-size:52px;line-height:1.4;margin-bottom:32px}
.big{font-size:54px}
.src{position:absolute;left:96px;right:96px;bottom:112px;font-size:28px;line-height:1.4;opacity:.7}
.foot{position:absolute;left:96px;right:96px;bottom:48px;display:flex;justify-content:space-between;font-size:26px;opacity:.75;z-index:3}
.mark{font-family:'Cormorant Garamond',Georgia,serif;font-size:34px;font-weight:600}
.spacer{flex:1}
.cta{display:inline-block;background:#c08a1a;color:#fff;border-radius:60px;padding:26px 44px;font-size:38px;font-weight:600;margin-top:20px}
ul{list-style:none}
li{font-size:50px;line-height:1.3;margin-bottom:30px;padding-left:60px;position:relative}
li:before{content:'';position:absolute;left:0;top:22px;width:24px;height:24px;border-radius:50%;background:#c08a1a}
li b{color:#c08a1a;font-weight:600}
.dark li b{color:#e3b54f}
/* app screenshot slides: body text stays 52px, shot 940px wide */
.withshot h2{font-size:80px;margin-bottom:18px}
.withshot p{font-size:52px;line-height:1.35}
.shot{position:absolute;left:70px;top:430px;width:940px;height:810px;object-fit:cover;object-position:top;border-radius:32px;box-shadow:0 24px 60px rgba(0,0,0,.18)}
.shot.short{height:438px;top:540px}
/* photo slides: full-bleed photo, dark green fade under the text, cream type */
.ph{color:#faf7ef;background:#1f3a22}
.ph .bg{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;z-index:0}
.ph .fade{position:absolute;inset:0;z-index:1;background:linear-gradient(180deg,rgba(20,38,22,.55) 0%,rgba(20,38,22,.1) 18%,rgba(20,38,22,.2) 32%,rgba(20,38,22,.9) 52%,rgba(20,38,22,.96) 100%)}
.ph .in{position:relative;z-index:2;display:flex;flex-direction:column;height:100%}
.ph .kick{align-self:flex-start;background:rgba(20,38,22,.75);padding:12px 22px;border-radius:40px}
.ph .credit{position:absolute;right:96px;top:40px;font-size:22px;opacity:.75;z-index:2;color:#faf7ef}
.season{display:flex;gap:28px;margin-bottom:46px}
.season .tag{flex:none;width:250px;font-family:'Cormorant Garamond',Georgia,serif;font-size:64px;font-weight:600;color:#c08a1a;line-height:1.1}
.season .fl{font-size:50px;line-height:1.35}
.price{display:flex;justify-content:space-between;align-items:baseline;border-bottom:2px solid #e3ddcc;padding:22px 0}
.price .l{font-size:44px;line-height:1.3;max-width:560px}
.price .l small{display:block;font-size:30px;opacity:.7}
.price .v{font-family:'Cormorant Garamond',Georgia,serif;font-size:72px;font-weight:600;color:#c08a1a;white-space:nowrap}
`;

const foot = (i, n) => `<div class="foot"><span class="mark">Trouwdagplanner</span><span>${i} / ${n}</span></div>`;
const phSlide = (img, inner) => `<div class="s ph"><img class="bg" src="${photo(img)}"><div class="fade"></div><div class="credit">Foto: Pexels</div><div class="in">${inner}</div></div>`;

const posts = {
  // P1 (Sat 19 Dec, pillar De droom, guide trouwjurk-trouwpak-kosten-levertijd) is a Reel: see build-reel.py.

  // P2 · Sun 20 Dec · pillar Plannen zonder stress · guide: trouwen-gemeente-wettelijke-stappen
  'p2-trouwen-gemeente': [
    `<div class="s dark"><div class="kick">Plannen zonder stress</div><h1>Trouwen bij de gemeente: wat kost het?</h1><div class="spacer"></div><p class="big">De prijs hangt af van de gemeente en van de dag. En wat moet er voor de wet geregeld zijn?</p></div>`,
    `<div class="s"><h2>Gemiddeld in 2026</h2><div class="price"><div class="l">Maandag t/m donderdag</div><div class="v">€ 497,99</div></div><div class="price"><div class="l">Vrijdag</div><div class="v">€ 517,09</div></div><div class="price"><div class="l">Zaterdag</div><div class="v">€ 812,84</div></div><div class="price"><div class="l">Zondag</div><div class="v">€ 977,78</div></div><p style="margin-top:36px;font-size:44px">Voor een uitgebreide ceremonie in het gemeentehuis.</p><div class="src">Bron: ThePerfectWedding.nl, onderzoek naar de tarieven van alle 342 gemeenten (2026). Prijzen verschillen sterk per gemeente.</div></div>`,
    `<div class="s"><h2>Gratis trouwen kan ook</h2><p>Elke gemeente moet tijden aanbieden waarop jullie gratis kunnen trouwen.</p><p>De gemeente bepaalt de dagen en de tijden. Vraag naar de wachttijd en de voorwaarden.</p><div class="src">Bron: Wet rechten burgerlijke stand, artikel 4.</div></div>`,
    `<div class="s"><h2>Wat de wet vraagt</h2><ul><li>De melding van het voorgenomen huwelijk: uiterlijk <b>2 weken</b> voor de trouwdag</li><li>De melding is <b>1 jaar</b> geldig</li><li>Minimaal 2 en maximaal 4 getuigen, allemaal <b>18 jaar</b> of ouder</li></ul><div class="src">Bronnen: Rijksoverheid, trouwen of geregistreerd partnerschap sluiten (2026); Burgerlijk Wetboek Boek 1, artikel 46.</div></div>`,
    `<div class="s"><h2>Ons advies voor de planning</h2><ul><li><b>8 maanden</b> vooraf: trouwambtenaar kiezen en vastleggen</li><li><b>6 maanden</b>: de melding doen. Gemeenten kunnen wachttijden hebben</li><li><b>4 maanden</b>: jullie getuigen vragen</li></ul><div class="src">Vuistregels van ons, geen wettelijke termijnen. De prijs en de regels van dit jaar staan op de site van jullie gemeente.</div></div>`,
    `<div class="s dark"><h2>Vijf vragen voor jullie gemeente</h2><p>Staan in onze gratis gids, met de taken die je met één tik in je planning zet.</p><div class="spacer"></div><div><span class="cta">Lees de gids op trouwdagplanner.com</span></div></div>`,
  ],
  // P3 · Tue 22 Dec · pillar De grote dag (regie) · guide: dj-of-band-bruiloft
  'p3-dj-of-band': [
    phSlide('20002405.jpg', `<div class="kick">De grote dag</div><div class="spacer"></div><h1>Dj of band op jullie bruiloft?</h1><p class="big" style="margin-top:36px;margin-bottom:60px">Kies eerst welk soort feest jullie willen. Leg dan de tijden en de wensen vast.</p>`),
    `<div class="s"><h2>Wat jullie beslissen</h2><ul><li>Een dj, een band, of allebei</li><li>Ook muziek bij de ceremonie, de borrel en het diner?</li><li>De eindtijd van het feest. Vraag de locatie of er een geluidsgrens is</li><li>Welke nummers zeker wel, en welke niet</li></ul></div>`,
    `<div class="s"><h2>Wat kost het?</h2><div class="price"><div class="l">Dj of band, 4 uur, met apparatuur<small>richtprijs</small></div><div class="v">€ 1.390</div></div><p style="margin-top:40px">Een band met meer muzikanten kost meestal meer dan een dj.</p><p>Bruidsparen vragen de muziek gemiddeld <b>7,3 maanden</b> vooraf aan.</p><div class="src">Bron: ThePerfectWedding.nl, wat kost trouwen en bruiloft organiseren (2026). De richtprijs is een minimaal of gemiddeld tarief van leveranciers op die site.</div></div>`,
    `<div class="s"><h2>Vraag het de dj of band</h2><ul><li>Zitten geluid en licht in de prijs?</li><li>Wat kost een extra uur als het feest uitloopt?</li><li>Hoe gaan jullie om met verzoekjes van gasten?</li><li>Wie komt er als jullie op de dag ziek zijn?</li></ul></div>`,
    `<div class="s"><h2>Ons advies voor de planning</h2><ul><li><b>7 maanden</b> vooraf: de muziek boeken</li><li><b>1 week</b> vooraf: de openingsdans, de verzoeknummers en de momenten waarop de muziek moet starten doorsturen</li></ul><div class="src">Vuistregels van ons, geen vaste termijnen.</div></div>`,
    phSlide('35398960.jpg', `<div class="spacer"></div><h2>Alle vragen en taken in één gids</h2><p>Gratis, met de taken die je met één tik in je planning zet.</p><div style="margin-bottom:70px"><span class="cta">Lees de gids op trouwdagplanner.com</span></div>`),
  ],
  // P4 · Thu 24 Dec · pillar De app in actie · guide: trouwbudget-wat-kost-een-bruiloft. Screens: demo wedding.
  'p4-budget-app': [
    `<div class="s dark"><div class="kick">Herkenbaar?</div><h1>Hoeveel hebben we eigenlijk al uitgegeven?</h1><div class="spacer"></div><p class="big">Zo houden jullie het budget bij in Trouwdagplanner.</p></div>`,
    `<div class="s"><h2>Vaak duurder dan gedacht</h2><div class="price"><div class="l">Gemiddeld begroot</div><div class="v">€ 17.595</div></div><div class="price"><div class="l">Gemiddeld betaald<small>uitgebreide bruiloft</small></div><div class="v">€ 21.539</div></div><p style="margin-top:40px">Dat is <b>22,4%</b> meer dan begroot, bij bruiloften in 2023.</p><div class="src">Bron: ThePerfectWedding.nl, onderzoek trouwbudget 2023. Gemiddelden, jullie bedrag hangt af van jullie keuzes.</div></div>`,
    `<div class="s withshot"><h2>Eén totaal</h2><p>Totaal, betaald en nog te betalen, met een buffer erbij.</p><img class="shot" src="${shot('budget-totaal.png')}"></div>`,
    `<div class="s withshot"><h2>Alles telt mee</h2><p>Kosten uit het draaiboek en van leveranciers komen in hetzelfde overzicht.</p><img class="shot short" src="${shot('budget-posten.png')}"></div>`,
    `<div class="s dark"><h2>Plannen is gratis</h2><p>Met je partner, 2 helpers en een RSVP-link voor 25 gasten. Elke gast een link, meer helpers en live regie: eenmalig € 79.</p><div class="spacer"></div><div><span class="cta">Begin gratis op trouwdagplanner.com</span></div><div class="src" style="position:static;margin-top:28px">Schermen tonen een voorbeeldbruiloft.</div></div>`,
  ],
};

// Layout check: flags text that runs past the safe area or overlaps the source line / footer.
const CHECK = () => {
  const issues = [];
  const src = document.querySelector('.src:not([style])');
  const limit = src ? Math.min(src.getBoundingClientRect().top - 12, 1350 - 100) : 1350 - 100;
  document.querySelectorAll('h1,h2,p,li,.price,.season,.cta,.kick').forEach((el) => {
    if (src && src.contains(el)) return;
    if (el.closest('.src')) return;
    const r = el.getBoundingClientRect();
    if (r.right > 1080 - 60 || r.left < 60) issues.push(`x-overflow: ${el.tagName} ${el.textContent.slice(0, 30)}`);
    const inStatic = el.closest('.dark') && document.querySelector('.src[style]');
    if (r.bottom > limit && !inStatic) issues.push(`y-overflow (${Math.round(r.bottom)} > ${Math.round(limit)}): ${el.tagName} ${el.textContent.slice(0, 30)}`);
  });
  const st = document.querySelector('.src[style]');
  if (st && st.getBoundingClientRect().bottom > 1350 - 90) issues.push('static src hits footer');
  const sh = document.querySelector('.shot');
  if (sh) {
    const r = sh.getBoundingClientRect();
    if (r.width < 900) issues.push('shot narrower than 900');
    document.querySelectorAll('h2,p').forEach((el) => { if (el.getBoundingClientRect().bottom > r.top - 8) issues.push(`text overlaps shot: ${el.textContent.slice(0, 30)}`); });
    if (r.bottom > 1350 - 95) issues.push('shot hits footer');
  }
  return issues;
};

(async () => {
  const only = process.argv[2];
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 1080, height: 1350 }, deviceScaleFactor: 1 });
  let bad = 0;
  for (const [name, slides] of Object.entries(posts)) {
    if (only && only !== name) continue;
    const dir = path.join(OUT, name);
    fs.mkdirSync(dir, { recursive: true });
    for (let i = 0; i < slides.length; i++) {
      const html = `<!doctype html><html lang="nl"><head><meta charset="utf-8"><style>${CSS}</style></head><body>${slides[i].replace(/<\/div>$/, foot(i + 1, slides.length) + '</div>')}</body></html>`;
      await page.setContent(html, { waitUntil: 'networkidle' });
      await page.evaluate(() => document.fonts.ready);
      const issues = await page.evaluate(CHECK);
      if (issues.length) { bad++; console.log(`  ${name} ${i + 1}:`, issues.join(' | ')); }
      const n = String(i + 1).padStart(2, '0');
      await page.screenshot({ path: path.join(dir, `${n}.jpg`), type: 'jpeg', quality: 90 });
    }
    console.log(name, slides.length);
  }
  await browser.close();
  console.log(bad ? `LAYOUT ISSUES on ${bad} slide(s)` : 'layout check: OK');
})();

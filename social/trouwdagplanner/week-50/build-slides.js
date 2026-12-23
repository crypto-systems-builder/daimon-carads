// Renders the week 50 carousel slides (1080x1350) for Trouwdagplanner.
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
  // P1 · Sat 12 Dec · pillar De droom · guide: bruidsboeket-bloemen-seizoen
  'p1-bloemen-seizoen': [
    phSlide('15928592.jpg', `<div class="kick">De droom</div><div class="spacer"></div><h1>Bloemen die bij jullie seizoen passen</h1><p class="big" style="margin-top:36px;margin-bottom:60px">Kies op kleur en sfeer. De bloemist kiest wat er in het seizoen is.</p>`),
    `<div class="s"><h2>Lente en zomer</h2><div class="season"><div class="tag">Lente</div><div class="fl">tulpen, narcissen, irissen, seringen</div></div><div class="season"><div class="tag">Zomer</div><div class="fl">pioenen, rozen, hortensia's, zonnebloemen</div></div><div class="src">Bron: ThePerfectWedding.nl, bloemen per seizoen voor het bruidsboeket (2025).</div></div>`,
    `<div class="s"><h2>Herfst en winter</h2><div class="season"><div class="tag">Herfst</div><div class="fl">hortensia's, hei, eucalyptus</div></div><div class="season"><div class="tag">Winter</div><div class="fl">amaryllis, anemonen, hyacinten</div></div><p>Seizoensbloemen zijn vaak ook goedkoper.</p><div class="src">Bron: ThePerfectWedding.nl, bloemen per seizoen voor het bruidsboeket (2025).</div></div>`,
    `<div class="s"><h2>Wat kost een bruidsboeket?</h2><div class="price"><div class="l">Richtprijs</div><div class="v">€ 100</div></div><div class="price"><div class="l">Handgebonden, bij één bloemist<small>indicatie</small></div><div class="v">€ 60-150</div></div><div class="price"><div class="l">Volgens een trouwsite<small>indicatie</small></div><div class="v">€ 90-250</div></div><div class="src">Bronnen: ThePerfectWedding.nl (2026), Bloei bloemen (2026), Weddingfinder.nl (2026). Jullie prijs hangt af van regio, seizoen en bloemist.</div></div>`,
    `<div class="s"><h2>Wanneer bestellen?</h2><p>Bruidsparen vragen hun boeket gemiddeld <b>5,5 maanden</b> voor de bruiloft aan.</p><p><b>Ons advies:</b> bestel de bloemen en de aankleding uiterlijk 3 maanden vooraf.</p><div class="src">Bron: ThePerfectWedding.nl, bruiloft organiseren (2026). 'Ons advies' is een vuistregel van ons, geen vaste termijn.</div></div>`,
    phSlide('9443497.jpg', `<div class="spacer"></div><h2>Vijf vragen voor jullie bloemist</h2><p>Staan in onze gratis gids, met de taken die je met één tik in je planning zet.</p><div style="margin-bottom:70px"><span class="cta">Lees de gids op trouwdagplanner.com</span></div>`),
  ],
  // P2 · Sun 13 Dec · pillar Plannen zonder stress · guide: gastenlijst-bruiloft-maken
  'p2-gastenlijst': [
    `<div class="s dark"><div class="kick">Plannen zonder stress</div><h1>Wie nodigen jullie uit, en wie niet?</h1><div class="spacer"></div><p class="big">Met een paar vaste regels hoeven jullie niet per persoon te discussiëren.</p></div>`,
    `<div class="s"><h2>Elke daggast telt</h2><div class="price"><div class="l">Zittend diner, per gast, zonder drank<small>indicatie</small></div><div class="v">€ 75-130</div></div><div class="price"><div class="l">Drankarrangement, per gast<small>indicatie</small></div><div class="v">€ 25-50</div></div><p style="margin-top:40px">Tien daggasten minder scheelt zo ongeveer <b>€ 1.000 tot € 1.800</b>.</p><div class="src">Bron: Weddingfinder.nl, catering voor een bruiloft (2026), indicatie van een commerciële trouwsite.</div></div>`,
    `<div class="s"><h2>Spreek samen regels af</h2><ul><li>Alleen wie we het afgelopen jaar zagen of spraken?</li><li>Ieder evenveel plekken?</li><li>Partners altijd welkom, of alleen als we ze kennen?</li><li>Hoeveel plekken mogen ouders invullen?</li><li>Wie staat op de reservelijst?</li></ul></div>`,
    `<div class="s"><h2>Ons advies voor de planning</h2><ul><li><b>13 maanden</b> vooraf: een eerste lijst, nog vóór de locatie</li><li><b>5 maanden</b>: save the date</li><li><b>3 maanden</b>: uitnodigingen, met een vaste reactiedatum</li><li><b>2 weken</b>: definitief aantal naar locatie en cateraar</li></ul><div class="src">Vuistregels van ons, geen vaste termijnen.</div></div>`,
    `<div class="s dark"><h2>Maak de lijst samen</h2><p>De hele gids, met de taken die je met één tik in je planning zet, staat gratis online.</p><div class="spacer"></div><div><span class="cta">Lees de gids op trouwdagplanner.com</span></div></div>`,
  ],
  // P3 · Tue 15 Dec · pillar De grote dag (regie) · guide: buiten-trouwen-plan-b
  'p3-plan-b-regen': [
    phSlide('13326534.jpg', `<div class="kick">De grote dag</div><div class="spacer"></div><h1>Buiten trouwen? Maak een plan B</h1><p class="big" style="margin-top:36px;margin-bottom:60px">Eén dat jullie ook mooi vinden. Dan is het weer geen stress meer, alleen een keuze.</p>`),
    `<div class="s"><h2>Kies jullie plan B</h2><ul><li>Een tent</li><li>Een zaal binnen</li><li>Paraplu's, en gewoon doorgaan</li></ul><p style="margin-top:20px">En spreek af <b>wie</b> de knoop doorhakt, en <b>wanneer</b>.</p></div>`,
    `<div class="s"><h2>Vraag het de locatie</h2><ul><li>Welke ruimte binnen is vrij als het regent, en past iedereen daar?</li><li>Tot wanneer kunnen we kiezen?</li><li>Wat kost plan B extra?</li><li>Hoe laat moet de muziek buiten uit?</li></ul></div>`,
    `<div class="s"><h2>Niet alleen regen</h2><ul><li>Hitte: regel schaduw en water</li><li>Harde wind: denk aan alles wat kan wegwaaien</li><li>Tent? Vraag tot welke windkracht hij mag blijven staan</li></ul></div>`,
    `<div class="s"><h2>Ons advies voor de planning</h2><ul><li><b>4 maanden</b> vooraf, bij een feest thuis: tent, toiletten en stroom, en de buren inlichten</li><li><b>3 maanden</b>: plan B uitwerken, met indeling en looproutes</li><li><b>3 dagen</b>: knoop doorhakken en iedereen inlichten</li></ul><div class="src">Vuistregels van ons, geen vaste termijnen.</div></div>`,
    phSlide('19870036.jpg', `<div class="spacer"></div><h2>Alle vragen en taken in één gids</h2><p>Gratis, met de taken die je met één tik in je planning zet.</p><div style="margin-bottom:70px"><span class="cta">Lees de gids op trouwdagplanner.com</span></div>`),
  ],
  // P4 · Thu 17 Dec · pillar De app in actie · guide: gastenlijst-bruiloft-maken (RSVP-link task). Screens: demo wedding.
  'p4-gasten-rsvp': [
    `<div class="s dark"><div class="kick">Herkenbaar?</div><h1>Wie komt er nou eigenlijk?</h1><div class="spacer"></div><p class="big">Zo houden jullie de gastenlijst bij in Trouwdagplanner.</p></div>`,
    `<div class="s withshot"><h2>Alle reacties op één plek</h2><p>Bevestigd, afgemeld of misschien: in één oogopslag.</p><img class="shot" src="${shot('gasten.png')}"></div>`,
    `<div class="s"><h2>Gasten reageren zelf</h2><p>Gasten met een RSVP-link geven zelf door of ze komen, en welke dieetwensen ze hebben.</p><p>Gasten hoeven geen account te maken.</p></div>`,
    `<div class="s withshot"><h2>Het budget ernaast</h2><p>Totaal, betaald en nog te betalen, met een buffer.</p><img class="shot" src="${shot('budget.png')}"></div>`,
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

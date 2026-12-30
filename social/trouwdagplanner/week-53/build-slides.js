// Renders the week 53 (carried over from week 52) carousel slides (1080x1350) for Trouwdagplanner.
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
  // P1 (Sat 2 Jan, pillar De droom, guide trouwlocatie-kiezen) is a Reel: see build-reel.py.

  // P2 · Sun 3 Jan · pillar Plannen zonder stress · guide: trouwfotograaf-videograaf-kosten
  'p2-trouwfotograaf': [
    `<div class="s dark"><div class="kick">Plannen zonder stress</div><h1>Trouwfotograaf: wat kost het, en wanneer boek je?</h1><div class="spacer"></div><p class="big">Goede fotografen zitten vroeg vol. Kies eerst wat jullie willen laten vastleggen.</p></div>`,
    `<div class="s"><h2>Wat jullie beslissen</h2><ul><li>Alleen foto's, of ook een film van de dag</li><li>De hele dag, of alleen de ceremonie en de fotoshoot</li><li>De stijl. Bekijk een complete bruiloft, niet alleen de mooiste tien foto's</li><li>Welke momenten en mensen zeker op de foto moeten</li></ul></div>`,
    `<div class="s"><h2>Wat kost het?</h2><div class="price"><div class="l">Fotograaf, 8 uur<small>richtprijs</small></div><div class="v">€ 1.750</div></div><div class="price"><div class="l">Videograaf, 8 uur<small>richtprijs</small></div><div class="v">€ 2.000</div></div><div class="price"><div class="l">Gemiddeld uitgegeven aan de fotograaf<small>391 bruidsparen</small></div><div class="v">€ 2.639</div></div><div class="src">Bronnen: ThePerfectWedding.nl, wat kost trouwen (2026), minimale of gemiddelde tarieven van leveranciers op die site; Toptrouwlocaties.nl, Nationaal Trouwonderzoek 2026.</div></div>`,
    `<div class="s"><h2>Wanneer boeken?</h2><p>Bruidsparen vragen een fotograaf gemiddeld <b>7,3 maanden</b> vooraf aan, een videograaf <b>7 maanden</b>.</p><p><b>Ons advies is ruimer:</b> de fotograaf ongeveer 9 maanden vooraf, de videograaf ongeveer 8. In het hoogseizoen eerder.</p><div class="src">Bron gemiddelden: ThePerfectWedding.nl, bruiloft organiseren (2026), aanvragen via die site. 'Ons advies' is een vuistregel van ons.</div></div>`,
    `<div class="s"><h2>Vraag het de fotograaf</h2><ul><li>Hoeveel uur zit er in de prijs, en wat kost een extra uur?</li><li>Hoeveel foto's krijgen we ongeveer, en wanneer?</li><li>Wie komt er als jullie op de dag ziek zijn?</li><li>Gebruiken jullie onze foto's voor reclame?</li></ul></div>`,
    `<div class="s dark"><h2>Alle vragen en taken in één gids</h2><p>Gratis, met de taken die je met één tik in je planning zet.</p><div class="spacer"></div><div><span class="cta">Lees de gids op trouwdagplanner.com</span></div></div>`,
  ],
  // Photos 14918367 and 36723064 are cropped to the ceremony arch.
  // P3 · Tue 5 Jan · pillar De grote dag (regie) · guide: vriend-als-trouwambtenaar. No fees: they change on 1 January.
  'p3-vriend-trouwambtenaar': [
    phSlide('14918367.jpg', `<div class="kick">De grote dag</div><div class="spacer"></div><h1>Mag een vriend jullie trouwen?</h1><p class="big" style="margin-top:36px;margin-bottom:60px">Dat kan, als de gemeente jullie vriend voor één dag benoemt tot trouwambtenaar.</p>`),
    `<div class="s"><h2>Zo werkt het</h2><ul><li>De gemeente benoemt jullie vriend tot trouwambtenaar voor één dag. Dat heet ook wel <b>babs</b></li><li>Daarna legt jullie vriend de eed of belofte af bij de <b>rechtbank</b></li><li>Dan mag jullie vriend het huwelijk sluiten</li></ul><div class="src">Bron: Burgerlijk Wetboek Boek 1, artikel 16. Elke gemeente heeft eigen regels en een eigen tarief.</div></div>`,
    `<div class="s"><h2>Vraag het op tijd aan</h2><div class="price"><div class="l">Amsterdam<small>minimaal, voor de trouwdatum</small></div><div class="v">3 maanden</div></div><div class="price"><div class="l">Utrecht<small>minimaal, bij een vriend of familielid</small></div><div class="v">4 maanden</div></div><p style="margin-top:40px"><b>Ons advies:</b> begin 6 maanden vooraf. Dan is er ook tijd voor de rechtbank en de toespraak.</p><div class="src">Bronnen: gemeente Amsterdam en gemeente Utrecht (december 2026), twee voorbeelden. Vraag jullie eigen gemeente naar de termijn.</div></div>`,
    `<div class="s"><h2>Vraag jullie gemeente</h2><ul><li>Mag het ook bij het soort ceremonie dat wij kiezen?</li><li>Wat kost de aanvraag, en wanneer moet die binnen zijn?</li><li>Welke documenten zijn nodig?</li><li>Is er ook een trouwambtenaar van de gemeente bij?</li></ul></div>`,
    `<div class="s"><h2>Liever eenvoudig?</h2><p>De trouwambtenaar van de gemeente doet het officiële deel. Jullie vriend houdt een persoonlijke toespraak.</p><p>Dan hoeft de gemeente jullie vriend niet te benoemen.</p><div class="src">Tip van ons. Stem de toespraak af met de trouwambtenaar.</div></div>`,
    phSlide('36723064.jpg', `<div class="spacer"></div><h2>Alle regels en vragen in één gids</h2><p>Gratis, met de taken die je met één tik in je planning zet.</p><div style="margin-bottom:70px"><span class="cta">Lees de gids op trouwdagplanner.com</span></div>`),
  ],
  // P4 · Thu 7 Jan · pillar De app in actie · guide: ceremoniemeester-en-getuigen + live FAQ (Regie). Screens: demo wedding.
  'p4-regie-uitloop': [
    `<div class="s dark"><div class="kick">De app in actie</div><h1>Wat als jullie dag uitloopt?</h1><div class="spacer"></div><p class="big">Zo vangt jullie ceremoniemeester dat op in Trouwdagplanner.</p></div>`,
    `<div class="s withshot"><h2>Nu</h2><p>De ceremoniemeester ziet wat er nu gebeurt en hoe lang het nog duurt.</p><img class="shot" style="height:650px;top:480px" src="${shot('regie-kaart.png')}"></div>`,
    `<div class="s withshot"><h2>Tien minuten erbij</h2><p>De borrel loopt uit? Eén tik, en de rest van de dag schuift mee.</p><img class="shot" style="height:490px;top:540px" src="${shot('regie-uitloop.png')}"></div>`,
    `<div class="s withshot"><h2>Iedereen weet het</h2><p>Het WhatsApp-bericht aan leveranciers staat klaar.</p><img class="shot" style="height:780px;top:430px" src="${shot('regie-bericht.png')}"></div>`,
    `<div class="s dark"><h2>Oefen het gratis</h2><p>Met 'Simuleer tijd' oefenen jullie een vertraging vooraf. Jullie draaiboek verandert niet.</p><p>Live regie op de dag zelf: eenmalig € 79 per bruiloft.</p><div class="spacer"></div><div><span class="cta">Begin gratis op trouwdagplanner.com</span></div><div class="src" style="position:static;margin-top:28px">Schermen tonen een voorbeeldbruiloft.</div></div>`,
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

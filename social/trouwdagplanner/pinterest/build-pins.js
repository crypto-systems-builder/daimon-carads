// Renders Pinterest pins (1000x1500) for Trouwdagplanner. Run: node build-pins.js
// Photos: Pexels (free licence, no attribution needed): 10075092, 37907761, 12954015.
const { chromium } = require('playwright');
const fs = require('fs'); const path = require('path');
const D = __dirname;
const b64 = (f, t) => `data:image/${t};base64,` + fs.readFileSync(f).toString('base64');
const CSS = `
@import url('https://fonts.googleapis.com/css2?family=Cormorant+Garamond:wght@600;700&family=Inter:wght@500;600;700&display=swap');
*{box-sizing:border-box;margin:0;padding:0}
body{width:1000px;height:1500px;font-family:Inter,Arial,sans-serif;background:#faf7ef;color:#22301f;overflow:hidden}
.photo{position:absolute;left:0;top:0;width:1000px;height:900px;object-fit:cover}
.fade{position:absolute;left:0;top:700px;width:1000px;height:200px;background:linear-gradient(rgba(250,247,239,0),#faf7ef)}
.brand{position:absolute;left:56px;top:52px;background:rgba(250,247,239,.92);border-radius:40px;padding:14px 30px;font-family:'Cormorant Garamond',serif;font-weight:700;font-size:38px;color:#2f5733}
.panel{position:absolute;left:0;top:830px;width:1000px;height:670px;padding:0 72px}
.kick{font-size:28px;letter-spacing:.16em;font-weight:700;color:#c08a1a;margin-bottom:18px}
h1{font-family:'Cormorant Garamond',serif;font-weight:700;font-size:92px;line-height:1.0;color:#2f5733;margin-bottom:26px}
p{font-size:38px;line-height:1.35;color:#3a4636;margin-bottom:36px}
.cta{display:inline-block;background:#2f5733;color:#faf7ef;border-radius:60px;padding:24px 46px;font-size:36px;font-weight:700}
.url{position:absolute;left:72px;bottom:46px;font-size:28px;font-weight:600;color:#2f5733;opacity:.8}
.phone{position:absolute;right:70px;top:150px;width:440px;height:580px;border-radius:44px;background:#111;padding:14px;box-shadow:0 30px 70px rgba(0,0,0,.35)}
.phone img{width:100%;height:100%;object-fit:cover;object-position:top left;border-radius:32px}
.demo{position:absolute;right:70px;top:744px;width:440px;text-align:center;font-size:22px;color:#2f5733;background:rgba(250,247,239,.9);border-radius:20px;padding:6px 0}
`;
const pins = [
 {file:'pin-net-verloofd.jpg', photo:'10075092.jpg', kick:'NET VERLOOFD', h:'De eerste 30 dagen na jullie verloving', p:'Vijf rustige stappen, zonder dat het meteen een project wordt.', cta:'Lees de gratis gidsen →', url:'trouwdagplanner.com/gidsen'},
 {file:'pin-ceremoniemeester.jpg', photo:'37907761.jpg', kick:'DE GROTE DAG', h:'Ceremoniemeester of getuige: wie doet wat?', p:'De taken, de regels voor getuigen en wanneer je ze vraagt.', cta:'Gratis gids →', url:'trouwdagplanner.com/gidsen'},
 {file:'pin-een-plek.jpg', photo:'12954015.jpg', kick:'SAMEN PLANNEN', h:'Eén plek voor jullie hele bruiloft', p:'Draaiboek, taken, gasten en budget. Gratis met je partner en 2 helpers.', cta:'Begin gratis →', url:'trouwdagplanner.com', phone:'/mnt/project-files/wedding-planner/social/week-49/crops/taken.png'},
];
(async () => {
  const br = await chromium.launch(); const pg = await br.newPage({viewport:{width:1000,height:1500}});
  for (const x of pins) {
    const ph = x.phone ? `<div class="phone"><img src="${b64(x.phone,'png')}"></div><div class="demo">Voorbeeldbruiloft</div>` : '';
    await pg.setContent(`<html><head><style>${CSS}</style></head><body>
      <img class="photo" src="${b64(path.join(D,x.photo),'jpeg')}"><div class="fade"></div>
      <div class="brand">Trouwdagplanner</div>${ph}
      <div class="panel"><div class="kick">${x.kick}</div><h1>${x.h}</h1><p>${x.p}</p><span class="cta">${x.cta}</span></div>
      <div class="url">${x.url}</div></body></html>`, {waitUntil:'networkidle'});
    await pg.screenshot({path:path.join(D,x.file), type:'jpeg', quality:88});
  }
  await br.close();
})();

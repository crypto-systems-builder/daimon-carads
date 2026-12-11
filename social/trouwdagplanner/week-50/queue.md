# Trouwdagplanner week 50 queue (12 to 17 Dec 2026)

Status: SCHEDULED under Jonathan's standing approval (5 Dec 2026 01:25: "go for it no waiting plan it and let it go ... set and forget"). Made by the weekly task on Wed 9 Dec 2026.
Channels: Facebook page Trouwdagplanner + Instagram @trouwdagplanner (same posts). Times are Amsterdam time (cron 18:30 UTC).
No new video this week, so 4 carousels (rule: 1 Reel + 3 carousels, or 4 carousels without a new video).

HASHTAG RULE (8 Dec 2026, applies to every week): Instagram allows max 5 hashtags per post. Use exactly 5, picked from ../hashtags.md (1 broad + 2 medium + 1-2 niche, #trouwdagplanner on app posts), never the same set two weeks in a row.

## P1 · Sat 12 Dec 19:30 · Carousel (6) · pillar: De droom
Guide: trouwdagplanner.com/gidsen/bruidsboeket-bloemen-seizoen
Files: p1-bloemen-seizoen/01.jpg ... 06.jpg (cover + last slide: Pexels photos 15928592 and 9443497, flowers and tables, no people)
Hook: Bloemen die bij jullie seizoen passen.
Caption: see posts.json (tags #bruid #bruiloftinspiratie #trouwen2027 #bruidsboeket #bruiloftdecoratie)

## P2 · Sun 13 Dec 19:30 · Carousel (5) · pillar: Plannen zonder stress
Guide: trouwdagplanner.com/gidsen/gastenlijst-bruiloft-maken
Files: p2-gastenlijst/01.jpg ... 05.jpg
Hook: Wie nodigen jullie uit, en wie niet?
Caption: see posts.json (tags #trouwen #netverloofd #bruiloftplannen #trouwbudget #trouwchecklist)

## P3 · Tue 15 Dec 19:30 · Carousel (6) · pillar: De grote dag (regie)
Guide: trouwdagplanner.com/gidsen/buiten-trouwen-plan-b
Files: p3-plan-b-regen/01.jpg ... 06.jpg (cover + last slide: Pexels photos 13326534 and 19870036, outdoor dinner and terrace, no people)
Hook: Buiten trouwen? Maak een plan B dat jullie ook mooi vinden.
Caption: see posts.json (tags #bruiloft #trouwdag #trouwenin2027 #buitenbruiloft #draaiboek)

## P4 · Thu 17 Dec 19:30 · Carousel (5) · pillar: De app in actie
Guide: trouwdagplanner.com/gidsen/gastenlijst-bruiloft-maken (task "Uitnodigingen versturen met persoonlijke RSVP-link") + live price text on trouwdagplanner.com
Files: p4-gasten-rsvp/01.jpg ... 05.jpg (app crops gasten + budget from the demo wedding, 940 px wide on the slide)
Hook: Wie komt er nou eigenlijk? Gasten en RSVP in de app.
Caption: see posts.json (tags #huwelijk #verloofd #trouwen2027 #trouwdagplanner #bruiloftplanning)

## Triple check (9 Dec 2026)

### 1. Facts (live guide + original source)
- All 3 guide pages answer 200 today and carry the same figures as the slides.
- P1: season lists (lente tulpen/narcissen/irissen/seringen; zomer pioenen/rozen/hortensia's/zonnebloemen; herfst hortensia's/hei/eucalyptus; winter amaryllis/anemonen/hyacinten) and "seizoensbloemen zijn vaak goedkoper" re-checked today on ThePerfectWedding.nl "bloemen per seizoen" (all names appear in its lists). Bouquet 5,5 months re-checked today on ThePerfectWedding.nl "bruiloft organiseren" table. Richtprijs EUR 100 (TPW), EUR 60-150 (Bloei bloemen) and EUR 90-250 (Weddingfinder) match the live guide; source quotes verified 2 Dec (phase3-guides-research.md). "3 maanden vooraf" is marked Ons advies.
- P2: EUR 75-130 seated dinner excl. drinks, EUR 25-50 drinks, 10 guests = EUR 1.000-1.800 match the live guide; Weddingfinder table quote verified 2 Dec (research notes line 38), marked "indicatie". 1.000 = 10 x (75+25), 1.800 = 10 x (130+50). Timeline marked "Vuistregels van ons".
- P3: the guide has no outside figures; every term on the slides is the guide's own "Ons advies" and is marked as rule of thumb.
- P4: price text matches the live home page today: partner + 2 other team members free, RSVP link for 25 guests, EUR 79 once per wedding for more team, a link for every guest and live Regie; guests need no account.
Result: PASS (4/4).

### 2. Rules
- Price wording = live free plan. App screens: demo wedding crops with no names, no people, no email; "Schermen tonen een voorbeeldbruiloft" on slide and in caption.
- Photos: Pexels free licence, no people at all. No reviews, no customer stories, no countdowns, no urgency. No religion. No private email. No AI video this week (label rule not triggered). Captions don't describe the viewer.
- 5 hashtags per post, none equal to a week 49 set.
Result: PASS (4/4).

### 3. Render
- 22 slides, 1080x1350 jpg. Automated layout check in build-slides.js (no text past the edges, under the source line or over a screenshot; shots >= 900 px wide): OK on all 22.
- Viewed every slide scaled to 390 px wide (phone). Fixed before scheduling: photo-slide kicker unreadable on bright sky (now on a dark pill), heading on busy photo (stronger fade), "of hij komt" made neutral ("of ze komen").
- Spelling read through (Dutch): OK.
Result: PASS (4/4). Dropped: none.

Slides are rendered by build-slides.js (node build-slides.js).

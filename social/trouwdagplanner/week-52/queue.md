# Trouwdagplanner week 52 queue (26 to 31 Dec 2026)

Status: BUILT, NOT SCHEDULED YET (23 Dec 2026: Claude is signed out on Oracle 1, so no dry runs or cron lines yet). Made by the weekly task on Wed 23 Dec 2026 under Jonathan's standing approval (5 Dec 2026 01:25: "go for it no waiting plan it and let it go ... set and forget"; own words 11 Dec 2026 23:33 UTC: "from now on schedule every weekly Trouwdagplanner post without asking me. Add the 2-hour pre-flight check too.").
LINK GATE (this week): trouwdagplanner.com is offline (registrar "client hold" since 17 Dec 2026). Each post may only go out if its guide page on trouwdagplanner.com answers 200 at post time. Otherwise it is skipped.
Channels: Facebook page Trouwdagplanner + Instagram @trouwdagplanner (same posts). Times are Amsterdam time (cron 18:30 UTC, pre-flight 16:30 UTC).
This week: 1 Reel + 3 carousels. The Reel uses free stock clips and free music, no AI video, 0 credits.

HASHTAG RULE (8 Dec 2026, applies to every week): Instagram allows max 5 hashtags per post. Use exactly 5, picked from ../hashtags.md (1 broad + 2 medium + 1-2 niche, #trouwdagplanner on app posts), never the same set two weeks in a row.

## P1 · Sat 26 Dec 19:30 · Reel (26 s) · pillar: De droom
Guide: trouwdagplanner.com/gidsen/trouwlocatie-kiezen
Files: p1-trouwlocatie-reel/reel.mp4 (1080x1920, 30 fps, AAC 48 kHz, 26.4 s). cover.jpg is the first frame, for the preview only.
Media: Pexels videos 29956463, 29956462, 29659923, 28572601 (set tables outdoors, no people). Music: Mixkit track 672 (Mixkit Stock Music Free License).
Hook: Trouwlocatie kiezen? Vraag eerst naar twee dingen: de omzetgarantie en de kosten van annuleren.
Caption: see posts.json (tags #trouwen #bruiloftinspiratie #trouwenin2027 #trouwlocatie #buitenbruiloft)

## P2 · Sun 27 Dec 19:30 · Carousel (6) · pillar: Plannen zonder stress
Guide: trouwdagplanner.com/gidsen/trouwfotograaf-videograaf-kosten
Files: p2-trouwfotograaf/01.jpg ... 06.jpg
Hook: Trouwfotograaf: wat kost het, en wanneer boek je?
Caption: see posts.json (tags #bruiloft #netverloofd #bruiloftplannen #trouwbudget #trouwfotograaf)

## P3 · Tue 29 Dec 19:30 · Carousel (6) · pillar: De grote dag (regie)
Guide: trouwdagplanner.com/gidsen/vriend-als-trouwambtenaar
Files: p3-vriend-trouwambtenaar/01.jpg ... 06.jpg (cover + last slide: Pexels photos 14918367 and 36723064, ceremony arches, no people)
Hook: Mag een vriend jullie trouwen?
Caption: see posts.json (tags #huwelijk #trouwdag #trouwen2027 #bruiloftplanning #trouwambtenaar)

## P4 · Thu 31 Dec 19:30 · Carousel (5) · pillar: De app in actie
Guide: trouwdagplanner.com/gidsen/ceremoniemeester-en-getuigen + live FAQ (Regie)
Files: p4-regie-uitloop/01.jpg ... 05.jpg (app crops of the demo wedding's Regie screen)
Hook: Wat als jullie dag uitloopt?
Caption: see posts.json (tags #trouwen #verloofd #trouwen2027 #ceremoniemeester #trouwdagplanner)

## Triple check (23 Dec 2026)

### 1. Facts (guide + original source)
- trouwdagplanner.com itself: FAIL (DNS NXDOMAIN, RDAP "client hold"). The guides were read on the same app at trouwdagplanner.base44.app, where all 4 pages, the home page and the FAQ answer 200 and carry the same figures as the slides. Hence the link gate above.
- P1: locatie gemiddeld 11,7 maanden vooraf (ThePerfectWedding.nl, bruiloft organiseren); EUR 11.104 gemiddeld for locatie, catering and aankleding in 2025, 391 bruidsparen, and the meaning of omzetgarantie (Toptrouwlocaties.nl). All re-read today. The annuleren frame is marked "Ons advies".
- P2: fotograaf 8 uur EUR 1.750, videograaf 8 uur EUR 2.000 (ThePerfectWedding.nl, wat kost trouwen); 7,3 and 7,0 maanden (its bruiloft organiseren table); EUR 2.639 average spent (Toptrouwlocaties.nl, 391 bruidsparen). Re-read today. 9 and 8 months are marked "Ons advies".
- P3: Amsterdam min. 3 months and Utrecht min. 4 months re-read today on the municipal sites. BW 1:16 read today for the appointment by the municipality; the oath at the rechtbank is confirmed by the Utrecht page (the clause itself was cut off in today's read of the law). 6 months is marked "Ons advies". No fees on purpose: they change on 1 January.
- P4: +5/+10/+15 min shift, WhatsApp updates ready, "Simuleer tijd" free and without changing the draaiboek, free plan (partner + 2 helpers, RSVP link for 25 guests), EUR 79 once per wedding: read today in the live FAQ and price text.
- Found on the way: Utrecht now shows EUR 330,35 for 2027; the guide still says EUR 313,45 (2026). Not used in the post. Guide update due in January.
Result: figures PASS (4/4); live link FAIL until the domain is back.

### 2. Rules
- Price wording = live free plan. App screens: demo wedding only, no email; "Schermen tonen een voorbeeldbruiloft" on the slide and in the caption.
- Photos and videos: Pexels free licence, no people, no visible logos. Music: Mixkit free licence. No reviews, customer stories, countdowns or urgency. No religion. No private email. The Reel is not AI-made. Captions don't describe the viewer.
- 5 hashtags per post, none equal to a week 51 set. New niche tags: #trouwfotograaf (P2), #trouwambtenaar (P3), added to ../hashtags.md.
Result: PASS (4/4).

### 3. Render
- 17 slides, 1080x1350 jpg. Automated layout check in build-slides.js: OK on all 17. Every slide viewed at 390 px wide: readable, no overlap. Fixed: P3 photos recropped so the ceremony arches show.
- Reel: ffprobe 1080x1920, 30 fps, h264 + AAC 48 kHz stereo, 26.4 s (under 90 s). Seven frames of the final file viewed: text readable, sources on the figure frames, first frame is the hook.
- Spelling read through (Dutch): OK.
Result: PASS (4/4). Dropped: none.

Not verifiable from here: the live app's Regie screen (login needed). The crops come from the 30 Nov demo screenshots.

Slides are rendered by build-slides.js. The Reel is built by build-reel-overlays.js (text layers) and build-reel.py (python3 build-reel.py <clips_dir> <overlays_dir> <music.mp3> <out.mp4>); the stock clips and the music file are not in this folder (ids above).

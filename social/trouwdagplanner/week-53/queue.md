# Trouwdagplanner week 53 queue (2 to 7 Jan 2027)

Status: SCHEDULED on Oracle 1 (30 Dec 2026), link-gated. Made by the weekly task on Wed 30 Dec 2026 under Jonathan's standing approval (5 Dec 2026 01:25: "go for it no waiting plan it and let it go ... set and forget"; own words 11 Dec 2026 23:33 UTC: "from now on schedule every weekly Trouwdagplanner post without asking me. Add the 2-hour pre-flight check too.").
CARRIED OVER FROM WEEK 52: these 4 posts were built and checked on 23 Dec but never scheduled (server login expired, domain offline), so none of them was published. New topics would only have added to the pile. Media are identical to week 52; only the dates changed, and "Fijne jaarwisseling!" was removed from the P4 caption. Do NOT also schedule week-52.
LINK GATE: trouwdagplanner.com is offline (registrar "client hold" since 17 Dec 2026, re-checked 30 Dec 19:32 UTC). Each post may only go out if its guide page on trouwdagplanner.com answers 200 at post time. Otherwise it is skipped.
CRON: 18:30 UTC, pre-flight 16:30 UTC, on 2, 3, 5 and 7 January. The year guard must be 2027, not 2026.
Channels: Facebook page Trouwdagplanner + Instagram @trouwdagplanner (same posts). Times are Amsterdam time.
This week: 1 Reel + 3 carousels. The Reel uses free stock clips and free music, no AI video, 0 credits.

HASHTAG RULE (8 Dec 2026, applies to every week): Instagram allows max 5 hashtags per post. Use exactly 5, picked from ../hashtags.md (1 broad + 2 medium + 1-2 niche, #trouwdagplanner on app posts), never the same set two weeks in a row.

## P1 · Sat 2 Jan 19:30 · Reel (26 s) · pillar: De droom
Guide: trouwdagplanner.com/gidsen/trouwlocatie-kiezen
Files: p1-trouwlocatie-reel/reel.mp4 (1080x1920, 30 fps, AAC 48 kHz, 26.4 s). cover.jpg is the first frame, for the preview only.
Media: Pexels videos 29956463, 29956462, 29659923, 28572601 (set tables outdoors, no people). Music: Mixkit track 672 (Mixkit Stock Music Free License).
Hook: Trouwlocatie kiezen? Vraag eerst naar twee dingen: de omzetgarantie en de kosten van annuleren.
Caption: see posts.json (tags #trouwen #bruiloftinspiratie #trouwenin2027 #trouwlocatie #buitenbruiloft)

## P2 · Sun 3 Jan 19:30 · Carousel (6) · pillar: Plannen zonder stress
Guide: trouwdagplanner.com/gidsen/trouwfotograaf-videograaf-kosten
Files: p2-trouwfotograaf/01.jpg ... 06.jpg
Hook: Trouwfotograaf: wat kost het, en wanneer boek je?
Caption: see posts.json (tags #bruiloft #netverloofd #bruiloftplannen #trouwbudget #trouwfotograaf)

## P3 · Tue 5 Jan 19:30 · Carousel (6) · pillar: De grote dag (regie)
Guide: trouwdagplanner.com/gidsen/vriend-als-trouwambtenaar
Files: p3-vriend-trouwambtenaar/01.jpg ... 06.jpg (cover + last slide: Pexels photos 14918367 and 36723064, ceremony arches, no people)
Hook: Mag een vriend jullie trouwen?
Caption: see posts.json (tags #huwelijk #trouwdag #trouwen2027 #bruiloftplanning #trouwambtenaar)

## P4 · Thu 7 Jan 19:30 · Carousel (5) · pillar: De app in actie
Guide: trouwdagplanner.com/gidsen/ceremoniemeester-en-getuigen + live FAQ (Regie)
Files: p4-regie-uitloop/01.jpg ... 05.jpg (app crops of the demo wedding's Regie screen)
Hook: Wat als jullie dag uitloopt?
Caption: see posts.json (tags #trouwen #verloofd #trouwen2027 #ceremoniemeester #trouwdagplanner)

## Triple check (30 Dec 2026)

### 1. Facts (guide + original source)
- trouwdagplanner.com itself: FAIL (DNS NXDOMAIN, RDAP "client hold"). The same app at trouwdagplanner.base44.app answers 200 for all 4 guides, and the figures match the slides. Hence the link gate.
- P1: 11,7 maanden (ThePerfectWedding.nl, bruiloft organiseren) and EUR 11.104 in 2025, 391 bruidsparen, and the meaning of omzetgarantie (Toptrouwlocaties.nl, vragen over de kosten) re-read today. The guide lists seven questions, as the last frame says. The annuleren frame is marked "Ons advies".
- P2: EUR 1.750 and EUR 2.000 for 8 uur (ThePerfectWedding.nl, wat kost trouwen), 7,3 and 7,0 maanden (its table), EUR 2.639 (Toptrouwlocaties.nl) re-read today. 9 and 8 months are marked "Ons advies".
- P3: Amsterdam min. 3 months and Utrecht min. 4 months seen today in search excerpts of the municipal pages (not the full pages). BW 1:16 not re-read today (read 23 Dec). 6 months is marked "Ons advies". No fees on purpose: they change on 1 January.
- P4: +5/+10/+15 min shift, WhatsApp updates ready, "Simuleer tijd" free without changing the draaiboek, partner + 2 others and 25 RSVP links free, EUR 79 once per wedding: read today in the live FAQ.
Result: figures PASS (4/4); live link FAIL until the domain is back.

### 2. Rules
- Price wording = live free plan. App screens: demo wedding crops only, no email; "Schermen tonen een voorbeeldbruiloft" on the slide and in the caption.
- Pexels and Mixkit free licences, no people, no reviews, customer stories, countdowns or urgency. No religion. The Reel is not AI-made. Captions don't describe the viewer. 5 hashtags per post; these sets were reserved in week 52 and never published.
Result: PASS (4/4).

### 3. Render
- All 17 slides viewed today at 390 px wide: readable, no overlap, nothing cut off, spelling OK. All 1080x1350 jpg.
- Reel: 1080x1920, 30 fps, h264 + AAC 48 kHz, 26.4 s. Six frames viewed: text readable, sources on the figure frames.
Result: PASS (4/4). Dropped: none.

### 4. Dry runs on Facebook and Instagram (30 Dec 2026): 8 of 8 PASS.
Media: daimonmedia.com/reels/tdp-w53-d86e4455be626166/. Cron: 4 publish lines (18:30 UTC, through link_gate.sh) + 4 pre-flight lines (16:30 UTC), year guard 2027. A post skipped by the gate is not retried and sends no Telegram; it only leaves a line in cron.log. The pre-flight does not check the domain.

Not verifiable from here: the live app's Regie screen (login needed). The crops come from the 30 Nov demo screenshots.
Unused guides left for later weeks: catering, trouwringen, kinderen op de bruiloft, trouwen in het buitenland, ouders die meebetalen (its 2026 gift tax figures need the 2027 update first).

Slides are rendered by build-slides.js. The Reel is built by build-reel-overlays.js (text layers) and build-reel.py (python3 build-reel.py <clips_dir> <overlays_dir> <music.mp3> <out.mp4>); the stock clips and the music file are not in this folder (ids above).

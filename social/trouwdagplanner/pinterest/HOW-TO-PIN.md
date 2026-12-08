# How Claude pins to Pinterest (works without the API, 8 Dec 2026)
Account: pinterest.com/trouwdagplanner (business, signed in on Jonathan's Mac Chrome).
Boards: Bruiloft plannen en checklists · Ceremoniemeester en draaiboek · Trouwlocaties.

Method (Claude in Chrome):
1. Open nl.pinterest.com/pin-creation-tool/
2. In the page, load fonts (FontFace from fonts.gstatic.com) and draw the pin on a 1000x1500 canvas from a Pexels photo
   (images.pexels.com sends CORS *, daimonmedia.com does not). Layout = build-pins.js in pins-2026-12/.
3. Put the canvas blob into input[type=file] with DataTransfer and dispatch 'change'.
4. Click title (~1117,305), description (~1117,405), link (~1117,536), pick board, Publish (~1435,120). Close the "install extension" popup if it shows.
DON'T use "Save from URL": it locks the pin link to the image URL and Edit Pin has no link field.

Pin rules: 2:3, photo first, short search-style title, one button, link to the matching guide, facts only from the live guide.
Live pins (8 Dec 2026): ceremoniemeester -> /gidsen/ceremoniemeester-en-getuigen; net verloofd -> /gidsen; een plek -> trouwdagplanner.com.
Photos: Pexels 37907761, 10075092, 12954015 (free licence).

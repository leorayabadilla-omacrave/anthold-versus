# Audit 033: Small phones, 667x375 and 740x360
## What I looked at
- Images: size-667x375-menu/battle.png, size-740x360-menu/battle.png.
- Live runs with touch on at both sizes (menu, dossier, deck, battle hand, merge hand, pause, end), measuring font px, boxes and clipping. One extra 667x375 run tried the fixes in 1 and 4.
- code.html: 53, 194-227, 249-265, 293-320, 340-520, 2553, 2719, 2775-2776, 2892, 3716-3721.
- Not tested: a real phone, notch padding, or the shorter page left when browser bars show.

## Problems, worst first
1. **[critical] The Merge button is broken on the smallest phone.**
   - Player sees: a thin gold strip with "ERGE", cut-off food and stats, and text running over the portrait.
   - Evidence, 667x375: card 109 px wide, gold button 23 px wide, "Merge x2" 63 px, stats line 79 px. The card clips both. At 740x360 (size-740x360-battle.png) the button is about 46 px, still narrower than its text.
   - Cause: line 478 gives the portrait a fixed 58 px column, and the food box takes 96 px (line 357).
   - Fix, at the end of the CSS: `@media (max-height:520px) and (max-width:780px){#dock{grid-template-columns:62px minmax(0,1fr) auto}#dock #units .hc.merge{grid-template-columns:36px minmax(0,1fr)!important;gap:3px 5px;padding:0 6px 6px}#dock #units .hc.merge .cart{width:36px}#dock #units .hc .cmerge{padding:2px 3px}#dock #units .hc .cmerge em{font-size:14px}#dock #units .hc .cbonus{display:none!important}#dock #units .hc.merge .csend{font-size:9px}}`
   - Tried at 667x375: button 69x64 px, text fits, nothing clipped. My trial also cut Next and Refresh to 38 px, which clipped the Next picture, so leave those at 44 px. That costs each card about 4 px; recheck. Not tried at 740x360.
2. **[high] The deck screen shows no cards to choose from.**
   - Evidence, 667x375: the eighth deck slot wraps to a second row, so the tabs start at y 295 and the card grid at y 339. The fixed footer covers everything from about y 308. At 740x360 only the top strip of the first row shows (grid y 266, footer from about y 290).
   - Fix: in the short-screen block set `.deckpg #dkDeck .slot{width:50px;height:50px}` (line 319 has 56x68; eight at 50 plus gaps is 435 px, and about 440 is free). Set `.deckpg .cx-title .tag{display:none}`, `.deckpg .cf{padding:4px 20px;gap:8px}`. The gap also separates Back, Default deck and To battle, which touch now. Not tried live.
3. **[high] The knight's role is cut off on hand cards.**
   - Player sees: "W..." at 667 and "WALK..." at 740, so the walker/ranged/flyer triangle cannot be read in words.
   - Evidence: the word needs 62 px and gets 37 px at 667x375. Line 319 forces 15 px with `!important`, beating the 9 px phone rule on line 390.
   - Fix: in the block from problem 1 add `#dock #units .hc:not(.merge) .crole{font-size:11px!important;letter-spacing:0}`. With only the narrower food box, "WALKER" already fit at 15 px (58 of 58 px), but with no room to spare.
4. **[medium] The 667 px menu splits two names and wraps the bot buttons.**
   - Player sees: "Butterfl / y" and "Scorpio / n", with Hard alone on a second line.
   - Evidence: name box 62 px wide at 13 px text; Hard sits at y 297, Easy and Normal at y 253. 740x360 is fine.
   - Fix: `@media (max-height:520px) and (max-width:700px){#menu .pick b{font-size:11px;overflow-wrap:normal}#menu .foot #diffs{flex-wrap:nowrap;gap:6px}#menu .foot button{padding:9px 8px;font-size:14px}#menu .foot button.go{font-size:19px}}`
   - Tried at 667x375: whole names, one row of buttons.
5. **[medium] The dossier buries its text and its buttons.**
   - Player sees: a wide picture cropped to the scorpion's tail and eyes. The choose buttons are more than one screen down.
   - Evidence: "Choose and start" is at y 786 on both phones, over twice the screen height. Strengths start at y 353.
   - Fix: at max-height 520px set `#clsInfo .art.kn.big{height:90px;margin-top:22px}` and make the button row stick, as upright phones do (line 513): `#clsInfo .dr>.row{position:sticky;bottom:0;background:var(--bone);padding:6px 0;z-index:2}`. The scrolling box here is #menu, so check that it sticks. Not tried live.
6. **[medium] Several battle labels are tiny.**
   - Evidence: Auto, Pause and the food rate are 9 px; Next is 8 px. The field is drawn at 0.50 scale on 667 and 0.55 on 740, so the role mark over a knight (12, line 2553) is about 6 px and normal damage numbers (21, line 2719) are about 10 px.
   - Fix: at max-height 520px set `#dock #autoBtn,#dock .acts button{font-size:11px}` and `#dock .food small,#dock #units .card.next small{font-size:10px}`. In draw() use `Math.max(12,9/scale)` for the role mark; in drawOver() multiply z by `Math.max(1,.62/scale)`. Text only: no knight size or combat change.
7. **[low] The enemy name is cut at 667.**
   - Player sees: "Butterflies..." with its sigil missing.
   - Evidence: needs 132 px, has 128 px at 18 px text.
   - Fix: `@media (max-height:520px) and (max-width:700px){.who{font-size:16px}}`, placed after line 432, which sets the 18 px minimum.

## Working well
- The whole field, both nests and the dock fit at both sizes with no page overflow.
- Pause and end screens keep their main buttons on screen; Resume and Rematch are 52 px tall.
- Hand cards are 109x78 px or larger, and Auto and Pause are at least 40 px tall.

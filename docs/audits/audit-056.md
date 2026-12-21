# Audit 056: pause screen and how-to-play text (length, scannability, accuracy against the code)

## What I looked at
- Images: `pause.png`, `battle-merge-hand.png`, and my own bottom-of-scroll and desktop shots of the pause screen.
- code.html: 123-129, 159, 490, 521 (CSS); 537, 545-551, 573-586 (HTML); 784-845 (tuning, cap, merge, playCard); 943 (role bonus); 1050 (canHit); 1408-1424 (disasters); 1516-1523 (waves, overtime, crumble); 2849-2867 (reachText, quickStart, coach, menu); 3526-3557 (input, pause, quit).
- Two headless runs. The first measured the current pause page at 6 sizes and tried P, Escape, Resume, Quit and an online match. The second listed the army cap per knight and tried a rewritten page.

## Problems, worst first

**1. [high] "You can field 12 knights" is false.** The cap is 12 *weight slots*, not heads (`slots()` line 791, `capFull` line 793: 25 raw cost is one slot). Worked out from the game's own data, the army is full at 4 Emperor Scorpions or Bombardiers, 5 Stag or Rhino Beetles, 6 Bullet Ants, but 23 Pseudoscorpions or 36 Fruit Flies. A beetle player told "12" is refused with "Your army is full" at about 5.
Fix: line 583, delete the "12 knights" half. If it must stay: "Big knights fill your army faster than small ones." Text only, no balance change.

**2. [high] The rules can only be read in the middle of an offline match.** "How to play" exists only inside `#pause` (line 576). The menu has none (checked at runtime). In an online match `pause()` (line 3551) only shows "An online match can't be paused", so there are no rules at all. The first-match tips (`coach`, line 2853) run once, then never again.
Fix: add a "How to play" button to the menu's `.foot` row (line 549) that opens the same `#pause` page with the title changed to "How to play", Quit hidden, and Resume reading "Back". Close it with `show("menu")`, not `state="play"`. Do not reuse `$("resume").onclick` unchanged: it always sets play.

**3. [medium] On phones the page is a 143-word stack of small text that runs off the bottom.** 14px text, seven paragraphs, in one 560px column. Content height against the screen: 435 of 375px (667x375), 439 of 360 (740x360), 442 of 390 (844x390). In `pause.png` the Refresh line is cut off, with no sign that the page scrolls. "Playing a knight" and "Merging" are two-line sentences rather than steps.
Fix, tested, no scrolling at all three sizes (page 318-335px tall) with text raised to 16px: use the text below and, inside `@media (max-height:520px)`, after line 521 so it wins:
`#pause .page{max-width:760px} #pause .rules{display:grid;grid-template-columns:1fr 1fr;gap:6px 22px} #pause .rules h2{grid-column:1/-1} #pause .rules p{margin:0;font-size:16px;line-height:1.25}`
- **Win.** Break their nest. At 0:00 both nests crumble, so the healthier one wins.
- **Food.** Cards cost food. It fills by itself to 10, twice as fast in the last minute.
- **Play.** Drag a card onto your side, or tap it, then the field.
- **Roles.** ■ walkers beat ● ranged beat ▲ flyers beat ■ walkers.
- **Merge.** Holding a pair? Tap the gold Merge panel, then the field, for one stronger knight. (wording adjusted a little after the test)
- **Disasters.** One tap. They strike the enemy after 1 second.
- **↻ Refresh.** 3 new cards for 1 food.
- **Auto.** Plays your cards for you.

**4. [medium] The two things a new player needs most are missing or unclear.** Food is never explained: the text says it "doubles" and is spent, but not that cards cost it, that it fills by itself, or that it stops at 10 (`KC.elix`, line 786). Merging says what you get but not how: you must press the gold MERGE panel, because tapping elsewhere on the card sends one (`.cmerge` check, line 2778). "At half price" also reads as if the whole merge is half price; the real rule is that each *extra copy* costs half (`mergeCost`, line 821), so a pair of 5-food Stags costs 8, not 5. The Auto button, on screen all match, is explained only in the Keys line, which phones hide (line 490).
Fix: the Food, Merge and Auto lines above; the card already shows the exact merge price and bonus.

**5. [medium] "Quit match" ends the match on one tap, next to Sound.** `pQuit.onclick=menu` (line 3557) clears the match at once: after one click the run showed the menu and `R` empty. The button is 109x34px, 10px from the 97x34px Sound button; both are under the 44px touch minimum.
Fix: first tap changes the label to "Tap again to quit" for 3 s, second tap calls `menu()`; reset the label in `pause()`. Add `#pause .row button{min-height:44px}` and `#pQuit{margin-left:auto}`.

**6. [medium] The page says P is the pause key, but P and Escape do not resume.** The key handler starts with `if(state!=="play")return;` (line 3544). In the run, P then Escape both left the state at "pause", and focus was on the page body, so Enter does nothing either. Desktop players must find the mouse.
Fix: before that line, `if(state==="pause"&&(e.key==="p"||e.key==="P"||e.key==="Escape")){$("resume").click();return;}`, and `$("resume").focus()` at the end of `pause()`. Change the Keys text to "P pause / resume".

**7. [low] "Knights march down one path and fight whoever they meet" hides the main exception.** Many walkers cannot hit a flyer overhead (`canHit`, line 1050): Dung Beetles reach flyers "only when they dive or land" (`reachText`, line 2849). A player who sees a beetle walk under a butterfly thinks the game is broken.
Fix: drop "The field" (the coach already says it) and, if space allows, add to Roles: "Many walkers can't reach flyers overhead."

## Working well
- Most facts are correct: food doubles for the last minute (180 s of 240), crumbling at 0:00, +60% per merged copy, 1-second disaster warning, 1-food refresh, free insects every 20 s, and the role triangle.
- Resume is the first, biggest, red button (180x52px) and is always visible without scrolling. Keep that.
- The bold lead word on each rule, the same role shapes as on the field, and hiding Keys on phones are all right.

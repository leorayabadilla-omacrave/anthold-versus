# Audit 050: Disaster cards and casting (choosing, warning, target preview, result feedback)
## What I looked at
- code.html: 170-178, 319 and 378-436 (banner and card CSS), 695-710, 820-848 (card info, playCard), 1062-1080, 1270-1426 (engine, warning, cast), 1429-1440 (bot), 2562-2656 (drawing), 2766-2850 (hand, deck, HUD), 3524-3543 (input).
- shots\deck-cards.png, and two headless runs at 844x390 with real taps and drags. All eight disasters were cast and captured from the enemy side, and three from yours. Images are KIT\tmp\050*.png; 050-s1.png and 050-s2.png are contact sheets.
- Online play is hidden in the menu (line 218), so I left it out of the ranking.

## Problems, worst first
1. **[high] The red warning marks the wrong ground.**
   - Player sees: one half of the field pulses red, so knights on the other half look safe. They are hit too. For Boulder, Sunbeam and Tornado only a small patch at the caster's own nest pulses, with no path or direction.
   - Evidence: `drawDisasters` line 2583 treats hail, fire, rain, gale and quake as "half the field", but in the engine (1316-1326) only hail checks the half. In my run an enemy Earthquake damaged 9 of my knights, and all 9 stood outside the red area. The pulse is also faint: opacity swings from 0.02 to 0.26 (050b-quake1-warn, 050b-boulder1-warn). The quake's crack (2574) covers the same wrong half.
   - Fix: in line 2583 use half the field for hail only; 0 to WW for rain, gale, quake and fire; nest to nest for boulder, sun and tornado, with 5 chevrons pointing in the travel direction. Set opacity to `.3+.12*Math.sin(clock*14)`. Ring the feet of each knight on the target side in EMBER, skipping flyers for quake, fire and boulder. In `disIntro` use `lo=0, hi=WW`. Drawing only, no balance change.

2. **[high] Dragging a disaster card does nothing, with no message.**
   - Player sees: knights are dragged onto the field, and the pause help teaches that. The same drag with a disaster is ignored. A finger that slides 15 px during a tap also cancels it.
   - Evidence: line 3534 sets `drag=null` when a non-knight card moves more than 14 px. I dragged Earthquake to mid-field: food stayed at 10, nothing was cast, no toast appeared. A 15 px slip gave the same result.
   - Fix: remove the `SP[...]` test and its `else drag=null` in that pointermove handler, so disasters set `place` as knights do. The existing pointerup handler then calls `playCard`, which already ignores the spot for disasters. Do this together with problem 3.

3. **[high] One tap spends the card at once, with no preview of who it hits.**
   - Player sees: the first tap on a knight picks it up; the first tap on a disaster fires it. A mistaken tap on Earthquake loses 5 food, about 8 seconds of income at 0.6 a second.
   - Evidence: `armCard` line 3528 calls `playCard` straight away. My single tap took food from 10 to 6 and started the Hailstorm. An older aiming preview (2565) is still in the code, but nothing sets `aim` to a disaster any more.
   - Fix: delete the line 3528 shortcut so the first tap arms the card, and a second tap or a tap on the field casts it. In `drawOver` at the `place` block (2725), if the card is not in `SP`, draw the area and foot rings from problem 1 plus "Tap again to cast" instead of the knight drop zone. Exempt disasters from the tip toast at 3530, or reword it. Use one shared function for the preview and the warning.

4. **[high] The card never says what the disaster does on a phone.**
   - Player sees: "EARTHQUAKE / DISASTER" and a picture. All eight cards carry the same word, and the lower right of the card is empty.
   - Evidence: `.cchips` and `.cdesc` measured `display:none` at 844x390 (line 319), and the full text is only in `title`, which touch cannot open. On the deck screen `cardInfo` (829) prints "hits the whole field" for all eight. That is false for Hailstorm (enemy half only) and misleading for Boulder, Sunbeam and Tornado, which roll along the path.
   - Fix: add `tip` to each `DIS` entry and use it for `role` and `stats` in `cardInfo`: hail "Hurts their half", rain "Slows walkers, grounds flyers", gale "Blows them back", boulder "45 to each walker", quake "Stuns walkers 2 s", sun "Burns along the path", tornado "Drags and stuns", fire "Burns walkers 5 s". CSS: `#dock #units .hc.dis .crole{white-space:normal;font-size:12px;line-height:1.1}`.

5. **[medium] Nobody is told what the disaster achieved.**
   - Player sees: weather, then nothing. There is no damage number, no count of knights felled and no nest loss. The end card has no line for it.
   - Evidence: `R.pops` is filled only by knight blows (1161), never by `hurt(...,"dis")` or `hurtBase(...,"dis")`. The enemy Earthquake took my nest from 1900 to 1786 with no number shown. The engine already fires an `end` event (1338), but the handler (1420) ignores it.
   - Fix: in `disEngine`, count on the active event: knights whose hp drops to 0 or below in `damage`, and hp lost in `damageBase`. On `end`, toast "Your Earthquake: 3 felled, nest -114" or "Their Earthquake: ...". Also push one big pop over the nest in `damageBase`, and "-45" for each boulder hit.

6. **[medium] A queued disaster disappears after you pay for it.**
   - Player sees: if another disaster is running, your food and card go, and nothing happens for seconds. It looks like a lost card.
   - Evidence: `cast()` returns true for a queued card, and the toast fires only when its warning starts (1420). I cast Earthquake during an enemy Tornado: 5 food was gone, no toast appeared, and it landed 6.6 s later. The two waiting places are shared by both sides, so the enemy can fill them; the card then shows only "Queue full" in 9 px text.
   - Fix: in `cast()`, if team 0 and `eng.queue.length` grew, toast "Earthquake is next, after their Tornado". While `eng.queue` is not empty, show the same text in a small `#clashBox`-style chip, and clear it when the warning starts. Change "Queue full" to "Wait" at 11 px.

7. **[medium] The big banner arrives late and covers the result; the real warning is small and sounds ordinary.**
   - Player sees: a 15 px toast for the one second that matters, then a full-width slash at impact, over the enemy's health number at the moment it changes.
   - Evidence: the toast measured 225x30 px. The banner's box is 844x135 px, over a third of the screen height, for 1.6 s starting at impact (`disIntro`, 1421). It hides the "1786" health value in 050b-quake0-hit. The warning sound is `sfx("count")`, the round countdown beep, the same for both sides. A purpose-made `sfx("cast")` (3784) is never called.
   - Fix: split `disIntro` so the banner part runs on `warning` and the shake and cracks stay on `impact`; drop the "strikes in 1 second" toast, and let the banner's small line read "You cast" or "Flies cast: 1 second". Move the banner from `top:9%` to `top:20%`, with `b` at 30 px, so it clears the health bars. Play `sfx("cast")` at the warning, with the `count` beep added for enemy casts.

## Working well
- Disaster cards are easy to tell from knights: blush card, dark red title strip and clear pictures.
- Your banner is black and the enemy's is red with their name, so who cast it is clear.
- The rules are fair: one disaster at a time, a one-second warning and a cap on nest damage. None of the fixes above change combat numbers.

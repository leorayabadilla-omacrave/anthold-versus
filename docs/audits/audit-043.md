# Audit 043: The clock and match phases (countdown, last minute, overtime, crumbling nests)

Short answer: the player feels the 3-2-1-Fight start. The later phases are mostly not felt. Most rounds end before them, and when they come they are one line of small text.

## What I looked at
- code.html: 784-787 (KC), 1074-1079 (hurtBase), 1503-1525 (update), 1526-1543 (endRound), 2494-2511 (nest drawing), 2732-2736 (countdown), 2763 (toast), 2839 (clock), 3625 (say), 3755-3835 (sound and music), CSS 120, 171-178, 319, 487-490.
- Images: battle-start, battle-overtime. Own shots: KIT\tmp\a043-sheet.png (countdown, Fight, overtime, last 5 seconds, crumble, end card) and a043p-sheet.png (my trial of fixes 2 and 3).
- Runs: 56 computer-against-computer rounds on normal, all 8 colonies, 7 pairings each; the same 56 pairings with earlier phases; and one staged round through every phase with all sounds logged. Two computer players are not real players, so read the round lengths as a guide.

## Problems, worst first
1. **[high] Most rounds never reach overtime.**
   - Player sees: the round just ends. Double food and the crumble are rules they read about but rarely meet.
   - Evidence: median round 140 s (60 to 283). Only 13 of 56 passed 3:00 and 9 of 56 reached the crumble. The commit that made knights march 1.5x faster shortened rounds, but KC.ot is still 180 and KC.round 240 (line 784).
   - Fix: KC.ot 180 -> 120, keep KC.round 240. In my second run 29 of 56 rounds were still going at 2:00, so about half would see overtime. Do not also cut KC.round to 180: with both cut, 23 of 56 rounds ended up in the crumble. Change "Food doubles in the last minute" to "last two minutes" (line 577) and "3:00" in the comment on line 783. This is a combat number: food doubles sooner and nest regrowth (termites) stops sooner (line 1260), so it needs a balance retest.

2. **[high] Overtime and the crumble are announced by the smallest message in the game.**
   - Player sees: a small black tag at the top for 2.6 s, in the same style as "merged into one stronger knight". A disaster gets a full-width slash banner; the turning point of the round does not.
   - Evidence: say(-1, ...) at 1522 and 1523 uses the toast: 15 px text in a 199x30 px box. Any later toast replaces it at once. No sound plays for either change (the only cues are the music running 15% faster with a horn, and a soft hiss). The crumble does not even shake the screen.
   - Fix: replace each say() with the existing banner, for both seats: `for(const i of[0,1])clashBanner(i,"Overtime","Double food","foe");sfx("rally",{x:WW/2})` and `clashBanner(i,"Nests crumble","The healthier nest wins","foe")` with R.shakeT=30. Tried at 844x390: it reads instantly and clears in 2.2 s. It covers part of the top bar for that time.

3. **[high] The last ten seconds have no countdown.**
   - Player sees: 0:04 looks the same as 3:04. Same ink colour, same size, no tick.
   - Evidence: at 0:04 the clock is 16 px in rgb(23,17,14), the same as at the start (line 2839 changes only the text). In the sound log from 5.5 s before zero to the crumble there was no clock sound; the one "count" was a disaster warning, which uses the same beep (line 1420).
   - Fix: in hud() add `$("rnd").classList.toggle("hot",!!R.ot);$("rnd").classList.toggle("last",KC.round-R.t<=10&&R.t<KC.round)`, with `#rnd.hot{color:var(--ember-d)}#rnd.last{font-size:26px}` after line 490. In update(), after R.t+=DT: `{const l=KC.round-R.t;if(l>0&&l<10&&Math.ceil(l)<Math.ceil(l+DT))sfx("count");}`. Tried on screen with the text cut to "0:07": 26 px fits and the bar stays 38 px high. Drop the " · overtime" suffix too (audit 026 has the layout reasons).

4. **[medium] The crumble looks and sounds like a fault, and does not say how it ends.**
   - Player sees: both nests turn pale and stay pale, with a non-stop thud, for up to a minute. Nothing falls off them, and nothing says the healthier nest wins.
   - Evidence: hurtBase() sets flash 8 and calls the nest sound on every tick: 1,187 calls in 10 s, let through up to about 8 times a second (0.12 s gap, line 3757). From 1500 and 1200 health with no fighting, the crumble took 58 s. (Audit 018 covers the pale drawing.)
   - Fix: in hurtBase(), `if(kind!=="ot"){b.flash=8;sfx("nest",{x:b.x});}`. In the crumble branch at 1523, once a second, `sfx("nest",{x:R.bases[0].x})` and 6 dust puffs per nest (R.puffs.push, as nest smoke does at 2511). The banner in fix 2 gives the rule.

5. **[medium] The end card tells the wrong story after a crumble.**
   - Player sees: "You broke the Ants' nest" and "Nest damage dealt 1900" when the clock did it.
   - Evidence: in the staged round no knight was alive during the crumble, and the card still said that, with 1900 and 1543 damage (endRound 1533 and 1536 count all lost health).
   - Fix: when w>=0 and R.t>KC.round, use `Time ran out. The ${en}' nest crumbled first.` or `Time ran out. Your nest crumbled first.` Rename the row to "Nest health taken off".

6. **[low] "GET READY" cannot be read on dark ground.**
   - Player sees: on the creek map it disappears into the bridge.
   - Evidence: battle-start.png: near-black text on the dark bridge planks, 1.6:1 (needs 3:1). On the sandy Log Hollow map it is fine.
   - Fix: line 2736, before fillText: `ctx.lineJoin="round";ctx.lineWidth=8;ctx.strokeStyle=BONE;ctx.strokeText("GET READY",0,100);`.

## Working well
- 3, 2, 1, Fight: large, central, a beep each and a higher note on Fight. It is under 4 s and the hand can be read meanwhile.
- The battle music really does change in overtime (15% faster, plus a horn). Keep it under the new banner.
- The crumble always finishes the round, and speeds up as it goes (8 health a second, plus 0.4 more each second).

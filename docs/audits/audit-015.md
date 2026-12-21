# Audit 015: Free wave insects and the maggot next to the knights

## What I looked at
- code.html lines 583, 666, 689-694, 1050, 1084-1102, 1161, 1516, 1547, 2137-2222 (`bugSprite`), 2510-2568 (`draw`), 2660-2669 (`drawLarva`), 3841-3846 (`spread`).
- battle-10s, battle-30s, arena7, and staged shots of all 8 class insects plus maggots on both sides: kit\tmp\a015-all.png, a015-zoom.png.
- Sprite measurements for all 8 insects and the maggot at 844x390, and three full bot-against-bot rounds with counters (ants v flies, beetles v scorpions, flies v bees).
- A patched copy of the game (outside the repo) to try the fixes for problems 1, 3 and part of 4: kit\tmp\a015p-all.png.

## Problems, worst first
1. **[high] You cannot tell your insects from the enemy's.** The game teaches "blue is you, red is them", and knights get a coloured ring for it. The insects have no ring (line 2546) and no blue: line 2142 swaps black and red (`B=team?EMBER:INKC, A=team?INKC:EMBER`), so your own insects are red and black too.
   - Average colour, yours v theirs: maggot 113,44,31 v 115,45,32; termite 112,45,33 v 114,46,33; fly 112,48,35 v 124,50,36. Practically the same. Butterflies are reversed: yours is the redder one.
   - **Fix** (picture only, tried, works): in `bugSprite`, `B=isTroop(sp)&&team?EMBER:INKC, A=isTroop(sp)?(team?INKC:EMBER):TEAMC[team]`. Black insects with blue marks are yours, with red marks theirs. The maggot goes from the same colour on both sides to 41,71,110 v 113,44,31.

2. **[medium] Big special callouts are spent on tiny insects.** "CHOMP! 19" pops over a grub just as it does over an enemy knight, so the loudest sign in the game often means nothing. In the three rounds 13%, 18% and 22% of knight blows, and 13%, 16% and 18% of specials, hit an insect or maggot. Line 1161 checks only that the attacker is a knight.
   - **Fix** (picture only): in `land`, change `if(isTroop(u.sp)&&(u.special||d>=18))` to `if(isTroop(u.sp)&&isTroop(t.sp)&&(u.special||d>=18))`. Damage is untouched. This also drops the small camera nudge inside that block, which is right for a grub.

3. **[medium] Health bar and role mark float away from the insect and are knight sized.** The bar is a fixed 32 units (line 2552), about 19 px, as wide as the insect (15-23 px) and the same as a giant knight's. The role square sits about 15 px above a maggot only 11 px tall, so in a crowd it looks like it belongs to something else. Only animated knights get the `headroom` correction (line 2551).
   - **Fix** (tried, works): line 2551 `(sheet?sh*headroom(u.sp):sh*.3)`, and line 2552 `bw=isTroop(u.sp)?32:18`.

4. **[medium] A wave is one red lump, then vanishes under the knights' boots.** Three insects spawn 16 units apart (line 1516) but are about 25-38 units wide, so they overlap by a third or more. `spread()` skips them (it filters on `isTroop`). They are 7-14 px tall and sorted in among the knights, so in a fight only a red scrap shows between the legs (a015-wave2.png).
   - **Fix** (picture only): draw them last at line 2527: sort by `dep(a)+(isTroop(a.sp)?0:20)-dep(b)-(isTroop(b.sp)?0:20)`. In `spread()`, add a second pass for `!isTroop(u.sp)&&!u.sp.forage` with `gap=34`. The sort ran without errors in my copy; the spread pass is untested.

5. **[medium] Nothing in the battle says who these creatures are.** They arrive at 6 s and every 20 s with no message, and add 3.5 to 5.8 extra bodies on screen on average against 5 to 10 knights. The only explanation is half a sentence at the end of "Refresh" in How to play (line 583). The maggot is not explained there at all.
   - **Fix**: at line 1516, on the first wave only, `toast("Small insects join each side for free every 20 seconds")`, skipped while the coach is showing. Move the sentence in line 583 to its own paragraph: "**Small insects.** Three join each side for free every 20 seconds. They are weak and do not count toward your 12 knights. Maggots hatch from botfly victims."

6. **[low] Flies, bees and butterflies of the wave walk.** Line 692 deletes every `TRAIT` key, which includes `fly`, so `b.fly?1.4:1.1` on line 693 is always 1.1. All 8 insects are ■ walkers, including the winged ones.
   - **Fix**: keep them as walkers (safe for balance) and replace the dead choice with `speed:1.1`. Do not turn flight on: that changes combat and needs a balance retest.

7. **[low] The maggot does not look like a maggot.** It is drawn with the termite body (line 666, `plan:"termite"`): a striped insect with legs and antennae, the same as a termite insect. A proper cream grub already exists in `drawLarva("maggot",...)` (line 2660).
   - **Fix**: add a `case"maggot"` to the `bugSprite` switch: five overlapping `blob`s in BONE shrinking to the tail, one band in the team colour, no `legs` or `antler`; set `plan:"maggot"` on line 666.

## Working well
- Size separates them clearly: insects are 7-14 px tall, knights several times that. Nobody will take one for a knight. Do not enlarge them.
- Their part in the fight is modest: 8% to 11% of nest damage in the three rounds. No number changes needed.
- Leaving out foot rings is a good choice; with team colour on the body (fix 1) they stay unneeded.

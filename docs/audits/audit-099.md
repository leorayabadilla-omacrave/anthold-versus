# Audit 099: Animation timing against game logic

Verdict: the core timing is right. The weapon, the damage, the number and the sound all fire on the same tick. The faults are in what happens around that moment: poison and burn, cancelled swings, stuns, and where the hit is drawn.

## What I looked at
- code.html 623-680, 784-785, 1061-1072, 1118-1255, 1498-1502, 2030-2128, 2525-2560, 2690-2719, 2882-2891, 3755-3785, 3853-3860.
- Filmstrips: monarch-attack, stag-attack, bullet-special, fire-attack, bark-attack.
- One headless run (KIT\tmp\audit-099.js): four full rounds (Ants v Scorpions, Crickets v Beetles, Bees v Termites, Flies v Butterflies), 569 s of battle, 4,585 swings, 3,965 blows. It ran game logic without drawing; dropped sounds were counted by applying the game's own 0.035 s limit to game time. Two small staged tests covered flinch and stagger.

## Problems, worst first

1. **[high] A burning or poisoned knight turns into a solid pale ghost and trembles.**
   - Seen: the "just been hit" flash never ends, hiding the art for 2 to 4 s or longer.
   - Evidence: `hurt()` (1070) sets `t.flash=6` on every damage-over-time tick, 60 a second. The pale overlay (2550) shows when flash is over 3. In fire-attack and bark-attack the target is pale in all 16 frames. The flinch also restarts every 3 ticks: I logged 0, .15, .29, 0, .15, .29 without end (about 20 times a second), while a real flinch rises to 1 and settles over .35 s. Flies v Butterflies had 167 knight-seconds of damage over time in 197 s.
   - Fix: at 1070 replace `t.flash=6;` with `if(kind!=="dot")t.flash=6;`. The flame and poison marks still show it. Drawing only.

2. **[high] Hits and arrows are drawn at the feet, so a well-timed blow looks like a miss.**
   - Seen: a hammer or spear meets the chest, but the burst appears on the ankles. Monarch's dart leaves from below her boots and lands on the enemy's foot.
   - Evidence: impact at `posY(t)-8` (1165), shot start and aim at `posY-6` (1147, 1248); a knight is about 100 units tall (`KC.size`). See monarch-attack frames 9-13, stag-attack 9-10 and bullet-special 10-11. Numbers start at -64, which is thigh to waist.
   - Fix: at 1165 use `y:posY(t)-52*Math.pow(t.sp.size||1,.6)` and `ay:posY(u)-52*Math.pow(u.sp.size||1,.6)`. In `draw()` wrap the `R.shots` loop in `ctx.save();ctx.translate(0,-44)` and `ctx.restore()`, which leaves flight time alone. Raise the 1147 muzzle puff by the same 44. Numbers: -64 to -100, words: -92 to -128. Drawing only.

3. **[medium] A heavy hit snaps the victim's swing back to the start, and a lost special is never given back.**
   - Seen: a raised weapon jumps to rest in one frame and starts again. Sometimes the gold charge-up just vanishes.
   - Evidence: `land()` (1163) sets `t.atk=null`. In the staged test the swing went .39, none, 0 on consecutive ticks. It happened 433 times (9% of swings), and 72 were specials: `u.swings` (1228) has already counted them, so the next special is four swings away.
   - Fix, drawing: at 1163 store `t.snapP=t.atk.p;t.snapT=performance.now()/1000` before clearing. In `fightSprite` use `p=Math.max(at?at.p:0,(u.snapP||0)*(1-Math.min(1,(clock-(u.snapT??-9))/.15)))`, so the arm falls back over .15 s. Optional: when `t.atk.sp`, do `t.swings--` so the special is retried. That part touches combat and needs a balance retest.

4. **[medium] Crowded fights drop hit sounds at random, including specials, and a special has no sound of its own.**
   - Seen: the gold burst and "SMASH!" sometimes land in silence, or sound like any large hit. The charge-up is silent.
   - Evidence: `sfx()` (3757) lets one "hit" through every .035 s, first come first served. 1,135 of 4,016 hits (28%) were dropped, 114 of them specials. The "hit" case reads only `kind` and `big`, never `sp`.
   - Fix: in `cosmetics()` (1501) call `sfx(k.sp?"special":"hit",k)`. Add `special:.12` to the gap table and `case"special":tone(130*r,.28,{type:"sine",to:45,vol:.5*far,pan});hiss(.12,{f:1400,vol:.3*far,pan});break;`. At 1228, when a new swing is special, call `sfx("charge",u)`: gap .2, `tone(330,.3,{type:"triangle",to:660,vol:.08*far,pan})`.

5. **[medium] Damage numbers show the blow before armour, not the health lost.**
   - Seen: "42" pops up while the bar drops by about 32. A Camel Cricket that dodges still shows the full number, burst and sound.
   - Evidence: 1161 prints `Math.round(d)`, but `hurt()` cuts it by up to half (1067) or returns on a dodge (1066). In Crickets v Beetles, 5 of the 14 numbers logged were wrong, reading 1.3 times too high (two armour points take 24%).
   - Fix: in `land()` do `const h0=t.hp;hurt(t,d,u,"hit");const real=Math.max(0,h0-t.hp);` and print `real?Math.round(real):"MISS"`. Keep the `d>=18` test for when to show it. Display only.

6. **[low] A stunned knight freezes in mid-swing.**
   - Seen: the weapon stops in the air for up to 1.5 s, then finishes the blow as if nothing happened.
   - Evidence: `if(st.stun>0)continue;` (1206) runs before the swing advances (1217). 121 swings froze (one every 5 s), the longest for 1.5 s; 6 were specials during the leap, so the knight hung in the air.
   - Fix, drawing only: in `fightSprite`, ease the shown `p` to 0 over .15 s while `u.st.stun>0&&at&&!at.hit`, and back over .1 s after. The real `u.atk` stays, so no retest.

7. **[low] The dossier's damage bar overstates fast knights.**
   - Evidence: every swing is followed by at least .3 s of rest (1220), so Housefly's listed 1.6 attacks a second is really 1.08, while Bullet Ant gets its full .6. The bar (2882, 2891) uses `dmg*rate`.
   - Fix: add `const realRate=s=>{const d=Math.max(.45,Math.min(1.1,1/s.rate));return 1/(d+Math.max(.3,1/s.rate-d));}` and use it in both places. Do not change the swing or the rest.

## Working well
- The arm reaches full stretch at exactly .5, the same tick as `KC.impact`, and a special's leap lands on that tick too. Keep both.
- Swing length follows attack rate (.45 to 1.1 s), so no swing is cut off by the next one.
- Logic runs at a fixed 60 steps a second with smoothing between, so slow phones keep blows, numbers and sound in step.

# Audit 087: Deaths (ground fall, flyer drop, fade, ink splat, bodies on the floor)

Short verdict: the ground fall is a good piece of animation. What lets it down is around it: free-wave bugs still use the old cartwheel, the splat is hidden or hangs in mid-air, every knight weighs the same, and nothing is heard when a body lands.

## What I looked at
- code.html 1090-1105 (die), 1498-1503 (cosmetics), 1550 (fallen), 2041-2097 (poseBig), 2118-2126 (fallSprite), 2520-2530 (body drawing), 2546 (ring), 3687 (online guest), 3772 (death sound), 3867 (flush).
- All 40 death filmstrips on one contact sheet; rhino, monarch and kamikaze at full size.
- Run 1: six staged deaths on one lane, shots at 0.1 to 1.4 s, plus living knights over bodies. Run 2: final pose of 40 species, and three auto-played rounds, 80 to 125 s long (197 deaths in all).

## Problems, worst first
1. **[high] About 4 in 10 deaths still use the old cartwheel, and the body falls through the floor.** Free-wave bugs spin, hop up, then sink through the lane while fading, next to knights who buckle and topple.
   - Evidence: 79 of 197 deaths were `bug_*`, plus one maggot. They have no rig, so line 2530 draws them at `f.y, f.rot`. Line 1499 has no floor: by its sums the bug is back at its start height at tick 20, 84 units lower at tick 35 (still 50% visible) and 232 lower at tick 50.
   - Fix: in cosmetics(), after `f.y+=f.vy;f.rot+=.2`, add for unrigged bodies: `if(f.l0===50&&f.y>=f.gy){f.y=f.gy;f.vy=0;f.vx=0;f.rot=Math.PI;}`. They flip once, land on their back and fade there.

2. **[high] The ink splat does no work: hidden under walkers, floating in the air for flyers.**
   - Evidence: the splat is drawn at `f.sy`, the height of death (2521-2523). In monarch, morpho, hawkmoth and swallowtail deaths, black dots hang in the air beside the body after it has landed. Staged: monarch sy 475, ground 520, so 45 units up. For walkers the core is 14x8 units (about 9x5 px on an 844 phone) under a body 140 to 290 units wide; only stray dots show. It is also black for you and red for them, not blue and red (already in audits 011 and 060).
   - Fix, line 2521-2523: use `f.gy` for `f.sy` in the ellipse and dots; start flyers' `grow` on landing: `Math.max(0,Math.min(1,((f.l0-f.life)/60-(f.air?FALL_AIR:0))*4))`; core radii 7,4 to 34,8; dot spread `6+rr()*16` to `24+rr()*40`; colour `TEAMC[f.team||0]`. This also keeps the side readable after the ring goes (problem 5).

3. **[high] A Rhino and a Fruit Fly fall with the same weight.** Same time, same bounce, same dust, so losing a costly heavy feels like losing a swarm knight.
   - Evidence: FALL_GND .6 and FALL_AIR .42 are fixed (2119), the bounce is always .07 of a leg (2124), the dust is always 5 puffs, 13 units apart (1499). Bodies differ by almost 2x (Ladybug 122 units tall, Bullet 202).
   - Fix: only scale the landing, so timing stays in step. In 1499, with `z=f.sp.size||1`, loop `i` from `-n` to `n` where `n=z>1.1?4:z<.85?1:2`, spacing `13*z`, `vx:i*.35*z`, life `24*z`. In 2124 the bounce becomes `.07*L*hop/z`: light bodies hop, heavy ones thud. No shake, no freeze.

4. **[medium] The body lands in silence.** The sound is a falling chirp at the moment of death; the impact 0.4 to 0.6 s later has none.
   - Evidence: `sfx("die",u)` on the first line of die(); sound 3772 is a 520 to 90 Hz tone, 0.2 s. The landing tick in 1499 makes puffs only.
   - Fix: at that tick call `sfx("fall",f)`, and add beside 3772: `case"fall":tone(110*r,.14,{type:"sine",to:48,vol:.16*far,pan});hiss(.07,{f:380,type:"lowpass",vol:.12*far,pan});break;` with `fall:.08` in the `gap` table (3757) so mass deaths do not stack.

5. **[medium] Bodies cover living knights' team rings, in the busiest spot.** The dead knight's own ring and shadow vanish in one frame, so it also stops belonging to a side and looks pasted on.
   - Evidence: rings and shadows (2546) paint at once, but all sprites, bodies included, wait for flush() (3867), so a body always lies over a ring. 425 of 474 sampled bodies (90%) had a living walker within 50 units; `087-over.png` shows the tangle.
   - Fix: line 2520 becomes two steps: loop R.fx for splats and bodies, then `ctx.save();ctx.setTransform(scale,0,0,scale,ox+shake[0]*scale,oy+shake[1]*scale);flush(ctx);ctx.restore();` before the units loop. Bodies then lie under rings. In the splat loop add a flat shadow at `f.gy`: 60x6, `rgba(23,17,14,.18)`, faded with the body.

6. **[medium] Many "dead" knights look like they are crawling.** The face stays up and awake, and wings stand upright. Clearest on Rhino, Mole, Emperor, Carpenter and the butterflies.
   - Evidence: the body turns 1.5 rad but the head only `B*.4` (2087), leaving the face 52 degrees up from the body. Lying pose height, wings and weapon included, is 97% of standing for Vinegaroon, 93% Carpenter, 92% Killer and Atlas, against 53% for Worker.
   - Fix: head angle `B*(.4+.6*(f.drop||0))`. I patched this in the headless page: faces go down on all 40 with no gap seen (`087-lie-fix.png` against `087-lie-now.png`). For wings, change `b0-.8` in 2055 to `b0-1.5` and check the five butterflies by eye; I did not test that one.

7. **[low] The Kamikaze "bursts" but leaves a whole body.** It buckles and lies down like any termite, behind a small red smudge.
   - Evidence: kamikaze-death.jpg, frames 2 to 16; die() pushes ten puffs, then `fallen(u)` as usual.
   - Fix: in die(), after the push: `if(u.sp.boom)R.fx[R.fx.length-1].life=10;`, so the body is gone in 0.17 s (it fades from life 24), and raise puffs from 10 to 24 with speeds doubled. Damage unchanged. The splat fades with it, so give the burst puffs life 45.

## Working well
- The ground fall reads clearly: knees at 0.26 s, topple speeding up to 0.6 s, one bounce, weapon arm straightening to the floor. The dust tick matches the landing (tick 36 ground, 25 air).
- The floor never clutters: at most 4 bodies at once in three matches. Keep the 1.5 s life and 0.4 s fade.
- Bodies keep facing, size, veteran scale and stride. Only 4 of 197 died side-on and swapped drawing, so that needs no work.

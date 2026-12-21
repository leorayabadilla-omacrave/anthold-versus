# Audit 083: Walk cycle of the heavy knights (weight, foot slide, cape and weapon lag)

## What I looked at
- Film strips `shots/film/<id>-walk.jpg` for rhino, stag, dung, weta, emperor, major, bullet, bombardier.
- code.html 2005 (WALK_STEP), 2012-2030 (sideBend), 2037-2106 (gait curves, poseBig, fightSprite), 2109-2117 (gait), draw() ball line, 3842 (spread).
- Headless runs: each knight walking alone, logging the planted boot's world position every frame; a rhino walking on after a fight; all eight together at 3x. Pictures: KIT\tmp\083-after.jpg, 083-sheet.jpg, 083-boot.png. Sizes below are world px (about 0.6 screen px on an 844 wide phone).
- A two-battle log was too short of marching frames to give fair averages, so I do not use its slide figures.

## Problems, worst first
1. **[high] After every fight a knight glides like a statue before it starts to walk.** Its feet stay planted wide apart while the body moves on. The rhino slid from x 354 to about 398 in 0.8 s, about 44 px or a third of its own height, with stA (the fighting stance) stuck at 1. See the first five frames of 083-after.jpg. Cause: gait() line 2113 only lets the legs march once `u.goT>.8` if it fought in the last 1.5 s. It affects all walkers, but wide-stance heavies show it most.
   Fix: in gait() change `u.goT>.8` to `u.goT>.15`. The `u.idleT>.3` rule already stops flicker when it halts.

2. **[high] The dung beetle has a stray spinning ball stuck over its front boot.** A small black ball with a red and cream mark covers the leading foot in every walk frame (083-boot.png), so the step cannot be read. It also turns with the clock (`R.t*u.dir*3`), not with distance, so it spins when he stands still. He already carries the big chained ball, so this is a leftover.
   Fix: in draw() delete `if(u.sp.ball){sprite2(BALL,u.x+u.dir*22,y-10,R.t*u.dir*3,1.6);}`. Keep `ball:1` in the species data. No combat numbers change.

3. **[medium] For its first 1.7 s of marching after a fight the knight walks chest-on to the camera, then pops to the side view.** For the rhino the hammer jumps from in front of him to behind him between two shots 10 ticks apart (083-after.jpg, frames 15 to 16; vw goes 1 to 0.15). The side-view weight rules (`wt`, needs `sd`) are off all that time too. Cause: line 2114, `n-u.foughtT<2500`.
   Fix: use `n-u.foughtT<(u.sqr?2500:500)`, so it stays squared up while standing between blows but turns soon after it marches off. Do this with fix 1.

4. **[medium] Heavies do not land harder than light knights.** Calculated body rise and fall per step: rhino 7.2 px at drawn size 120 (6.0%), emperor 7.6 of 125 (6.1%), weta 7.4 of 120 (6.2%). The worker is 7.3 of 100 (7.3%) and the leafcutter 7.5%. So the big ones bob less for their size. Every footfall also makes the same single dust puff (line 2117).
   Fix: in poseBig's `sink`, change the heavy part from `(.012+.012*Math.sin(...))` to `(.022+.028*Math.sin(...))`, about 3 px more drop for a rhino, with the knees bending to take it. In gait() push 3 puffs instead of 1 when `u.sp.hp>=140`, with x offsets -14, -6, +4.

5. **[medium] The bullet ant's long red scarf hangs like a board.** It keeps one outline through all 16 walk frames; it only tips with the body. The cape sway (`flow`) runs only in the front view (`if(w.cape&&!sd)`). The side view has just the small six-slice `dip`.
   Fix: in poseBig's side branch add to `dip(x)`, for id "bullet" and `r<-1`: `nk*.10*W*Math.min(2,-1-r)*Math.sin(P2*2*t+r*1.4)`. It is zero at the shoulder and grows to the tip, so the wave runs down the cloth. Raise `n` from 6 to 10 slices for this knight.

6. **[low] The dung beetle's chained ball does not swing.** It is tied to the arm and moves 6 degrees either way at the same moment as the arm, so the heaviest weapon shows no drag. Rhino, stag, weta and major weapons move 4 degrees, which suits a two-handed hold.
   Fix: in WALK_SIDE.dung change the last part of `a` from `[6,9]` to `[12,9]`, and the same in tools/rig/side.json so an export keeps it. Check the chain for stretching.

7. **[low] The bullet ant walks like a light knight.** `wt` comes from health only: with 95 health it gets 0.39 of the heavy walk, though it is called "a slow giant" (size 1.25). Rhino, stag, dung, weta, emperor and major get 1.
   Fix: in poseBig use the larger of the present value and `((SP[id].size||1)-1)/.3`, capped at 1. This gives bullet 0.83.

All fixes are drawing only. None needs a balance retest.

## Working well
- The steady march has almost no foot slide: 2% of ground speed on all eight, at most 0.14 px a frame. Keep WALK_STEP and the captured gait curves.
- The body, head and weapon tip follow about a quarter of a bounce after the hips, a good sense of drag. No joint opens up.
- Slower knights take shorter steps (emperor 0.69, dung 0.75 of full length), with a 1.23 to 1.55 s cycle, so none looks like slow motion.

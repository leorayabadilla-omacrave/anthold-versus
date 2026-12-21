# Audit 077: Frame time on phones with a crowd

## What I looked at
- Code: 1503-1530 update, 1571 flashSprite, 2011-2040 sideBend, 2042-2125 poseBig and pools, 2253-2255 sprite queue, 2321-2322 drawNest, 2394-2411 bake, 2489-2570 draw, 3716-3722 resize, 3862-3872 frame.
- Three headless runs at 844x390, dpr 2 (canvas 1688x780), Crickets v Ants, 14 to 23 units on the field.
- **Read the numbers as shares, not phone times.** This PC paints the canvas in software, with other audits running. A phone paints on its graphics chip and should be faster at painting. No real phone was tested. I forced each paint to finish before stopping the clock.
- Where time goes (16 units, about 200 ms a frame): flushing the sprite pictures 127 ms (mostly knights). All other script about 2.5 ms: rules 0.24, posing 0.49, hud 0.14. With the processor slowed 4x and sprite painting off, script took 37 ms a frame (14 knights, 23 units); draw() was 21 ms of it, poseBig 15 ms. **The cost is picture size and scaling, not game rules.**

## Problems, worst first
1. **[high] Every knight is shrunk with the most expensive scaling, every frame.** Player sees: choppy movement and a warm phone when armies meet.
   - Evidence: line 3867 sets `imageSmoothingQuality="high"`, and each knight picture is new each frame, so no scaling work can be kept. Same moment, only this setting changed: high 217 ms, medium 219, low 80. Repeat in another fight: high 215 and 194, low 89 and 64. Side by side, the high and low pictures look the same (average difference about 1 level in 255).
   - Fix: line 3867, use `imageSmoothingQuality=scale>1?"low":"high"` (scale there is already times dpr, 1.26 on this phone). Leave line 3470 (cards) on high. Do this first.
2. **[high] The field freezes when the dock changes height.** Player sees: a hitch, and the ground jumps, in the middle of a fight.
   - Evidence: a 108 s round on this phone size changed the paint key 3 times (`oy` -203.8 and -247.8). Each repaints the arena through `bake()`: 431, 517 and 549 ms measured, because the key on line 2492 contains `oy`. Audits 023 and 035 found the cause: the merge button makes the dock taller.
   - Fix: keep the dock one height. In the phone rules give `#dock #units .hc` a fixed height that already fits the merge row, then check that `baked.key` stays the same when a pair appears. This also stops the field jumping.
3. **[medium] Knight pictures are far bigger than needed.** Player sees: more heat, and possible reloads on phones with little memory.
   - Evidence: each knight is posed on a 1000x712 canvas (2.8 MB) but shown at about 629x448 device pixels. The knight itself fills a median 29% of it, 53% at most (all species, walk, blow and special). 13 fighters plus 2 falling bodies hold about 48 MB, before flash copies. Posing at 0.65 size took 217 ms down to 143; the picture kept its look.
   - Fix: in `poolSprite` (2098) set `z=Math.min(1,Math.ceil(scale*.52*20)/20)`, add z to the pool key, size the canvas by z, and set `c.z=z; c.q=Q*z; c.k` times z. In `poseBig` multiply the three posing `setTransform` calls and Y0's pad by `Z=c.z||1`. The working test patch is small text replacements. After 1, the extra gain is mainly memory and pose painting. Do not trim the canvas sides: special moves reach x 210 to 930 of 1000.
4. **[medium] New knights stutter on their first march.** Player sees: a small hitch as a species first walks out.
   - Evidence: `sideBend` (2012) builds 13 bent paintings pixel by pixel, at most one a frame. On this PC 4 to 18 ms for the first and 2 to 8 ms for each other one. At 4x slower: 23 to 56 ms first, then 15 to 25 ms each. A 60 fps frame has 16.7 ms. Nothing prepares them early.
   - Fix: during the 3 second countdown (`R.count>0` in `frame`, after draw) build one missing pose a frame for the knights in both decks: `sideBend(id,SIDE_IMG[id],WALK_SIDE[id],-1+i/6)` for the first empty `SIDE_BENT[id].c[i]`, guarded by `ready(SIDE_IMG[id])`. Start with your 3 hand cards. Finished poses are kept for later rounds.
5. **[medium] A slow phone gets no help, then plays in slow motion.** Player sees: a weak phone stays choppy all match; below 15 fps the clock itself runs slow.
   - Evidence: DPR (3715) is always up to 2, and nothing measures frame time. `frame` (3864) keeps at most 4 steps, so under 15 fps time is lost. Dropping dpr 2 to 1.5 took 217 ms to 163.
   - Fix: `let QCAP=2` and `DPR=()=>Math.min(QCAP,devicePixelRatio||1)`. In `frame`, while playing, average the gap between frames, ignoring gaps over 250 ms. If it stays above 28 ms for 3 s, set `QCAP=1.5;resize()` once. Never raise it mid-round, and store it so the next match starts there. The switch costs one repaint.
6. **[low] Two empty full-field pictures are painted every frame.** Player sees: nothing, only waste.
   - Evidence: the `baked.nests` layers are 2016x780 each (6.3 MB each) and hold 0 coloured pixels, because `drawNest` (2322) returns at once when the pixel nest is loaded. Skipping them saved 21 to 37 ms of about 200.
   - Fix: in `draw()`, start the nest loop with `if(baked.nestSpr[i])return;`. In both `bake()` nest lines, build a layer only when `!nestSpr[i]` (else null).

Items 1, 3 (0.65 size, trimmed sides in the test) and 6 together: 217 ms down to 39 ms a frame in the same fight. Knights unchanged in size, speed and count; no combat numbers touched.

## Working well
- Rules and score strip are cheap: update() 0.24 ms and hud() 0.14 ms a frame here. `setT` and `setS` only touch the page when a value changed. Leave them alone.
- Fixed 60 steps a second with in-between drawing keeps game speed steady down to 15 fps.
- Reusing one canvas per knight, and stamping dust from one small picture, are the right ideas.

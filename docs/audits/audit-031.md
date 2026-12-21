# Audit 031: Pile-up at mid field (KC.gap, KC.rank, BODY, spread())

**Verdict: not yet a line fight.** For the first seconds of a clash it is a pile. After that it becomes a single-file queue, often reaching back to the nest, with knights at the back swinging at nothing. The good news: it can be fixed in the drawing code alone, with no change to balance.

## What I looked at
- code.html 784 (KC), 1118-1131 (BODY, pickTarget), 1236 (queue rule), 1519, 1548-1552 (laneY, dep), 2527-2528 (draw order), 3836-3845 (tween, spread).
- battle-60s, battle-crowd-133s, battle-overtime and arena0 to arena7. **Caution:** the library stills draw only the last 24 ticks, so spread() has moved knights 26 units at most. They look worse than settled play. My numbers below ran spread() on every tick.
- Real bot rounds of ants-beetles, flies-bees, scorpions-crickets and butterflies-termites, first 90 s, sampled twice a second (510 samples, 505 of them mid-fight), 60 draws a second.
- A staged ants v beetles clash, 10 s in, before and after a trial fix (KIT\tmp\a031-g2.png: top = now, bottom = trial). The trial is KIT\tmp\a031.py. The flyer version of this picture timed out, so the trial is not seen with flyers.
- Units: 1 world unit = 0.63 px at 844 wide. A standard knight's body is about 68 units wide.

## Problems, worst first
1. **[high] Knights at the back swing at empty air, far from any enemy.** The rules let a whole army attack from almost one spot (10 ants stood within 36 units, x 666-702). spread() then draws them 66 units apart in single file: the last ant was drawn 442 units (278 px) behind its true place.
   - Evidence: 351 of 1,003 melee swings (35%) were drawn more than 140 units (88 px) from the nearest enemy, and 89 (9%) more than 250. The largest shift was 687 units, half the field.
   - Fix (line 3845, drawing only): file three deep. Change `gap=66*` to `gap=30*`, count k along the file, and ease `u.row` toward `[0,-13,13][k%3]` by .08 a frame. Line 1552: `const dep=u=>laneY(u)+(u.row||0)`. Knights in the same row stay 90 units apart.
   - Trial result: swings beyond 140 fell from 35% to 19%, beyond 250 from 9% to 2%. The largest shift fell from 687 to 347. Swing counts and round clocks matched almost exactly. Cost: more overlap inside a side. If it looks too tight, try gap 36-40 (not tested).

2. **[high] The "ranks" depth code never runs: everyone stands on one line.** Line 1549 reads `u.ly ?? LANE_DY[...]+(stagger)`. Line 1519 sets `u.ly` for every unit on every tick, so the stagger after `??` is ignored.
   - Evidence: depth offset was 0 in all 5,126 knight samples. In the top picture all feet share one baseline, and the "back ranks first" sort at 2527 has nothing to sort.
   - Fix: use `u.row` from problem 1 and delete the dead stagger from laneY. Do not just add brackets: laneY feeds posY, which the rules use for the morpho's dazzle range (1115) and for shots.

3. **[medium] The first seconds of every clash are a real pile.** spread() moves a knight at most 1.1 units per drawn frame, 66 units a second, while a file needs 200-440 units to open.
   - Evidence: by that cap, a 442-unit shift takes at least 6.7 s at 60 Hz. KIT\tmp\a031-now-a.png shows a crowd before it has opened: one black and red lump. The step is per frame, so a 120 Hz phone opens files twice as fast.
   - Fix: problem 1 cuts the usual distance by more than half. Also pass frame time in: cap `66*dt`, easing `1-Math.pow(.85,dt*60)`.

4. **[medium] The two front knights overlap, so there is no visible front.** spread() files each side but ignores the other. BODY (34) keeps walkers 68 apart, but line 1125 sets it to 0 if either one flies.
   - Evidence: true gap between fronts, median: flies-bees 36 units (23 px), butterflies-termites 53, ants-beetles 55. In the top picture the leading ant is hidden behind the beetles.
   - Fix (drawing only): when the true gap is 0 to 80, start each file from the midpoint: `lim=mid+d*(air?-24:-10)` with d = 1 for blue, -1 for red. Trial medians: flies-bees 51 to 87 drawn, ants-beetles 71 to 88, butterflies-termites 78 to 100. Do not change BODY: that alters reach and needs a balance retest.

5. **[low] KC.gap 14 and KC.rank 3 do not make ranks.** A walker stops only when 3 stopped allies stand within the next 14 units, a fifth of a body. Anyone with a target attacks before reaching that check, so it rarely shapes the fight.
   - Evidence: 10 ants within 36 units although the rule was on.
   - Fix: leave the numbers alone. Raising gap changes how many knights can hit at once, which is a combat change needing a balance retest. Correct the comment at 1236 so nobody tunes it for looks.

6. **[low] Flyers hang over their own walkers.** Air and ground are filed separately from the same front.
   - Evidence: ants-beetles, 97 of 430 flyer and walker pairs on one side (23%) were under 40 units apart. The trial did not help: it rose to 205 of 423.
   - Fix to try after problem 1: start the air file one gap further back when that side also has walkers fighting. Not tested.

## Working well
- Keeping spread() out of the rules is the right design: looks can be tuned without touching balance.
- Sides stay on their own side: no crossing in three of four match-ups. Crickets-scorpions crossed in 16% of samples; its vaulting and burrowing knights are meant to get behind the line.
- Blue and red floor rings make sides clear once knights are spaced out.

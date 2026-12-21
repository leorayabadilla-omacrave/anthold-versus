# Audit 082: Walk cycle, light knights (worker, fire, camel, pseudo, alate, tworker, leafcutter, army)

## What I looked at
- The eight `<species>-walk.jpg` filmstrips, the scorpion colour sheet, and the side-on march paintings (WALK_SIDE) with their arm data drawn on top.
- code.html 1011-1034 (spawn), 1550, 2005, 2031-2084 (walkFoot, poseBig), 2102-2117 (fightSprite, gait), 2529-2549 (draw); tools/rig/export_side.py.
- Two headless runs. Run 1 recorded the real boot, body and head positions on every frame for 2.5 s per species. Run 2 checked start phase, stopping and leg reach. "Units" are world px; at 844x390 one unit is 0.63 screen px.

| knight | steps a minute | planted foot drift | head rise and fall | arm swing data (rear, front) |
|---|---|---|---|---|
| worker | 137 | 0.5 or less | 3.1 | 7, 16 |
| fire | 122 | mostly 0.4, one 1.4 | 3.3 | 5, 5 |
| camel | 204 | 0.4 or less | 2.9 | 13, 13 |
| pseudo | 192 | 0.3 or less | 2.1 | 10, 10 |
| tworker | 105 | 0.4 or less | 2.8 | 9, 5 |
| leafcutter | 118 | 0.4 or less | 3.3 | 12, 6 |
| army | 154 | 0.4 or less | 3.2 | 15, 9 |
| **worker, merged x2** | 137 | **3.7 to 3.9** | 3.6 | |
| **worker, merged x3** | 137 | **7.8 to 8.2** | 4.0 | |

Drift was measured over 31% of the cycle, the flat-footed part of each step.

## Problems, worst first
1. **[high] Merged and veteran knights skate.** Their planted foot slides backward on every step: about 2.4 screen px at x2 and 5 px at x3. draw() (2529) enlarges them by 1.15, 1.3 and 1.18 (VET.scale), but gait() (2114) works out the step length without that enlargement. The veteran case is read from the code, not measured.
   Fix, in gait() line 2114: multiply `step` by `(u.vet?VET.scale:1)*(u.star>1?1+.15*(u.star-1):1)`. Drawing only.
2. **[high] The pseudoscorpion has a hole through each claw while marching.** The arena shows through both claws in pseudo-walk.jpg. The march painting has two fully enclosed clear patches, 383 px at x30-54 y157-179 and 368 px at x279-307 y173-190. On the colour sheet the claws are solid rust.
   Fix: in export_side.py one(), before recolor(), fill enclosed clear areas inside the claws with the median colour of their edge, then run it for `pseudo` only. Do not fill gaps for every knight: some gaps are real.
3. **[medium] A knight that stops freezes in mid-step, then shuffles into place.** With a worker stopped dead, the pose did not change for about 20 frames (0.3 s), then took about another 0.3 s to set its feet. In queues this looks like a paused game.
   Fix, gait() line 2112: change `u.idleT>.3` to `u.idleT>.1`. Check that a queue which keeps starting and stopping does not flicker; if it does, use .15.
4. **[medium] Camel and pseudo look like a walk played fast.** They take 204 and 192 steps a minute with the same walk as the 105-a-minute termite. The step-length limit of 1.15 (line 2115) is reached by every knight here except tworker, so extra speed only makes the legs go faster. The legs are already 99.5 to 99.9% straight at that limit, so the hips must drop too.
   Fix: raise the limit 1.15 to 1.3, and in poseBig add `W*.045*Math.max(0,q0-1.15)/.15` to `sink`. Camel falls to about 180 steps a minute, pseudo to about 170. March speed does not change. Re-measure foot drift afterwards.
5. **[medium] The Fire Ant's arms are nearly still.** Both arms are set to 5 degrees, the lowest pair of these walkers, against 7 and 16 for the worker in almost the same pose. In fire-walk.jpg the front hand hardly leaves the thigh. The data also ties the spear to the front arm, while the film shows it at the rear hand.
   Fix, WALK_SIDE.fire.a: held item `[0,-188,-28,-34,-20]`, swing `[6,14]`. Make the same change to `arm.fire` in tools/rig/side.json (its units differ) so an export does not undo it. Check the shaft for bending.
6. **[medium] All seven walkers share one body rhythm.** Body rock is 4.4 to 5.0 degrees for every one, and head movement is about 2 to 2.5% of height. The weight term `wt=(hp-40)/140` (2055) gives them only 0 to .16, so raider, builder and skittish cricket move alike.
   Fix: add `const WALK_LEAN={army:.05,camel:.04,tworker:-.03}` and add `W*(WALK_LEAN[id]||0)` to the side-on `g.rotate` (2079). Let tworker use `wt` of at least .45, so it rocks and sinks under its load.
7. **[low] The alate never marches, and its legs hang still in flight.** It is airborne for its whole advance (stride 0, height 52 in the run). Its legs sway only .05 of a leg, about 2 screen px, so 16 frames show almost the same leg pose.
   Fix, poseBig `sw=.05*Math.sin(...)`: use .12, and `+far*2.2` in place of `+far` so the two legs trail out of step.

## Working well
- Normal-size foot planting is very good: nearly every step drifts under half a unit. Keep the ground-driven stride.
- Knights dropped together are not in lockstep: three workers were at .99, .32 and .72 of a cycle.
- Legs bend, pass and push off like a human walk, and the head stays steady. Do not add more bounce.

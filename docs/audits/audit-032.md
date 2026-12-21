# Audit 032: Flyer height band (AIR, VIEW.air, headroom, overlap with walkers and health bars)

## What I looked at
- code.html: AIR and posY (1040-1063), dazzle (1115), flyer rest and dive (1198-1203), stepShots (1246), draw() bars and sprites (2528-2562), sprite2 and flush (2254), resize and VIEW (3718-3725), spread() (3844), frame() (3856 on), toast and merge card CSS (471-490).
- Run 1 (touch, 844x390): butterflies v ants and bees v flies, 40 samples each, reading the real pixel box of every knight; then five butterflies forced to height 130 over beetles on all six arenas at 844x390, 667x375 and 932x430. The run timed out before 740x360 and 1366x768.
- Run 2: a throwaway test of a new height rule (24 samples before, 24 after; different random fights and arenas), plus VIEW.air at 1366x768.
- Pixel sizes below are CSS px. "Clear" is the gap from the top bar to the flyer's health bar.

## Problems, worst first
1. **[high] Flyers do not look airborne on a phone.** They hover with their feet at a walker's waist, so both read as one knot.
   - Evidence: VIEW.air is 0.49 at 844x390 (scale 0.63). Fly heights of 50-80 become a lift of only 15-25 px, and butterflies' 95-130 only 29-40 px, on knights about 100 px tall. At the maximum height, swallowtail's feet are at y 188 while the rhino under it starts at y 113: 75 px of overlap. Yet swallowtail has 46 px of unused sky (clear 46). At 667x375 unused sky is 59 px.
   - Fix (display only): squash by the space there is, not by a fixed factor. In resize() set `VIEW.topY=(top-oy)/scale` after oy is set. In posY() replace `u.alt*VIEW.air` with `Math.min(u.alt,Math.max(30,g-VIEW.topY-H-18))`, where H is the drawn height, `165*size^.6*star scale*vet scale`. Fix problem 3 first.
   - Tested: flyers covering 30% or more of a walker's box fell from 48 of 201 to 11 of 194 samples. Swallowtail's feet rose from y 188 to 158. In my test 15 of 194 samples poked above the bar (worst 35 px), because it left out the veteran scale and used a stale dock height, so H and topY must be live. Heavy flyers over tall beetles will still overlap; there is no room for full separation.

2. **[high] Knights are painted over health bars, role marks, stars and chevrons.** In a mixed fight you cannot tell who is nearly dead.
   - Evidence: draw() paints bars straight to the canvas (2543-2546), but sprite2() only queues the knights and flush() paints them all afterwards. Every knight therefore covers every bar, including those of knights in front. Another knight's box crossed a hurt walker's bar in 174 of 235 samples (butterflies v ants) and 317 of 400 (bees v flies). These are box overlaps, so the visible cover is somewhat less.
   - Fix: in draw(), push the four blocks that use `ty` (hp bar, role mark, vet, star) into a list as closures, and run the list at the start of drawOver(), which is already called after flush(). Capture u.x, ty and hp per knight. No rule changes.

3. **[high] The Blue Morpho's dazzle depends on screen size.** On a phone it slows walkers beneath it; on a desktop it almost never does. Two devices play by different rules.
   - Evidence: line 1115 measures distance with posY(), which includes VIEW.air. Radius is 70. Morpho cruises at 95-130: about 47-64 units up at air 0.49 (inside), but 95-130 at air 1 (outside). I measured VIEW.air 1 at 1366x768. Read from the code and the measured factors, not from a played comparison.
   - Fix: use rule height only: `Math.hypot(b.x-a.x,(altOf(b)-altOf(a))*.5)`. This keeps today's phone behaviour everywhere. It changes combat on large screens and **needs a balance retest**. Shots (1246) also fly from posY, so their travel time shifts slightly with screen size.

4. **[medium] Same-team flyers stack into one dark mass.** A fly or bee swarm looks like a single blob of wings and legs.
   - Evidence: 190 of 201 airborne samples were at least 50% covered by a flying teammate (a032-bees20: about seven flies in one clump). spread() files knights 66 world units apart, which is 42 px at phone scale, less than a flyer's width. A height stagger of +/-18 units did not help (180 of 194).
   - Fix (display only, not tested): in spread() use `const gap=(air?96:66)*Math.pow(u.sp.size||1,.6)`. That is 60 px at 844x390. Shots still aim at the real spot, so check that hits do not look detached with a full swarm.

5. **[medium] A MERGE card pushes the whole field up and uses up the flyers' sky.** The ground, nests and flyers jump when a pair arrives in the hand.
   - Evidence: at 844x390 the dock top moves from y 297 to 275. Rhino's feet move from y 224 to 202, VIEW.air drops from 0.49 to 0.45, and Atlas Moth's clearance falls from 23 px to 2 px (a032-max-844-0 v -3).
   - Fix: in the phone block at lines 471-479 stop the "Send 1" row adding height: use areas "name name" "art merge", rows `auto 1fr`, and lay `.csend` over the bottom of the portrait (`grid-area:art;align-self:end;margin:0`). Then trim the merge button's min-height (56px) until the dock height matches a normal hand.

6. **[low] The tallest flyers' bars slide under the top bar.** The Atlas Moth has 19-23 px clear on most arenas at 844x390, and the worst live sample was 14 px behind the bar. I did not log which knight; a merged or veteran one (drawn 15% or more bigger) is likely.
   - Fix: covered by problem 1, as long as H includes the star and veteran scale.

7. **[low] The toast sits in the flyer band.** "The Meadow: break their nest!" covers x 325-520, y 48-78, exactly where flyers' heads and bars are (more so after fix 1).
   - Fix: in the phone rule at line 490 place the toast just above the dock: `top:auto;bottom:calc(var(--dockH) + 8px)`. Check it against the "army almost full" pill at bottom left.

## Working well
- Ordinary flyers never touch the top bar: 24 to 79 px clear at every tested size and arena, even at maximum height.
- The ground shadow and team ring stay on the lane and shrink with height, so you can see where a flyer really is.
- Bars hang from the helmet, not the sprite frame, so they track the flyer well.

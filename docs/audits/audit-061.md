# Audit 061: Unit health bars and role glyphs above knights

## What I looked at
- code.html 2529-2562 (bar, glyph, chevrons, stars, status marks), 2254-2255 (`sprite2`, `flush`), 3866-3868 (frame order), 942, 1056, 1547, 3628-3637 and 3692-3700 (online snapshot).
- Images: battle-crowd-133s.png, size-667x375-battle.png, docs/UNIT-ROLES.md.
- Headless matches at 844x390, dpr 2 (ants-beetles, bees-termites, flies-scorpions), sampled every 10 s. After each full frame I read the pixels where each bar was drawn. My first script read the wrong pixel positions, so its hidden-bar counts were thrown away and the runs repeated: 5 runs in all, over the 2-3 the brief asks for.
- A patched copy (KIT/tmp/a061-game.html, made by KIT/tmp/a061p.py) to try fixes 1-3 and 5. No repo file changed. Matches are random, so now/fixed numbers compare samples, not identical fights.

## Problems, worst first
1. **[critical] Knights cover most health bars.** `sprite2()` only queues a knight; `flush()` paints the whole queue after `draw()` ends. Bars, glyphs, chevrons and stars are painted straight away inside `draw()` (2552-2555), so every body lands on top of every mark. Measured: of 139 bars, 95 (68%) had under a quarter of their area showing and 28 more were partly covered. The marks vanish exactly when knights fight.
   **Fix:** in `draw()` replace lines 2552-2555 with `u.ty=ty;`. Add `drawMarks()` holding that code and call it in `drawOver()` just before `drawTunnels(clock)`, which runs after `flush()`. Skip units that are dead, under, pupa or cocoon. Tried: mostly hidden bars fell to 5 of 128 (4%).
2. **[high] Marks pile on each other in a fight.** Nothing keeps them apart: 44 of 139 bars (32%) sat within 35 x 8 world units of another bar, and 106 of 349 glyphs (30%) within 10 units of another glyph. Once fix 1 brings them to the front, this pile becomes visible.
   **Fix:** in `drawMarks()` sort by x, keep a list of placed marks, and lift a mark by 13 units while it overlaps one, at most 4 times. Tried: bars stack as readable rows. Not yet tried: skip an unhurt knight's glyph if the same team and role already has one within 26 units; without this a swarm of four shows a ladder of four triangles.
3. **[high] Bars and glyphs are too small for a phone.** The bar is 32x5 world units: 20x3.2 css px at 844 wide and about 16x2.5 at 667. The glyph is 12px type, so 7.6 css px at 844 and 6 at 667, and the ■ itself is only about 3.5 px. It reads as a stray dot.
   **Fix:** bar 44x6 for knights, 24x4 for wave insects, times `f=Math.max(1,.55*DPR()/scale)` (`scale` already includes DPR during drawing). Draw the role as a path (square, triangle, circle) with radius `5*f`, not as text. Tried at 844: 28x3.8 px bar, about 6-7 px role shape, no knight made bigger. The 667 size is worked out, not run.
4. **[medium] Stun, poison and root marks sit under the knight too.** Same cause: lines 2557-2559 paint directly (stun at `yy-18`, poison at `yy-14`, root at the feet), then the body covers them. Only burn uses `sprite2` and survives. Found by reading the code; I did not force a stun on screen.
   **Fix:** save `u.yy=yy;u.fy=y;` in `draw()`, move those three lines into `drawMarks()` using them, and put stun at `u.ty-4` so it circles the helmet.
5. **[medium] Glyphs have no outline and fade into the scene.** They are flat team colour at 85% opacity. Measured contrast against sampled backgrounds is 1.3-1.4:1 on green hedge and 2.0-2.2:1 on sand and soil; 3:1 is the usual floor for small marks. They also float beside the head, 16 units behind it, or 23 when hurt, so they jump sideways on the first hit.
   **Fix:** full opacity, INK stroke `1.5*f`. Unhurt: centred on `u.x`, 8 units above `u.ty`. Hurt: fixed to the bar's left end, so bar and role read as one badge. Tried; clear on grass and sand.
6. **[medium] Free wave insects get the same role mark as knights.** 149 of 349 units on screen (43%) were wave insects or other non-knights, so over four in ten glyphs mark units the player never played. Three red dots hang over every caterpillar wave.
   **Fix:** draw the glyph only when `isTroop(u.sp)` (line 1547), and give the others just a small bar once hurt. Wave insects still have a role in combat; this changes no rule.
7. **[low] Merge stars and veteran chevrons share one spot, and online guests get no stars.** A merged veteran draws chevrons at `ty-17` and stars at `ty-18`, both centred on `u.x`. `netSnap()` sends `vet` but never `star`, so a guest sees neither the stars nor the larger merged knight.
   **Fix:** draw both to the right of the bar, stars first and chevron after. In `netSnap()` append `enc(u.star||1,1)` per unit, change the split from 975 to 980, and in `netApply()` step 14 instead of 13 and set `u.star=dec(s,i+13,1)`. Both players need the same build.

## Working well
- Bars appear only on hurt units. Keep that: full-health bars would double the clutter.
- Bars use blue for you and red for them with a dark frame, matching the top bar and foot rings.
- `headroom()` hangs marks from the real helmet top, so they fit knights of every size.

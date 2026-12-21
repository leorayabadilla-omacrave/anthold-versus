# Audit 024: Horizontal composition (nests, banner poles, deploy zone, fighting space)

## What I looked at
- Images: battle-start, battle-60s, battle-placing, battle-crowd-133s, arena4, arena7, size-932x430-battle, size-1024x768-battle.
- Code: 784-786, 824-825, 910, 1011-1015, 1118-1129, 1236, 1429-1433, 1473, 2498-2508, 2725-2730, 3527-3541, 3715-3721, CSS 483-488.
- Three headless runs: eight full bot-against-bot rounds (every colony, sampled 4 times a second), placing and siege close-ups at 2x, and one before/after siege test. One round per pairing, so treat shares as rough.

The map at 844x390 (0.63 px a unit, x 30 to 1370 visible):
nest art about 22-240 | pole 260, its shield 237-283 | drop zone 170-472 | middle 472-928 | mirrored on the enemy side.

## Problems, worst first

1. **[high] Sieges pile onto one spot at the nest door.** Players see one knot of armour where the round is decided, and cannot count or name the knights in it.
   - Evidence: in the test siege, 12 attackers stood between x 1088 and 1124, 36 units or 23 px, while one knight is about 68 units wide (BODY=34 is half). In eight rounds, 89% of walkers near a nest had an ally within 17 units (11 px).
   - Cause: `pickTarget` (1128) gives nest attackers only 40 units of spread, `(u.id*13)%40`, and the queue rule in `stepUnits` (1236) stops 220 units from the nest.
   - Fix: in `pickTarget` change `(u.id*13)%40` to `(u.id*37)%110`. Tested once: the attackers spread over 97 units (1024-1121), and the nest behind them became visible. It is better, not solved.
   - Touches combat: knights start hitting the nest a little sooner. Needs a balance retest.

2. **[high] The middle of the field is mostly empty.** Players see a wide, handsome arena with the fight squeezed against one edge.
   - Evidence: 72% of fighting knights were within 400 units of a field end; the middle 400 units (500-900) held 18%. The fight's centre lay outside 472-928 for 66% of the time and inside it for 28%. See battle-60s, battle-crowd-133s and arena7.
   - Cause: a defender can land no farther out than x 472 (`KC.dropReach` .6, line 786), and a knight sent without a spot starts inside the nest (1015).
   - Fix: raise `KC.dropReach` from .6 to .75, so the edge moves from 472 to 557 (enemy 928 to 843), and the two edges still sit 286 apart. Not tested. Touches combat: needs a balance retest.

3. **[medium] The coach bar covers the landing spot in a first match.** The hint "Now tap your side of the field" hides the knight's feet and the end of the zone it describes.
   - Evidence: my placing shot at the zone edge: the bar covers x 265-578, y 219-257, and both the landing ring and the ghost's shins are behind it. The zone ends at x 278.
   - Fix: CSS line 488, `#coach` bottom from `calc(var(--dockH,120px) + 40px)` to `+ 4px`. That moves it 36 px down, below the path and between the two nest labels.

4. **[medium] A quarter of the drop zone is painted over your own nest.** Players see the yellow strip start halfway across the nest, and a knight dropped there covers its door.
   - Evidence: `deployX` (825) starts at base + 40 = x 170, but nest art reaches 231-241. About 70 of the 302 units (23%) lie on the nest.
   - Fix: in `deployX` change `dir*40` to `dir*110` (x 240), and in the zone drawing (2727) change `x0=R.bases[0].x+40` to `+110`. Sending from the nest is unchanged. This also limits where the bot drops, so include it in the balance retest.

5. **[medium] The banner pole stands exactly where the siege happens.** The shield and pole appear and vanish between bodies, adding a second upright shape to the knot.
   - Evidence: the pole is at base + 129.6, x 260 and 1140 (2505). Attackers stop from about 139 units out. A knight overlapped the left shield in 38% of samples and the right one in 31%.
   - Fix: in that loop in `draw()`, set `ctx.globalAlpha=.3` for the pole and shield when any live unit is within 90 units of the pole, and restore 1 after. The colony sigil is still in the top bar.

6. **[low] Your side and the forbidden side look almost the same while placing.** The dashed line is clear, but the shading is not, and the 30-unit strip (19 px) suggests a tiny target although the whole height accepts a tap.
   - Evidence: `draw overlay` 2725 shades the far side at alpha .22; it is hard to see over the dark Creek art in my placing shots. A tap on the far side silently lands at the edge (`deployX`).
   - Fix: raise that `ctx.globalAlpha` from .22 to .4.

## Working well
- The opening picture is balanced: nests, poles and labels mirror each other, and the gate-to-gate gap reads at once on every arena I saw.
- Nests use the full width without waste: at most 0.4% of any nest's pixels fall outside the screen.
- The dashed limit and the see-through knight at the landing point are the right way to show a drop. Keep both.

# Audit 029: Arena readability: The Sandpit and The Night Porch

## What I looked at
- Images: arena5-termites-v-crickets.png, plus my own 844x390 (2x) captures of both arenas with ants v beetles, ants v flies and scorpions v flies, and the bare backgrounds without knights.
- Code: 770-777 (maps), 905-918, 1473, 1519, 1546-1552, 2394-2412 (bake), 2479-2567 (draw), 2589-2593, 2689-2715 (hits).
- Three headless runs. In the last one I drew the background veil (at 50%), the moved nests and the rank offset into the live game and compared before and after. I changed no game file.
- Sizes: 1 world unit = 0.63 CSS px at 844x390. Contrast is the WCAG ratio, using the median background colour.

## Problems, worst first

1. **[high] Night Porch: heads, horns and helmets vanish into the dark garden.**
   The boards end at world y 396. Everything above, which is the top 40% or so of a tall knight and most of a flyer, sits on near-black leaves. Armour ink #17110e against that band is 1.01:1, and 77% of its pixels are under 1.3:1. The Sandpit scores 11.2:1 in the same place.
   Fix: in `bake()`, right after `lay(b,I.b,true)`, add `if(map.art==="porch"){b.fillStyle="rgba(110,140,178,.35)";b.fillRect(-500,-400,2400,796);}`. This is moonlit haze behind the boards only. Calculated ink contrast becomes 1.72:1 with no pixel under 1.3:1. Do not go to .5: ember marks then drop to 1.7:1.

2. **[high] Both arenas: ground effects land about 25 px below the feet.**
   Walkers stand at world y 520 (`LANE_DY` = -40), but several effects use bare `groundY(x)` = 560. The quake crack ran along the front lip of the sand while the knights stood 25 CSS px above it. The special's shockwave (2689-2715, `g=groundY(k.x)`), kick dust and burning-ground flames (draw(), `groundY(fx)-8`) use the same line, by reading the code.
   Fix: add `+LANE_DY[0]` to these four: the rift points (2593), `g` in the `k.sp` block (2709), the `kick` dust (2705) and the flame y (2513). Drawing only, no balance change.

3. **[medium] Both arenas: nests stand off the front edge of the floor.**
   Nest bases are at world y 580 (`NEST.sink` 20). The boards end near y 556 and feet are at 520. On the porch the nest hangs over the dark plank face, about 38 CSS px in front of the knights hitting it.
   Fix: `NEST.sink` 20 to -20 (line 1473). Tried live: both nests sit on the boards and on the sand. At 2409 and 2481 the "your nest" label uses `NEST.sink+40`; make that `+60` so it stays on the front face. Check the other four arenas, as the constant is shared. Drawing only.

4. **[medium] Both arenas: a crowd stands on one exact line, so rings and dark legs merge.**
   The "ranks" offset in `laneY` (1549) never runs. Line 1519 sets `u.ly` to the plain lane on the first tick, and `??` then skips the offset. All 74 units in my four first captures had depth exactly -40.
   Fix: at 1519 and 3701 set `L=LANE_DY[u.lane??2]+(!u.sp.fly&&!u.isWall?((u.id*7)%5-2)*5:0)`. Walkers then spread over 20 world units (13 CSS px). `posY` also feeds hit positions, so run the balance check once.

5. **[medium] Free wave insects float above their shadow.**
   Grubs and ladybirds hover over a detached shadow, plain to see on the pale sand and the lit boards. Their pictures have 10.5 to 12.3 world units of empty space under the feet (knights have 2.6 to 4), a gap of about 7 to 9 CSS px.
   Fix: in `draw()`, add `+(u.sp.bug||u.sp.id==="maggot"?11:0)` to `yy`.

6. **[low] Sandpit: pale dust and the hatch ring barely show on sand.**
   Dust rgb(196,170,126) is 1.21:1 against the floor, and bone rings are 1.60:1. On the porch the same dust is 3.1:1.
   Fix: in the `R.puffs` line of `draw()`, use "128,88,48" for plain dust when `R.map.art==="sand"`; in `drawOver`, stroke the hatch ring in INK at width 4 before the BONE stroke.

7. **[low] Role marks are too faint on both floors.**
   The small square or triangle is a 12-unit glyph, about 7.6 CSS px of type, at 85% opacity with no outline. Blue is 2.6:1 on the sand sky; low marks on the boards are about 1.5:1.
   Fix: in the role mark block, set alpha 1, font 700 16px, and before `fillText` add `lineWidth=3; strokeStyle=INK; strokeText(...)`, as the merge stars already do. On the dark porch sky the outline does little, but the colour is 3.8:1 or better there.

## Working well
- The Sandpit is a good stage for dark knights: ink is 10:1 on the floor and 11:1 behind the heads, and the far cacti are already softened. It needs no background veil.
- Knights' feet do meet their rings and shadows, and both floor lines are flat under the walking path.
- Damage numbers and callouts ("CRUSH! 118") read clearly on both arenas because of the ink outline.

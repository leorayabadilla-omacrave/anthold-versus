# Audit 028: arena readability, The Creek and The Log Hollow

## What I looked at
- Library shots arena2-crickets-v-scorpions.png and arena3-bees-v-termites.png.
- code.html lines 773-774, 905-918, 1060, 1336, 1410-1415, 1472-1473, 1548-1549, 2394-2412, 2502-2565, 2697-2720, 3715-3722.
- Two headless runs at 844x390, dpr 2. Run 1: all 8 colonies lined up on both arenas, plus an empty picture of all 6 arenas, measured in world units (0.63 CSS px each). Run 2: the fixes below patched in at run time and photographed (two line-ups per arena). No repo file changed.
- Pictures are in KIT\tmp: a028-m2-*.png (Creek now), a028-m3-*.png (Log now), a028f-*.png (both with the fixes).

## Problems, worst first

1. **[critical] On The Creek, knights walk in the water in front of the bridge, not on it.**
   - Seen: every pair of feet and every team ring sits below the plank, over open water, across the whole bridge (a028-m2-s0, s2, s3).
   - Measured: the bridge deck runs from y 472 to 506 and its front beam ends at y 538. Feet are at y 551 (groundY 560, lane -9). That is 45 units (28 px) below the front of the deck.
   - Fix, line 773: `terrain:[[0,492],[1400,492]]` and `lanes:[0,0,0]`. Feet land at y 492, mid-deck, and on the path on both banks. Tested in a028f-m2-s0: feet, rings and shadows all sit on the planks.

2. **[high] Nests, flags and ground effects use a different floor line from the knights, on both arenas.**
   - Seen: on The Creek the nests and flag poles stand on the rock face below the path. On The Log Hollow the attackers' feet are well above the nest's base. The gold shockwave of a special appears as a separate ring below the knight who was hit.
   - Measured: nest base y 580, but the Creek path ends about y 545 and the Log path about y 570. Log feet are at y 520, so 60 units (38 px) above the nest base. The shockwave is drawn at `groundY` (line 2709) without the lane offset: 40 units (25 px) too low on the Log.
   - Cause: knights use `groundY + laneY`; nests, flags, shockwave, kick dust, Wildfire flames, aim ring and hold line use `groundY` alone.
   - Fix: put the walking line in the terrain and make the lane offset zero. Creek as in problem 1. Log, line 774: `terrain:[[0,520],[1400,520]],lanes:[0,0,0]`. Knights on the Log stay exactly where they are; everything else moves up to join them. Tested in a028f-m3-s1. Do not fix the Creek by changing only `lanes`: the gap to the nests would grow to 88 units.
   - Check after: Creek flyers rise by 59 units (37 px), so look once at 667x375. The other four arenas use the same -40 default and need the same edit.

3. **[medium] The backdrop is drawn as sharply as the knights, right behind their heads and bars.**
   - Seen: black-outlined boulders and reeds (Creek) and the big mossy stump (Log) use the same heavy line and greens and browns as the knights. The Mole Cricket and Bumblebee blend in most.
   - Measured behind the knights (y 300-470, x 250-1150): strong edges cover 19.1% of the Creek, the busiest of all six arenas, and 13.2% of the Log (Sandpit 9.7%, Night Porch 6.0%). Mean colour distance of the body from what is behind it: Mole Cricket 13 on the Creek and 15 on the Log, Bumblebee 17 and 15; the ants score 31 to 41.
   - Fix, `bake()` right after `lay(b,I.b,true)` (line 2406): `if(map.haze){world(b);const h=b.createLinearGradient(0,430,0,470);h.addColorStop(0,"rgba("+map.haze+",.34)");h.addColorStop(1,"rgba("+map.haze+",0)");b.fillStyle=h;b.fillRect(-500,-400,2400,870);}`. Add `haze:"205,222,224"` to the Creek and `haze:"228,216,176"` to the Log. It is baked once, so it costs nothing per frame.
   - Tested: edges fall to 9.5% (Creek) and 7.7% (Log); the floor keeps full colour.

4. **[medium] Wildfire shows flames on knights who are safe over the Creek's water.**
   - Seen: the card says the Creek's water is safe, but the flames still burn under knights on the bridge, so a player cannot tell who is being hurt. (From the code; I did not photograph it.)
   - Evidence: damage skips `h.water(u)` (line 1336; x 447 to 933, line 1415). The flame drawing (line 2513) and the embers and smoke (line 2637) never test for water.
   - Fix: lift the `water` test out of `disEngine()` as a shared `overWater(u)`, and add `&&!overWater(u)` to both drawing lines. No combat number changes.

5. **[medium] The role mark by the health bar disappears into both backdrops.**
   - Seen: the small square, triangle or dot is a blue or red speck, and the red ones vanish on the brown stump (a028-m3-s0).
   - Measured: 12 world px is about 7.6 CSS px here, at 85% opacity with no outline. Median contrast with the backdrop: blue 1.51 (Creek) and 1.46 (Log); red 1.52 and 1.41. A mark like this needs 3.
   - Fix, the role mark line in `draw()`: before `fillText`, set `ctx.lineJoin="round";ctx.lineWidth=3;ctx.strokeStyle=INK` and `strokeText` the same glyph at the same place; set `globalAlpha` to 1. Tested in a028f-m2-s0 and m3-s1: each mark now has a clear dark edge.

6. **[low] Team rings are thin and have no dark edge.**
   - Seen: the ring is the only sign of whose knight it is, yet the blue one over water has only 2.4 contrast. Fixing problem 1 takes it off the water; the edge helps on every floor.
   - Fix, the troop ring in `draw()`: stroke once with `INK` at lineWidth 5, then again with the team colour at 2.5. Tested.

## Working well
- The Log Hollow's floor is the model to copy: a wide, pale, quiet path (lightness 70). Dark boots, shadows and rings stand out, and feet sit squarely on it.
- Damage numbers and health bars have dark outlines and stay readable on both arenas.
- White trim on the dark knights separates limbs well; flies and ants read clearly on both.

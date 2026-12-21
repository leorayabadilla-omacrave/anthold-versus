# Audit 096: Disaster animations (hail, rain, gale, boulder, quake, sun, tornado, fire): clarity, spectacle, does the hit match the picture

## What I looked at
- code.html 697-707 (rules text), 1271-1427 (engine, weather drawing), 2512-2514 (flames), 2540-2557 (status marks), 2568-2655 (disaster drawing), 2731.
- Headless runs at 844x390. All eight disasters cast from your side on a marching line of 10 Fire Ants, 2 Houseflies and a Stag Beetle, with position, health and stun logged. A last run tried two fixes in the page only. The knights were test spawns, not a normal deck.
- Contact sheets: KIT\tmp\a096-S0.png to S3.png (as shipped), a096c-S.png (left now, right with fix), a096c-Z.png (close-ups).
- Audits 020 and 050 also touched disasters. Problems 2, 4 and 6 overlap with them; these are my own measurements.

## Problems, worst first

### 1. [critical] Gale does not blow anyone back
- **Player sees:** the wind and leaves stream toward the enemy nest, yet the enemies keep walking at you through them. The card promises "every enemy is blown back toward its own nest".
- **Evidence:** the push is 72 units a second (line 1325), but Fire Ants march at about 120 and Houseflies at about 250. During the blow the ants went from x 517 to 424, a Housefly from 685 to 468 and the Stag Beetle from 956 to 902, all forward. The shove pose (1519) never starts, because it needs net backward movement.
- **Fix:** in `DisasterEngine.speed(u)` (1303) add: if the active disaster is a gale, `u.team!==e.c` returns `.4`. Leave the push alone. By my sums ants then drift back 24 a second, flies 60 and the stag 11. **This changes combat and needs a balance retest.** I tested a full stop (`0`): it reads perfectly but throws ants back about 200 units, probably too strong for 3 food.

### 2. [high] Boulder, quake, sunbeam, tornado and rain land in front of the knights, not on them
- **Player sees:** the boulder rolls past the toes, the sun spot burns bare floor, the crack opens on the front edge of the porch.
- **Evidence:** every effect is drawn at `groundY` (560), but feet stand at `groundY+LANE_DY` (520). That is 40 world units, or 25 px on the phone; the boulder's own radius is only 30 units.
- **Fix:** in `drawDisasters` (2579) wrap the `drawDisasters0(clock)` call in `ctx.save();ctx.translate(0,LANE_DY[0]);...ctx.restore()`, and pass the weather `ground:x=>groundY(x)+LANE_DY[0]` (2581). For Wildfire, 2513 needs `groundY(fx)+laneY(u)-8`. The first two were tested: see a096c-S.png, right column. Drawing only.

### 3. [high] An Earthquake stun is invisible
- **Player sees:** the shake ends in about half a second, then the army just stands there for 1.5 seconds. It looks like the game froze, for the most powerful effect of a 5-food card.
- **Evidence:** all 11 walkers were stunned, but nothing on them shows it (a096-S2.png left, a096c-Z.png top). The mark at 2557 is three red triangles of size 2.5, about 1.6 px, orbiting at waist height on red armour.
- **Fix:** line 2557: centre on `ty-16`, orbit 16 wide and 5 high, size 6, fill `#ffd257`, with an INK triangle of size 8 behind each. This helps every stun in the game. Drawing only.

### 4. [high] Hail, rain and fire bleach the whole army
- **Player sees:** the knights turn into pale ghosts for the full 4 to 6 seconds and the disaster itself fades behind that.
- **Evidence:** line 1070 sets `flash=6` on every damage tick. In Downpour the 12 light knights logged flash 5 at every sample; Wildfire does it to every walker.
- **Fix:** line 1070: `if(kind==="hit"||a>=2)t.flash=6;`. In `drawDisasters0`, spawn 1 `ember` (fire) or `shard` (hail) at chest height on a random victim each tick, so harm shows without washing out the art. Drawing only.

### 5. [medium] The boulder has no crash
- **Player sees:** the ball reaches the enemy nest and blinks out. Knights it runs over lose 45 health with no reaction.
- **Evidence:** at x 1217 the boulder is whole; one tick later it is gone and the nest has dropped 1900 to 1748, with shake 0 and only 4 leftover dust puffs. Line 1333 ends it at once. Of all the disasters it takes the most nest health (8%) and shows the least.
- **Fix:** in `disEngine`'s `event` (1420) handle `kind==="end"&&e.type==="boulder"&&e.arrived`: `R.shakeT=18`, push 24 `rock` and 8 `dust` to `R.vfx` at `e.x` (copy the quake loop at 2575), and `sfx("nest",{x:e.x})`. In its `damage` callback, if the active type is boulder, set `u.toss=16` (the existing toss tilt) and push a "45" to `R.pops`. Drawing only.

### 6. [medium] Storm clouds and the sun's magnifying glass are drawn off screen on phones
- **Player sees:** hail and rain fall from a clear yellow sky; the sunbeam is a shaft from nowhere. The best idea in the set, a giant lens burning ants, is never seen.
- **Evidence:** at 844x390 the top of the picture is world y 162 and the top bar covers further down still. The rain and hail clouds end at y 119 and the lens at y 118. At 667x375 the top is 68, which is also behind the bar.
- **Fix:** compute `skyTop=(48*DPR()-oy)/scale` in `drawDisasters`. In the weather code (1358) use `y=world.top+10+(i%3)*18`; at 2600 use `y=skyTop+(i%4)*12`; at 2624 use `ly=skyTop+55`, less the lane offset if fix 2 is in. Raise the hail and rain cloud opacity from .42 to .75. Drawing only.

### 7. [low] The Sunbeam looks deadly and barely hurts
- **Player sees:** a white-hot spot and scorch marks, then every knight walks on.
- **Evidence:** it crosses at 288 a second against knights closing at 120, so each is touched for about 0.2 s. Fire Ants lost 5 of 60 health; the card says "burning 24 a second". The Tornado, which drags its victims, took about 12.
- **Fix:** no damage change. Say what happens: "A quick beam sweeps to their nest: about 5 to each knight it crosses. Nest: 5%." (line 704). If you want it to hurt more, lower `sun:288` to 180 at 1328, with a balance retest.

## Working well
- Tornado: it really carries knights back (one ant went from x 440 to 530) and the picture tracks the pull. Keep it as the model for Gale.
- Hail matches its rule: stones fall only on the enemy half, and only knights there lose health.
- Each disaster has its own sky tint, and the scorch and crack marks that stay behind are a good touch.

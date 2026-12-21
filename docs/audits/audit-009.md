# Audit 009: Telling species apart at a glance (ants, beetles, butterflies, flies)

## What I looked at
- Shots: battle-60s, arena1-butterflies-v-flies; the approved sheet flies-knight.jpg.
- code.html lines 380-390 (card art), 614-657 (species), 1037 (heights), 1519 and 1548-1552 (depth), 2102-2130 (fight pose, wing beat), 2520-2555 (drawing units, role mark).
- 3 runs at 844x390 (KIT\tmp\audit-009.js, 009b, 009c). They made a line-up of all 21 knights at true phone size, in colour and as black shapes, marching and squared up; a mixed crowd per colony; and card variants.
- Overlap score = shared area of two silhouettes / total area, best alignment. 1.00 is identical. My crops cut the boots and some long weapons, so read the scores as a ranking, not exact values.

## Problems, worst first
1. **[high] A mixed army is one shape, because the "stand in ranks" depth never works.**
   - Player sees: one mass in which only the last knight drawn can be named. In my crowd shots the Robber Fly hides 8 other flies and the Atlas Moth hides 4 butterflies. battle-60s shows the same red heap.
   - Evidence: `laneY` (1549) is meant to spread walkers by +/-10 units, but returns `u.ly` when set, and line 1519 sets `u.ly` to the plain lane height (-40) every tick. The offset is never used. In my ants line-up the ring marks sit on the same screen row (y=220). Flyers are also left out of the formula, though they land to rest and fight.
   - Fix: add `const rankDY=u=>u.isWall||u.sp.bug?0:Math.max(-12,Math.min(12,(1.1-(u.sp.size||1))*30+(u.id%3-1)*5));`. Use `L=LANE_DY[u.lane??2]+rankDY(u)` in lines 1519 and 3701, and `+rankDY(u)` in the `laneY` fallback. Big knights then stand behind and small ones in front. Speeds, damage and reach are untouched, but one aura (1115) measures height too, so run one quick balance check.

2. **[high] Monarch and Blue Morpho are the most alike pair of all, and butterflies nearly always show this pose.**
   - Player sees: two blue knights with the same spread wings and antennae. One poisons biters, the other slows enemies. The crossbow and sceptre are lost against the wings.
   - Evidence: overlap 0.67, the highest of 90 comparisons. Heights 86 and 84 px, average colours 29/60/105 and 32/74/130. Both carry the same "ranged" dot. Wing beats are set per colony (`BEAT`, 2130), so they flap alike too.
   - Fix: give each species its own beat, so motion tells them apart without touching the art. Add to `BEAT`: `monarch:2.6, morpho:1.3, swallowtail:3.4, hawkmoth:7, atlas:1`. In `fightSprite` (2107) use `BEAT[u.sp.id]||BEAT[u.sp.cls]||6`.

3. **[medium] The five flies share one grey, and three share nearly one shape and height.**
   - Player sees: "a fly". Housefly, Botfly and Robber Fly differ by thin daggers, hooks or a rapier.
   - Evidence: marching overlap Housefly/Botfly 0.64, Botfly/Robber Fly 0.64, Horsefly/Robber Fly 0.60. Heights 71, 77 and 79 px. Average colours all within 56-84 per channel. The grey is the approved sheet, so keep it.
   - Fix: use motion again. Add to `BEAT`: `fruitfly:10, housefly:7, horsefly:3.5, botfly:5, robberfly:2.5`. Do not change `size`: it also sets queue spacing (1236).

4. **[medium] Nothing on the field names a species, and the only mark over heads is nearly the same for a whole colony.**
   - Player sees: an enemy knight arrives and there is no way to learn which it is.
   - Evidence: line 2553 draws a role mark at 12 units, which is 7.6 px on the phone (scale 0.63). All 5 flies get the triangle, 5 of 6 ants the square, 4 of 5 butterflies the dot. No drawing code writes the species name.
   - Fix: after line 2553, for troops with `R.t-u.born<1.8` and only the first of a squad (`!R.units.some(o=>o.sp===u.sp&&o.team===u.team&&o.born===u.born&&o.id<u.id)`), draw `u.sp.name` in `700 20px 'Barlow Condensed'` (12.6 px on screen), team colour, 4 px PAPER outline, at `ty-22`, fading over the last 0.4 s.

5. **[medium] Card portraits cut off the weapon, which is the best clue to the species.**
   - Player sees: Worker and Fire Ant cards that look the same. Both fork heads run off the edge. The space beside the portrait is empty.
   - Evidence: the art box is 46x42 px at 844x390 (line 390, `.cart{width:44px}`). A trial at 64 px showed the whole fork, glaive and stinger pike, but cut "Walker x3" by 4 px.
   - Fix: in line 390 change `.cart{width:44px` to `60px` and `grid-template-columns:44px` to `60px`. Merge cards already use 58 px. Check 667x375, where line 389 may need to keep 44 px.

6. **[low] Worker and Fire Ant match on the march.**
   - Player sees: two dark red knights, each with a two-pronged weapon held low behind and a cloth streaming back. Fire Ant's bright flame scarf only shows once it squares up.
   - Evidence: overlap 0.56, the highest pair among marching ants. Average colours 76/29/23 and 73/25/24. Fire Ant's red rises to 101 in the fight pose.
   - Fix: in `gait()` (2119), where a step makes dust, add for `u.sp.id==="fire"` one ember: `R.puffs.push({x:u.x-u.dir*60,y:posY(u)-55,vx:-u.dir*.3,vy:-.5,life:22,c:1})`. The red puff style already exists. Adjust the height by eye so it leaves the glaive.

## Working well
- Beetles are the model: antlers with poleaxe, horn with hammer, ball and chain, long gun, spotted mace. Each reads as a pure black shape, with heights from 65 to 109 px. Leave them alone.
- Leafcutter's shield, Army Ant's twin sickles, Bullet Ant's bulk and Hawk Moth's throwing pose are clear once squared up.
- Knights are large enough at phone size (59 to 110 px). The trouble is overlap and sameness, not size.

# Audit 012: Role readability (walker, flyer, ranged)

## What I looked at
- docs/UNIT-ROLES.md against the species table (code.html 625-667), `roleOf`/`roleMul` (942-943), `reachOf`/`canHit` (1041-1050), `pickTarget` (1119-1130), `strike`/`stepShots` (1132-1257), `draw()` (2526-2563), the frame order (3862-3870), cards (829-836, 382-504), coach (2853), pause help (581).
- Shots: battle-30s, battle-60s, arena1, arena2, arena3, arena4. Film: attack strips for nasute, vinegaroon, bombardier, monarch, killer, alate.
- Two headless runs at 844x390, dpr 2: lone knights side by side; the gap each knight fights at; 45 frames over 90 s of bees v termites, testing whether team-colour pixels show where each role mark was drawn (a rough test).

## Problems, worst first

1. **[high] The role marks are tiny and mostly hidden behind the knights.**
   - Player sees: no usable mark. In battle-30s, battle-60s and all four arena shots I cannot pick out one role mark in the fight.
   - Evidence: line 2553 draws the glyph at 12 world px, which is 7.6 px on this phone. The square itself measures about 3 CSS px. Blue on sand is about 2:1 contrast. `draw()` writes it straight to the canvas, but knights are queued and painted later by `flush(main)` (3867), so bodies and wings cover it. In my run about 206 of 514 marks (40%) showed; for ranged, 9 of 58.
   - Fix: in `draw()` save `u.headY=ty` and delete the line 2553 block. At the top of `drawOver()` (2689), loop over `isTroop` units and draw a badge at `headY`: a disc of radius 11 world px (14 CSS px across) in `TEAMC`, 2 px INK edge, with the square, triangle or circle as a BONE shape. Skip units with `under`, `pupa>0` or `cocoon>0`. Health bars (2552), chevrons and stars have the same layering fault: move them too.

2. **[high] Four knights that carry ranged weapons still fight at arm's length.**
   - Player sees: Killer Bee, Flying Ant and Alate hold javelins but overlap the enemy's body. The Bombardier card says "Ranged", yet its gun never fires a projectile.
   - Evidence: SP ranges are 12, 12, 12 and 34 (lines 629, 650, 662, 664); UNIT-ROLES.md asks for 55, 60, 60 and 55. A projectile needs `range>40` (1147). Measured typical gap to a Major Soldier: Killer 36, Alate 40, against 97 for Monarch. Bombardier 85 with no shots at all.
   - Fix: `killer` range 55, `wingedant` 60, `alate` 60, each with `role:"r"` (needed: `roleOf` otherwise returns flyer); `bombardier` range 55. Change the "bites", "stings" and "sprays" descriptions to match. **Combat numbers: costs move by themselves in `unitValue`; needs a balance retest.**

3. **[high] Shots leave from the shooter's feet and hit the target's feet.**
   - Player sees: Nasute and Vinegaroon aim at chest height, while a speck slides along the ground. It does not read as shooting.
   - Evidence: `strike` spawns the shot at `posY(u)-6` (1147) and `stepShots` aims at `posY(t)-6` (1248). The Nasute's gun is about 90 world px higher (measured). The dot is radius 3.2, about 4 CSS px across, the same for dart, arrow, acid and glue, and is also painted under the knights (2563). See the lower rows of nasute-attack and vinegaroon-attack.
   - Fix, drawing only, no balance change: move the 2563 loop into `drawOver()`, draw at `s.y-65`, skip it while within 40 px of `s.src.x`, and use radius 6 for glue and acid. For other shots draw a 22 px line along the travel direction, width 4, INK with a BONE edge. Leave nest shots (`s.sp.guard`) at their own height. Raise the "shot" hit burst (1165) by the same 65.

4. **[medium] The phone card hides that a ranged knight flies, and never says what it beats.**
   - Player sees: Monarch and Nasute both read just "● RANGED", though one flies over walkers and the other stands on the ground. The merge card shows no role at all (arena4, Ladybug).
   - Evidence: `f.role` (833) ignores `sp.fly`; the stat chips are `display:none` on phones (measured) and merge hides `.crole` (449). The role line is a readable 15 px and uses one line of a 78 px tall card.
   - Fix: in line 833 add ` · flies` when `sp.fly&&roleOf(sp)==="r"`, and append `<small class="cbeat">beats ${ROLE_GLYPH[BEATS[r]]} ${ROLE_NAME[BEATS[r]]}</small>` with `r=roleOf(sp)`. CSS: `.cbeat{display:block;font-size:11px;text-transform:none;color:var(--ink)}`. Leave out `.cbeat` for the Forager. In merge cards, put the glyph before the name.

5. **[medium] The role circle is never taught in play.**
   - Player sees: a 1.2x or 0.85x hit looks like any other hit. The only plain rule is inside the pause screen.
   - Evidence: `roleMul` (943) is applied silently at 1137; the coach's lines (2858) never mention roles; the rule text is line 581.
   - Fix: change the coach's step 2 line to "■ beats ●, ● beats ▲, ▲ beats ■: watch the badges". In `land()`, on the damage number pushed at 1161 (heavy hits only), add `adv:roleMul(u.sp,t.sp)>1` and draw "▲" beside that number in gold in `drawOver()`. Do this after fix 1.

6. **[medium] Ground shooters stand almost as close as melee knights.**
   - Player sees: no back rank; the Nasute and Vinegaroon look like part of the scrum.
   - Evidence: measured gaps to a Major Soldier: Worker Ant 79, Rhino 92, Vinegaroon 103, Nasute 107. Nasute beats the Worker by only 28 world px, about 18 px on the phone. In `pickTarget` (1125) the `BODY` spacing floor widens melee gaps but adds nothing for shooters.
   - Fix: when `u.sp.range>40&&!u.sp.fly`, use `reach+BODY` in the 1125 distance test (Nasute would stand at about 141). **Combat reach: needs a balance retest, together with fix 2.**

## Working well
- Alone on the field, the silhouettes are clear: winged knights are tilted and airborne with a small faded ring below (Monarch 101, Swallowtail 127 world px up), and walkers stand on a full ring.
- The Nasute sprayer, Vinegaroon siphon, Monarch crossbow and Bombardier gun all look like ranged weapons. No new art is needed.
- Role words are 15 px on normal phone cards and fit without cutting off (96 of 96 px).

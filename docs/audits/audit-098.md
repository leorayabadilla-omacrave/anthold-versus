# Audit 098: Projectiles and trails (shots, arc, speed, size, contrast on each arena)

## What I looked at
- code.html: strike 1132-1149, land 1151-1175, stepShots 1246-1255, nest guards 1257-1264, shot drawing 2563, sprite queue 2254-2255, hit effects 2697-2712, online shots 3636 / 3688 / 3702, tween and spread 3838-3848, frame 3858-3872.
- Filmstrips nasute-attack, bombardier-attack, monarch-special; shot arena1-butterflies-v-flies.
- Two headless runs at 844x390. Run 1: 87 s of play in each of three match-ups (about 600 shots followed), then background contrast on all six arenas. Run 2: a test copy with the fixes to problems 1 to 4 drawn in. Side by side, now on the left: KIT\tmp\a098-sheet.png (code in KIT\tmp\audit-098.py).

## Problems, worst first
1. **[high] Shots come out of the shooter's feet and hit the target's ankles.**
   - Player sees: a Monarch aims a crossbow at chest height, but a dot leaves from below its boots. A Nasute's glue slides along the floor (nasute-attack, bottom row).
   - Evidence: line 1147 starts the shot at `posY(u)-6` and line 1248 aims at `posY(t)-6`; posY is the feet.
   - Fix (drawing only): a helper `shotLift=e=>e&&e.sp&&!e.isWall&&isTroop(e.sp)?46*Math.sqrt(e.sp.size||1):4`. Draw each shot raised by the shooter's lift at launch, blending to the target's lift on arrival. In land() line 1165 use `y:posY(t)-shotLift(t)` for the burst. Leave s.x, s.y and stepShots alone, so flight time and damage do not change.

2. **[high] Shots are painted behind the knights.**
   - Player sees: the dot disappears behind the front fighter, which is exactly where ranged knights shoot from. In a crowd there is often no visible shot at all.
   - Evidence: line 2563 paints shots straight away in draw(), but knights wait in spriteQ and are painted afterwards by flush() (2255, called in frame()). In the sheet the dot is missing or only visible between the legs.
   - Fix: move the R.shots loop out of draw() into a `drawShots()` called on the first line of drawOver() after the `if(!R)return`.

3. **[high] A shot is a 4 px dot that blends into some arenas and never says whose it is.**
   - Evidence, size: radius 3.2 at scale 0.63 is 4 px across. The trail is 1.5 px wide, 13 px long, at 45% opacity.
   - Evidence, team: colour is chosen by damage type, so blue's acid (Vinegaroon) is drawn in enemy red, and both sides' darts are the same black.
   - Evidence, median contrast against the painted background (3:1 is the usual minimum):

   | Arena | Black, chest / air | Red acid, chest | Cream glue, chest |
   |---|---|---|---|
   | Meadow | 8.5 / 8.8 | 2.2 | 1.9 |
   | Garden Bed | **1.6 / 1.5** | 2.4 | 10.1 |
   | Creek | 3.8 / 5.7 | 1.3 | 4.2 |
   | Log Hollow | 10.2 / 3.1 | 2.6 | 1.6 |
   | Sandpit | 9.0 / 8.8 | 2.3 | 1.8 |
   | Night Porch | 4.6 / 8.2 | 1.3 | 3.5 |

   No single colour works everywhere, and team blue alone is also under 3 everywhere.
   - Fix: three layers in drawShots(). Head: black circle r 7.5, cream r 6, TEAMC[s.team] r 3.8 (9.4 px across). Trail: 28 units long, black 9 wide, cream 6, team colour 3.5, full opacity. Black plus cream means one edge always shows. Tested on all six arenas.
   - Online: line 3636 sends no team. Send type + 3 x team in that one character, read it back at 3688 with the side flipped (`team:1-(k/3|0)`, type `k%3`), and send the already raised y, because the guest has no s.src or s.t.

4. **[high] In a queue, shots start far in front of the knight that fired.**
   - Player sees: a Nasute at the back plays its attack and a dot appears near the front line, with nothing joining the two.
   - Evidence: spread() (3843) draws queued knights further back than they really are; shots start from the real spot. Measured gap: Nasute median 160 world units (100 px), 235 at worst decile; Monarch 107 and Hawk Moth 63 in the second match-up. The `ponytail:` note at 3842 already admits this.
   - Fix (drawing only): save `s.X0=s.src.sx||0` when first drawn, then draw at `s.x + s.X0*(1-q) + (s.t.sx||0)*q`, where q is the share of the flight done. Shift the launch puff in strike() by `u.sx||0` too.

5. **[medium] Glue and acid are fired twice.**
   - Player sees: the blob lands, then a second arc of droplets leaves the shooter's feet and crosses the same gap after the target has already flashed.
   - Evidence: nasute-attack, bottom row, frames 5 to 7. land() runs on arrival but gives the "spray" hit `ax/ay` at the shooter, and 2701 plays droplets from there.
   - Fix: in land() line 1165 set `ax:u.sp.range>40?null:u.x+u.dir*14` (2701 and 3637 already skip null). Bombardier keeps its droplets, as it fires no projectile.

6. **[medium] Every shot flies dead straight, so dart, glue and acid look the same.**
   - Evidence: stepShots moves every shot 7 units a tick on a direct line. Typical flights last 11 to 17 ticks (0.18 to 0.28 s), 31 for a queued Nasute. That is long enough to show a curve.
   - Fix (drawing only): subtract `A*Math.sin(Math.PI*q)` from the drawn y, with A = 22 for glue and acid, 10 for darts and 0 for nest guards. Keep speed at 7: raising it changes when damage lands and would need a balance retest.

7. **[low] Nest guard shots have no launch cue.**
   - Player sees: a knight near a nest loses health with little sign the nest is shooting.
   - Evidence: line 1263 only adds the shot; strike() adds a puff and the "shot" sound, the guards add neither. Guards fired 28 to 35 shots in 87 s in two of three match-ups.
   - Fix: after that push add `R.puffs.push({x:b.x,y:groundY(b.x)-50,vx:i?-.8:.8,vy:-.3,life:16,c:i})` and `sfx("shot",{x:b.x,team:i})`.

## Working well
- Shots home in on the target, so a hit always matches a blow.
- Speed is right: slow enough to follow once visible, and smoothed between ticks on 90/120 Hz screens (3840).
- The black dart with a cream rim is a sound idea; it is only too small. Keep the ink and cream look.

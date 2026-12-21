# Audit 002: do the Beetle knights live up to the beetles sheet?
## What I looked at
- `knights/final/beetles-knight.jpg` (it shows the Rhino; the other four are judged on its palette, line and plate rules, plus `docs/UNIT-ROLES.md` for weapons).
- `KIT/shots/film/`: rhino, dung, stag and bombardier attack; rhino, dung and ladybug walk.
- `code.html` lines 628-653, 2000-2137, 2246, 2561; `tools/rig/export_big.py`, `export_side.py`, `big.json`, `side.json`.
- One headless run (`KIT/tmp/audit-002.js`, dpr 3): all five close up squared, marching and striking, the raw part atlases, and the five in a real match. Pixel counts were taken from the art packed in `versus.html`.

Each knight has two drawings: a **squared** body used to fight (cut from the big art) and a **side-on** body used to march (`WALK_SIDE`, cut from 256 px walk frames). The squared set is good. Most problems are in the side-on set.

## Problems, worst first
1. **[high] The Dung Beetle still kicks a second, old ball at its foot.** A small black ball with cream stripes and a red mark spins over the front boot in every walk and fight frame, while the knight already carries its big banded flail ball. It hides the boot and adds red to a green and black colony.
   Evidence: all 16 frames of `dung-walk.jpg` and `dung-attack.jpg`. Line 2561, `if(u.sp.ball){sprite2(BALL,u.x+u.dir*22,y-10,...)}`, left over from the bug models (`BALL`, line 2246).
   Fix: change the test on line 2561 to `if(u.sp.ball&&!hasAnim(u.sp))`. Keep `ball:1` in `SP` (line 630), the move name uses it.

2. **[high] The Rhino's hammer changes shape and side when it stops to fight.** It marches with a fat, two-lobed green hammer held level behind it; a moment later it holds the sheet's long black hammer up in front.
   Evidence: `rhino-attack.jpg` frame 1 against frame 2, and `rhino-walk.jpg`. The squared hammer matches the sheet; the side-on one does not (each lobe green on top, short barrel). This is the one knight drawn on the approved sheet.
   Fix: in `export_side.py` `one()`, for rhino only, after `recolor`: erase the painted hammer head (256 px frame, about x 18-62, y 100-185) and paste the hammer head cut from `knights/cutouts/beetles.png` (the upper part of rhino `fore` in `big.json`), turned level and scaled to the same length. Re-export with `python tools/rig/export_side.py preview.png rhino`. The head then stays the same object through the turn.

3. **[medium] The Ladybug on foot is a different, lower-quality knight.** The side-on version loses its wings, has a smeared, blotchy chest, no black piped breastplate, a plain cream wedge for the mouth guard and a neon green.
   Evidence: close-up of `SIDE_IMG.ladybug`: 40% of its pixels are green against 20% in the squared art; mean green rgb(48,124,66) against rgb(37,101,51). The source walk frame is speckled red art, healed and recoloured. Seen when it hatches or lands to rest; in flight the good art is used.
   Fix: delete the `ladybug` entry from `WALK_SIDE`. `poseBig` already falls back to the squared body with folded wings and live arms (`sd` is false). Keep it out by skipping `ladybug` in `ids` in `export_side.py`.

4. **[medium] Purple and maroon dirt on the marching Stag, Dung and Rhino.** A maroon smear sits beside the Dung Beetle's belt, and purple fringes edge the Stag's antlers, armpit and axe neck. The sheet has only black, green and cream.
   Evidence: opaque purple-cast pixels in the side-on art: stag 1050, dung 1012, rhino 497, bombardier 288, ladybug 60. All five squared atlases: 0. The smear shows in every `dung-walk.jpg` frame. `recolor()` leaves non-green hues alone.
   Fix: in `export_side.py`, before `recolor`'s return, for the beetles only, multiply saturation by 0.1 where hue is 260-360 or below 20. Re-export the four that keep a side-on body.

5. **[medium] The Dung Beetle outweighs the Rhino.** The Rhino is "a walking tank" with size 1.35 against 1.2, but the Dung Beetle draws taller and far wider, so the tank looks like the lighter knight.
   Evidence: `a002-game-march.png` at 844x390: Dung about 118 px tall, Rhino about 115, horn included. Torso art 177 px wide against 129, at the same draw scale (`h / size^0.6` is 65.4 against 65.1).
   Fix: draw Dung smaller, nobody bigger: `ANIM_PNG.dung.h` 73 to 80 (9% smaller) and `WALK_STEP.dung` 84.3 to 76.9 so the feet still grip. Drawing only, no combat numbers.

6. **[low] Bits of paper are left in the Stag's armour.** Cream patches at the armpit and inside the elbow flash as white holes when it swings.
   Evidence: stag atlas, `body` right edge and `off` upper right; visible at the shoulder in `stag-attack.jpg`, bottom row frames 1-3.
   Fix: in `big.json` stag, add ink polygons over both patches (coordinates below) through the existing `paint` list, colour `[24,20,17]`, then `python tools/rig/export_big.py preview.png stag`.
   Patches, in `big.json` picture coordinates: armpit about x 568-600, y 430-483 (150 px in the atlas); elbow about x 400-429, y 438-482 (109 px).

7. **[low] The Rhino's crossing forearm is a green smudge.** It lies across the belt with no edge or cuff, so arm and waist merge and most of the round cream buckle is hidden.
   Evidence: squared close-up, rhino `off` part (62x46 px). The sheet's forearm is mottled too, but has a clear cuff and glove and leaves the buckle's top half showing.
   Fix: in `big.json` rhino, `paint` the `off` polygon flat green `[31,73,39]`, then a 5 px cream band `[243,233,207]` at the wrist, about (395,350) to (380,385), and re-export rhino.

Note: fixes 2, 4, 6 and 7 re-run the export tools, which need the free `opencv-python` package; it is not in the default Python on this PC. None of the fixes were applied or tested here.

## Working well
- The squared set is faithful: horn, slit mouth guard, green shoulder domes, centre-seam chest, ringed knees and black boots all match the sheet.
- Each silhouette is distinct at phone size (antlers, horn, shovel hat, goggles, spotted mace), and each carries its documented weapon.
- Joints stay closed through march, wind-up and blow; I saw no open elbow, knee or neck.

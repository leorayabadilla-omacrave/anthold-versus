# Audit 003: do the butterfly knights live up to the approved sheet?

Short answer: mostly yes in the air. Helmet, cream faceguard, belt eyespot, blue shoulders, ringed knees and the four extra wing designs all belong to the sheet. The faults are in the cutting: flat paint patches, see-through panes, drooping front wings, shots from the boots, and rough side-on art.

## What I looked at
- knights/final/butterflies-knight.jpg (the reference).
- shots/film: monarch-walk, and the attack strips of swallowtail, morpho, hawkmoth and atlas; shots/arena1-butterflies-v-flies.png.
- My own runs at 844x390, 2x: all five in flight in the real game (kit/tmp/audit-003-game.png), posed close up (audit-003-close.png, -z2.png), and the raw part sheets (audit-003-raw.png). Pixels counted on the real art.
- code.html 1060, 1147, 1200, 2005-2137, 2489-2560; tools/rig/big.json, side.json, export_big.py, export_side.py.
- Not measured: how often the side-on art shows in a real battle (that run timed out). The code shows it only for a landed or walking butterfly (poseBig, V<.5), so it is rarer than the flying art.
- Not viewed: the death and special strips.

## Problems, worst first
1. **[high] Shots leave from the boots, as a plain dot.** Crossbow, sceptre, atlatl and longbow all aim, then a small black ball appears under the feet. In morpho-attack, hawkmoth-attack and atlas-attack (bottom row) the dot starts below the boots. Line 1147 spawns it at posY(u)-6, and posY is foot level; the monarch's crossbow is about 70 world units higher in audit-003-game.png.
   Fix: drawing only, in draw()'s R.shots loop. When s.src.sp.id exists, draw the dot and its trail 60 units higher; for butterflies draw a 14-unit line along the flight path with a TEAMC-coloured tip instead of the 3.2 arc. Leave stepShots alone: no combat change.
2. **[high] Flat, dull blue blocks on the wings.** The area once hidden by an arm was painted one flat colour, with no veins. It covers 21% of the swallowtail's front wing, 16% of the monarch's two wings and the morpho's front wing, and 8% of the atlas's. On the morpho it is a visible pale-dark band right beside the shoulder. The patch is also the wrong blue: morpho 27,91,186 against 13,102,225 on the wing; monarch 21,78,175 against 2,83,213; atlas 18,62,145 against 0,80,192.
   Fix: in tools/rig/big.json set wings[].fill to morpho [13,102,225], monarch [2,83,213], atlas [0,80,192], swallowtail [23,77,164]. In export_big.py, after the fill step (line 85), draw 3 or 4 ink vein lines from the wing root ("at") across the patch, clipped to it. Rerun export_big.py, then export_side.py.
3. **[medium] The atlas moth's cream wing windows are holes.** Its "bone windows" show whatever scenery is behind, so its best feature turns green, brown or black by arena (atlas-attack, audit-003-game.png). A sampled pane pixel has alpha 0. The side-on art has cream panes, so they switch from cream to clear on take-off. The weapons sheet asks for cream window triangles.
   Fix: big.json, atlas, the wing that has "cut": add "fillc":[246,238,211] (BONE). export_big.py line 83 already supports this; the other wing is copied from it. Check that the wing's outer notches stay clear.
4. **[medium] In flight the front wing droops over the legs.** The sheet's wings spread up and out. In game the rear wing rises while the front one hangs beside the thigh, clearest on morpho and swallowtail, so the pose reads lopsided. In poseBig the wing gets the whole body lean (.3 radians in the air) on top of its beat (-.22 to .3), so the front wing sits about 5 to 34 degrees below its painted pose, before the small sprite tilt.
   Fix: in poseBig's wing line, for i===0 and SP[id].cls==="butterflies", subtract .35*N from the wing angle. Do not change the beat or the body lean. Look at hawkmoth separately: its wing0 is the rear wing, so leave it out.
5. **[medium] Rough or missing pieces in the side-on art.** When a butterfly lands and walks: the morpho has a torn blue and white scrap floating behind its thigh; the hawk moth has no atlatl at all, then has one again in the air; the atlas's bow is cut off just under the hand; the swallowtail's lance has lost its cream ring guard to a blue lump (audit-003-raw.png, top row; -z2.png, top row).
   Fix: tools/rig/side.json. Add a morpho "drop" outline round the scrap and widen the atlas "keep" outline to the bow's lower tip. For the hawk moth, set f.side false in fightSprite when id==="hawkmoth" until a weapon is cut in, so it keeps its armed front art.
6. **[low] The role mark looks like a loose antenna ball.** A round blue dot floats beside the head of all four ranged butterflies, about the size and colour of their blue antenna tips (audit-003-game.png).
   Fix: draw() line 2553: before fillText, strokeText the same glyph in BONE at lineWidth 3, so it reads as a marker, not art.
7. **[low] Red specks on blue knights' boots.** The boot part of swallowtail, morpho, hawkmoth and atlas holds 33 to 38 dark red pixels at the cuff. No red is on the sheet. Barely visible at game size, visible close up.
   Fix: in export_big.py, for butterflies, turn boot pixels with R>60 and R>1.8 times G and B to INK before packing.

## Working well
- Five different silhouettes at true phone size: spotted monarch, eyespot lancer, starry morpho, jet-like hawk moth, huge atlas. Keep them.
- The swallowtail is a faithful copy of the sheet: split shield crest, eyespots, lance, clubbed antennae, cream faceguard.
- Shoulders, elbows and knees stay closed in the flying and striking poses I rendered; no gaps found.

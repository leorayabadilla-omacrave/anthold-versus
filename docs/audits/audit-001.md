# Audit 001: do the ant knights live up to the ants sheet?
Short answer: the front (fighting) drawings mostly do. The side (marching) drawings are darker and rougher, and four of the six ants have badly cut parts that show when they fight. All fixes are art data only; no combat numbers change.

## What I looked at
- knights/final/ants-knight.jpg and the four species paintings the rigs are cut from (knights/imported-art/species/ant/03 to 06).
- Film strips: worker, leafcutter, wingedant and bullet walk; leafcutter, army and bullet attack. arena0-ants-v-beetles.png.
- code.html 2005-2137 (poseBig, fightSprite, sideBend), tools/rig/export_big.py, export_side.py, big.json, side.json.
- Two headless runs: each ant close up in 2 march and 4 fight poses, its part sheet, and a line-up at 844x390, dpr 2.
- I tried the fixes below in memory (nothing saved to the game) and compared before and after. Coordinates are in the picture each json already uses.

## Problems, worst first
1. **[high] Fire Ant loses its red flame cape on the march; Worker's cape turns blotchy black.**
   Fighting, the Fire Ant's cape is flat red like the sheet; marching, it is nearly black, so it flips colour when a fight starts. Red pixels in the cape area: Fire 91% fighting, 4% marching; Worker 97% and 40%. The side pictures were drawn dark and recolor() in export_side.py keeps dark paint dark.
   Fix: add "cape" outlines to side.json and, at the end of recolor (pass k in), paint inside them RGB (188,34,22) x (0.72 + 0.28 x brightness/110, capped at 1), leaving a 2 px ink edge (erode by el(2*U+1)). fire: [[45,50],[130,50],[134,86],[118,92],[45,98]]; worker: [[60,22],[125,22],[172,82],[160,92],[120,85]]. Run export_side.py. Tried: both capes read red with a clean ink edge.
2. **[high] Leafcutter fights with a sawn-off third arm.**
   A loose black and red stump hangs beside the waist in every fight pose, and the sword arm is square-ended with a notch at the elbow (leafcutter-attack.jpg, all frames). The arm and fore outlines in big.json miss the painted arm, so its left edge stays on the body.
   Fix, big.json leafcutter: sh [625,362], el [618,466]; arm [[590,398],[576,440],[596,490],[630,480],[652,430],[642,398],[640,372],[610,365]]; fore [[620,440],[612,500],[672,548],[706,532],[712,480],[668,432],[640,425]]. Tried: stump gone, arm whole in rest, wind-up and blow.
3. **[high] Army Ant's left arm is in two pieces and a red splinter sticks out of the right one.**
   The left forearm and sickle float beside the body with background showing at the shoulder; the splinter on the right upper arm is a slice of the sickle caught in the arm cut.
   Fix, big.json army: arm [[640,304],[652,290],[690,256],[712,325],[745,322],[768,370],[745,388],[700,388],[688,345]]; replace the second outline in "off" with the same points mirrored (x becomes 1024 - x). Tried: left arm joined, splinter gone.
4. **[medium] Flying Ant's wings look torn and its staff is snapped.**
   Both wings end in cut-off hooks where the outline runs inside the painted wing edge, and the staff steps sideways just behind the hand. This is the only ant seen front-on nearly all the time, since it flies.
   Fix, big.json wingedant: both wings' cut [[618,312],[645,308],[715,362],[805,455],[858,590],[838,594],[786,556],[852,640],[880,750],[868,752],[800,712],[720,652],[682,592],[632,440],[612,350]]; in wpn replace the points from [730,116] to [750,180] with [730,116],[752,138],[785,150],[930,186],[965,215],[900,219],[750,184]. Tried: smooth double-lobed wings, straight staff.
   The same run also trimmed the grey wing scrap at the knees with shin cut [[368,640],[338,658],[334,700],[300,745],[247.5,826.4],[306.6,860],[425,664.3]].
5. **[medium] Leafcutter's big leaf shrinks to less than half when it marches.**
   The leaf is its whole identity. Close up it is about 1.04 of the knight's helmet-to-sole height when fighting and about 0.47 marching, so it pops in size at each fight.
   Fix, export_side.py, before recolor: enlarge the leaf [[183,82],[199,108],[201,140],[190,168],[180,168],[168,140],[168,108]] 1.5x about [183,155] and lay it over the body. This does not enlarge the knight. Tried: clearly leaf-sized, still clear of the face, but line work is a little soft.
6. **[medium] Bullet Ant has a ghost second spear across its belly and a gap at the left shoulder.**
   The painted shaft is removed from the body and the hole filled with plain ink, leaving a black diagonal bar over the red stripe and belt. In the wind-up the left arm also pulls away from its shoulder plate.
   Fix: in export_big.py one(), after the "heal" steps, paint a new list "after" on the body. bullet: red (200,28,22) [[548,330],[582,325],[584,428],[562,428]]; belt (95,22,18) y 428-462, x 455-535 and 600-650, leaving the buckle clear. Also "under" ink [[330,285],[450,300],[450,380],[405,385],[345,330]]. Tried with one full-width belt: bar gone, but it hid the buckle, hence the split (split not tried). The shoulder patch narrows the gap but does not fully close it.

After any big.json change run export_big.py for that knight, then export_side.py, then rebuild the app copy. Check army and leafcutter deaths too: I did not re-test death poses with the new cuts.

## Working well
- Sheet costume carries over: black and red armour, red eyes, cream mouth guard, bent antennae, round belt and knee discs. All human bodies and legs.
- Six different outlines at phone size: trident, claw spear, leaf, sickles, wings, heavy spear.
- The Worker in its fighting pose is very close to the approved sheet, and leg joints stayed closed in every pose I drew.

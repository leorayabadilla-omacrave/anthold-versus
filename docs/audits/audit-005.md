# Audit 005: Crickets in game against knights/final/crickets-knight.jpg

## What I looked at
- The approved sheet, and the walk, attack, special and death filmstrips for the five crickets (mole-walk shows only its tunnel).
- Arena 2, plus one 3x run of the real game: all five crickets walking in line, and close-ups of march, stance and blow for each.
- code.html 2010-2100 (sideBend, poseBig), tools/rig/export_side.py, export_big.py, side.json, big.json, and the source paintings.
- Measured the paint colour in WALK_RIG and WALK_SIDE against knights/cutouts/crickets.png.

## Problems, worst first
1. **[high] The Field Cricket marches without its sword.** The sheet's own knight walks holding a hilt with a broken stub; a full blade appears only when it squares up to fight. All 16 frames of field-walk.jpg show it. The source painting has the whole sword, but it crosses the knees and `one()` in export_side.py erases it with the legs.
   Fix: in tools/rig/side.json add `keep.field = [[[78,158],[92,164],[118,184],[140,193],[170,195],[170,201],[135,203],[108,194],[80,172]]]` (starting outline; tune in the preview), then run export_side.py for `field` only. Same method already used for the katydid's staff.
2. **[high] The Camel Cricket's belt stretches like rubber as it walks.** The round buckle becomes a long egg and the right hip pulls out into a spike (camel-walk.jpg, bottom row frames 1-3). In `sideBend` (code.html about line 2021) the body is treated as a thin line, so the swinging arm drags the waist. By its formula, 30 px from centre at belt height the arm already has 29% of the pull on the camel, 42% on the mole and 65% on the field cricket; at 40 px it is 86% to 98%.
   Fix: give the torso width: `t=Math.max(1,Math.min(...)-18)` in place of `Math.min(...)+1`. One line, but shared by all 41 knights, so check a walk sheet of all of them.
3. **[medium] The chest changes colour when a knight turns to fight.** The sheet has a black breastplate with cream lines. The Field Cricket marches in a bright green one and fights in a black one; the Camel Cricket does the same with green chest panels. It reads as a costume change (field-walk against field-attack).
   Fix: add a `dark` outline list to side.json and, in `one()` after `recolor()`, multiply the colour of green pixels inside it by 0.2, leaving cream lines. Field starting outline: `[[115,104],[142,106],[141,134],[117,134]]` in frame pixels. Outline the camel's two chest panels too.
4. **[medium] The wrong boots, with a red chip.** Field, katydid and weta wear chunky-soled boots cut from the ANT sheet (`"sheet":"ants"` in big.json). The sheet shows slim smooth boots with a wide black cuff edged top and bottom in cream. The borrowed boots lack that cuff, and a dark red scrap of ant paint sticks out behind the front ankle.
   Fix: for these three, point `leg.boot` at the camel's own boot cut in big.json (slim, cream lines, no red; `"sheet":"camel"`, no `flip`), copy its `a` and `sole`, set `k` so the length matches, and rerun export_big.py, then export_side.py. If the ant boot must stay, start its cut below the red strip.
5. **[low] Greens are brighter than the approved colour.** Median light armour green is rgb(149,171,55) on the sheet cutout, but (175,202,54) field, (188,220,72) camel, (177,224,70) mole and (171,219,52) weta: brightness 79% to 88% against 67%. This is a deliberate lift for readability (`lift()` in export_big.py), but the four species that use the default 1.3 go further than the sheet's own knight, most visibly on the mole's big gloves.
   Fix: set `"gain":1.15` for camel, katydid, mole and weta in big.json, rerun export_big.py and export_side.py, and compare on the mossy arenas. Leave the field cricket as it is.
6. **[low] Purple fringe on the marching art.** 4.2% to 6.5% of solid pixels in the camel, field, katydid and weta march art are purple (mole 1.8%); the fight art has 0%. Close up, antennae, the naginata shaft and wing edges have a violet, slightly stepped outline.
   Fix: in `recolor()`, for crickets, set saturation to 0 where hue is 260-340 and brightness is under .5. Do not apply it to knights whose armour is purple.
7. **[low] The shield crest flips.** It is black left, green right on the sheet and on the march, but green left, black right in the fight, because the fight art is the sheet mirrored. The shield also jumps from the front arm to the back arm.
   Fix: in export_big.py flip only the shield face inside the field's `off` part left to right about its own centre. Leave the arm swap; correcting it needs a new pose. Enemy knights will still be mirrored, which is normal.

## Working well
- In the fighting stance the Field Cricket is very close to the sheet: black hatched chest, cream lines, round belt, ringed knees, green curved blade and hexagon crest.
- The five silhouettes are easy to tell apart: humped camel, shield field, winged katydid, big-gloved mole, plated weta. All keep human legs.
- Knee and shoulder joints stay closed in the walk, blow and fall. I found no open gaps at game size.

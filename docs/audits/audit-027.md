# Audit 027: Arena readability, The Meadow and The Garden Bed

## What I looked at
- shots/arena0-ants-v-beetles.png, arena1-butterflies-v-flies.png. Three headless runs at 844x390, dpr 2: both arenas with Ants v Beetles, Flies v Scorpions, Butterflies v Bees and Flies v Beetles (kit/tmp/a027-*.png).
- code.html 769-784 (arena list), 1546-1552 (colours), 2253-2255 (sprite queue), 2394-2413 (bake, painted arenas), 2489-2570 (draw), 2689-2730 (drawOver), 3864-3869 (frame).
- Measured the baked background with no knights on it, world x 230-1170. "Contrast" is the WCAG ratio against the median background brightness. 3:1 is the usual floor for graphics.

| Background band | ink #17110e | blue #2f78d6 | red #cf3d26 | gold #ffd257 | bone #f6eed3 |
|---|---|---|---|---|---|
| Meadow lane, y 390-500 | 8.9 | 2.1 | 2.3 | **1.5** | 1.8 |
| Meadow plants, y 300-385 | 4.0 | **1.05** | **1.04** | 3.2 | 4.0 |
| Garden soil, y 390-500 | **1.7** | 2.5 | 2.2 | 7.5 | 9.3 |
| Garden soil at the feet, y 510-530 | **1.3** | 3.3 | 3.0 | 10.1 | 12.6 |
| Garden plants, y 300-385 | 4.9 | 1.2 | 1.3 | 2.6 | 3.3 |

## Problems, worst first

### 1. HIGH: dark knights sink into the Garden Bed soil
Players see legs, weapons and black armour melt into the ground, worst with Flies, Ants, Beetles and Scorpions.
Evidence: 52% of the soil behind the bodies and 71% at the feet is near black (luminance under .05), against 0% in the Meadow lane. Ink on soil is 1.7:1. 42-80% of the pixels of every Fly, Ant, Beetle and Scorpion knight are near black too. The soil is also busy: brightness spread 34 against 6 in the Meadow (pebbles, clods, cracks). See a027-m1-flies-scorpions.png.
Fix: a dusty wash baked into the Garden only. In bake(), right after `lay(x,I.f,false)` (line 2406), if `map.art==="garden"`: on both contexts b and x, save, setTransform to identity, globalCompositeOperation="source-atop", fill the canvas with a vertical gradient from world y 100 to 640 of rgba(224,184,130,a), with a = .25 at 0, .25 at .45, .42 at .6, .42 at .85, 0 at 1; restore. World y becomes canvas y with `y*scale+oy`. Nests and knights are on other layers and stay untouched. It is baked, so it costs nothing per frame.
Tried in the running game (a027-w.png, before above after): dark legs, blades and wings stand clear and it still reads as a garden. With a near-identical wash (.30 at the top) ink on soil went 1.7 to 3.9, near-black soil 52% to 0%, spread 34 to 20. Do it together with problem 4: the wash lowers ring contrast.

### 2. HIGH: health bars, role marks and stars are painted under the knights
Players see bars chopped up by wings, helmets and tails as soon as two knights stand close, in every arena.
Evidence: draw() paints bars (2552), role marks (2553), chevrons (2554) and stars (2555) straight away, but knights only queue in sprite2 (2254) and are painted later by flush(main) in frame() (3867). In a027-p0-before.png two blue bars are cut by a Botfly wing; in arena0-ants-v-beetles.png the bar row is broken by helmets.
Fix: wrap lines 2552-2555 in `labels.push(()=>{...})` (new `let labels=[]` beside spriteQ, capturing the per-unit consts) and in frame(), straight after flush(main), run `for(const f of labels)f();labels=[];`. drawOver still lands on top.

### 3. MEDIUM: the role mark is team-coloured text on leaves of the same brightness
The small circle, square or triangle by the helmet is a speck; you cannot tell the role or the side from it.
Evidence: line 2553 draws 12 world px, which is 7.6 CSS px on an 844 wide phone, at .85 opacity with no outline. Helmets reach the plant band, where blue is 1.05:1 and red 1.04:1 in the Meadow, 1.2 and 1.3 in the Garden.
Fix: line 2553: globalAlpha 1, font 700 16px, lineWidth 3, lineJoin "round", strokeStyle INK, strokeText before fillText, and fill with the lighter pair miniMap() already uses (#6db1ff and #ff6a4d). Against its ink outline that is about 8:1 and 6.6:1 on any arena.

### 4. MEDIUM: team rings and shots have no edge of their own
In the Meadow the ring is a thin mid-tone line on a mid-tone floor. In the Garden plain ink shots vanish against the soil.
Evidence: line 2546, ring 2.5 world px (1.6 CSS px), 2.1:1 blue and 2.3:1 red on the Meadow lane, and flyers' rings fade to 35%. After the wash in fix 1 the Garden rings fall to about 1.2-1.3:1. Line 2563: ink shot, radius 3.2 (4 CSS px wide), ink trail at 45% opacity, 1.7:1 on soil; its bone rim is only .8 world px (.5 CSS px). The shot part is from code and colour, not from a picture.
Fix: line 2546, stroke the ellipse twice: INK lineWidth 5, then TEAMC lineWidth 3; raise the flyer floor from .35 to .6. Line 2563: rim lineWidth .8 to 1.6, and for ink shots use BONE for the trail when `R.map.art==="garden"`.

### 5. MEDIUM: gold special effects wash out on the Meadow's tan lane
The charge-up ring and the landing rays look like pale scratches on sand; in the Garden the same effect pops.
Evidence: #ffd257 is 1.5:1 on the Meadow lane against 7.5:1 on the Garden soil. Charge ring lineWidth 2.5 (2694) and rays lineWidth 4 (2711) have no dark edge. The shockwave (2712) already has an ink understroke.
Fix: use that same trick. At 2694 stroke INK lineWidth 5 first, then gold 2.5. At 2711 draw the 8 rays twice: INK lineWidth 7, then gold 4. Drawing only; no combat numbers change.

### 6. LOW: the plants behind heads are as sharp and inked as the knights
Antennae, helmets and flyers compete with outlined leaves and white clover, mostly in the Meadow.
Evidence: spread 43-52 in the Meadow plant band against 6 on its lane; 10-15% of it is near-black line work. Flyers' heads sit in this band.
Fix: the same wash helper for `map.art==="meadow"`: rgba(239,230,203,a), a = .3 at 0, .3 at .42, 0 at .5, 0 at 1. Tested: in the flyer band near-black fell 10% to 0% and ink contrast rose 4.2 to 6.3; the lane is unchanged.

## Working well
- The Meadow lane is an excellent stage: flat (spread 6), light, ink knights at 8.9:1. Use it as the target for other arenas.
- Damage numbers and callouts (PIERCE! 19) stay readable on both arenas thanks to their 5 px ink outline.
- Nests have strong outlines and keep their shape on both backgrounds.

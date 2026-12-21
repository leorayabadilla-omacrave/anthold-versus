# Audit 008: Termite knights against knights/final/termites-knight.jpg

Verdict: the fighting poses live up to the sheet. The marching poses do not: they use a second, older set of side-on paintings (WALK_SIDE) with other colours and other gear, and knights swap between the two on contact.

## What I looked at
- knights/final/termites-knight.jpg.
- Film strips: alate-walk, alate-attack, nasute-attack, major-walk, major-attack. Screen: arena5-termites-v-crickets.png.
- code.html 1060, 1147, 1247-1254, 2005-2137 (rig), 2519-2563 (draw), 2738-2749 (crests). tools/rig/export_side.py, side.json, big.json.
- One headless run at 844x390, 3x sharpness: every termite drawn by poseBig marching, standing, winding up and striking, all rig pieces, and all five on the field. Images are in KIT\tmp\audit-008-*.png (A, B poses; C pieces; D field; Z close-ups).
- Colour figures: median of the mid-tone pixels (brightness 95-205) in each picture. Sheet crest tan is RGB 164,126,81, saturation 0.51.

## Problems, worst first
1. **[high] The Major marches without its shield, then a huge one appears when it fights.** Marching, it holds the mattock in both hands with no shield. Squared up, it has a shield about 110 px wide by 230 px tall on a figure about 340 px tall (close-up scale). The "holds the line" defender loses its signature gear for the whole march, and the outline jumps on contact. Evidence: audit-008-B.png lower row, D.png top against bottom; major-walk.jpg against major-attack.jpg. Cause: in poseBig the `if(sd)` branch draws only SIDE_IMG and returns, so part "off" is never drawn.
   Fix: just before the `for(const far of[1,0])` leg loop, add `if(sd&&id==="major")part("off",...at([-6,-44]),B,.8,.8);` so the shield is slung on its back, behind the body. Tune the two offsets by eye. Drawing only.

2. **[high] Marching armour is grey-white, with pink on the Major, instead of termite tan.** Median saturation, marching against fighting: Alate 0.16 / 0.35, Nasute 0.27 / 0.42, Major 0.28 / 0.42. Worker (0.46 / 0.47) and Kamikaze (0.50 / 0.53) match. The Major's shoulder, chest and forearms look pale lilac, while the live legs under them are the right tan. The knight looks made of two colours and changes colour when it turns to fight. Evidence: A.png rows 1 and 3, B.png row 2, major-walk.jpg.
   Cause: recolor() in tools/rig/export_side.py only moves pixels with saturation above .38, so grey armour is left as "cream".
   Fix: at the end of recolor(), for k in alate, nasute, major (pass k in): where saturation < .38 and value is .30 to .86, set hue 34 and saturation .45. For Alate, skip the wing area. Then rerun `python tools/rig/export_side.py preview.png alate nasute major`.

3. **[high] The Major's big shield is blank.** The sheet's shield carries the split field and two soldier jaws. The Worker's shield has it; the Major's is a flat black slab, the largest dead area on any termite. At game size it reads as a hole in the picture. Evidence: arena5-termites-v-crickets.png, major-attack.jpg, C.png bottom left.
   Fix: the crest path already exists (SIGIL.termites.d, line 2749). When WALK_IMG.major loads, draw it once into the atlas: translate(228,114), scale(1.3), fill #b98f5a, stroke #f4ead2 width 2, then set the image source to that canvas's data URL. The centre comes from the "off" piece at [155,0,162,232]; tilt about 0.1 rad to follow the shield. Guard so the onload runs once.

4. **[medium] The Nasute's glue comes out of its boots, not its nozzle.** The droplet appears at the feet and rolls along the floor. The nozzle is roughly 90 world units higher. This hides the one thing the costume is built around. Evidence: nasute-attack.jpg, second row, frames 2 to 7; strike() line 1147 starts the shot at `posY(u)-6`.
   Fix, drawing only: at line 2563, when `s.sp.glue&&s.t.sp`, wrap the drawing in ctx.save(); ctx.translate(0,-85); ... ctx.restore(). Leave line 1147 alone so flight time and balance do not change.

5. **[medium] The Worker is the sheet's own knight, but its mattock turns into a stubby hammer on the march.** The sheet and the fighting pose have a long black blade and a hooked spike. The marching picture ends in a short block with a flared cap. Evidence: Z.png, top left against top middle.
   Fix: in tools/rig/side.json add a "drop" outline for tworker around the tool head. In export_side.py paste the mattock head from the Worker's WALK_RIG "fore" piece (117x136, already in the file) at the painted hand before packing, then re-export tworker only.

6. **[low] The Worker's legs look cut out with scissors.** Thighs and shins end in straight angular edges, the shins narrow sharply below round knee discs, and the soles are ruler-flat. The other four termites have full, rounded legs. Evidence: Z.png top middle, C.png top right (shin 31 px wide against 39 on Kamikaze and Major). It shows close up, barely at phone size.
   Fix: in tools/rig/big.json, reuse the Kamikaze's shin and boot outlines and source art for tworker (same knee disc and black boots). Re-export and check that its feet still touch the ground.

7. **[low] The marching Kamikaze has a web of brown cloth between fist and hip, and a pinkish forearm.** The hem was inked straight across the gap, so it looks like a cape. Evidence: Z.png top right.
   Fix: in side.json add two "drop" outlines for kamikaze, in the gaps between each forearm and the hip, and desaturate hue 300-20 on the weapon forearm. Re-export kamikaze only.

## Working well
- Fighting poses: belt disc, skirt plates, barred mouth guard, spiked helm, knee rings, cream piping and tan all match the sheet, and I saw no open shoulder, elbow or hip in the poses I rendered.
- The five outlines are easy to tell apart at 844x390: wings, small hex shield, tank and nozzle, crystals, great horns. Keep them.
- Human bodies and legs throughout; the Worker's shield crest is faithful.

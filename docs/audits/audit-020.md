# Audit 020: Art style coherence (knights, arenas, nests, paper UI, disasters in one frame)

## What I looked at
- Shots: arena1, arena5, battle-crowd-133s, battle-overtime, size-1366x768 battle and menu, menu-picked, deck-cards, dossier.
- code.html lines 693, 1062-1073, 1271-1406, 1516, 1996-2000, 2134-2239, 2394-2750, CSS 9-60 and 483.
- 5 headless runs at 844x390, 2x pixels: all 8 disasters over the 6 arenas, the free wave for all 8 colonies, nest close-ups, a termite wall, and trial fixes patched into the page only. My images are KIT\tmp\a020-*.png.

The knights, arenas, crests and paper UI already agree: thick ink lines, flat colour, one paper tone. The breaks come from older or code-drawn things that share the field with them.

## Problems, worst first

### 1. [high] Red scribble insects from an older version walk among the knights
- **Player sees:** every 20 s, three small ragged black-and-red bugs leave each nest. Every colony's bugs use the same two colours, so blue Butterflies send red ones. Your own bugs are also edged in red, the enemy's team colour.
- **Evidence:** line 1516 spawns `bug_<class>`. They have no knight art, so `bugSprite` (2136-2239) draws them in INKC/EMBER with `offRegister` (a red misprint) and the `fuzzS` rough filter. See a020-w.png (all 8) and a020-f3.png.
- **Fix:** in `bugSprite`, for `sp.bug` only, skip `offRegister` and `fuzz` on both return paths (2141 and 2239). Turn the ember pixels into `SIGIL[sp.cls].col` once, before caching, then add a 1.5 px INKC outline. I tried the recolour without the outline: a020-x.png, left before, right after. Clean lines and colony colours; the termite needs the outline because its tan vanishes on sand. No combat change.

### 2. [high] Wildfire and Hailstorm turn whole armies into pale ghosts
- **Player sees:** knights lose all colour and become flat cream cut-outs for the whole disaster. The best art on screen disappears.
- **Evidence:** `hurt()` line 1070 sets `t.flash=6` on every call, and these disasters call it 60 times a second. `draw` paints 70% bone while `flash>3`. Measured on one beetle: washed out for 299 of 300 ticks in Wildfire and 239 of 240 in Hailstorm. Sunbeam (17 ticks) and Tornado (37) do it while they touch. Burn and poison use the same path (1187-1190).
- **Fix:** line 1070, change `t.flash=6` to `if(kind==="hit"||a>=2)t.flash=6`. Boulder (45) and Earthquake (10) still flash. Tested with an equivalent patch: full colour stays, a020-f.png, first against second picture. Visual only.

### 3. [high] Nests are pixel art; everything else is smooth ink drawing
- **Player sees:** stair-stepped edges on the two largest objects, right beside smooth crests, knights and ground. Clearest on Bees and Beetles.
- **Evidence:** nest frames are 256x249; the two I counted use 24 and 25 colours. They are drawn with `imageSmoothingEnabled=false` (2503) at 0.95 x 0.63 x 2 = 1.2 screen pixels per art pixel, so the steps are also uneven. See a020-n-before.png.
- **Fix:** a one-off free Pillow pass on the `NEST_PNG` sheets: enlarge 4x (Lanczos), `MedianFilter(13)` on colour and alpha, save at 2x size as WebP. In `nestFrame` (2000) use 512x498 source frames; at 2503 set smoothing to true. The same nests come out with smooth ink edges: a020-nf.png, bottom-left of each nest's four. Quality 82 takes the 8 sheets from 314 KB to 697 KB. Turning smoothing on alone only blurs the steps.

### 4. [medium] Disasters are bare geometry, and ground effects miss the knights' feet
- **Player sees:** the boulder is a shiny grey ball, the tornado a stack of see-through ovals, quake rocks perfect circles. Wildfire is two tiny flames per knight, floating on the soil well below the boots.
- **Evidence:** `drawDisasters0` (2589-2655) uses `arc`/`ellipse`. The flames (2513) are 13x18 world units, about 8x11 px on a phone, at `groundY-8`, while the lane is at `LANE_DY=-40` (1548), so they sit about 20 px under the feet. See a020-g.png and a020-z.png.
- **Fix:** flames: y = `groundY(fx)+dep(u)-14`, scale 2.2 to 4.5. Boulder: a 12-point uneven outline, flat `#8e8170` with one `#5e5244` shadow side and a 4 px ink line, no gradient; move it to `g+LANE_DY[2]`. Quake rocks: 5-point polygons. Tornado: fill one funnel outline at .5 alpha with a 3 px ink edge behind the rings. Drawing only; hit areas stay the same.

### 5. [medium] The termite wall is a black tombstone with a red triangle
- **Player sees:** a flat black hump beside fully painted knights and nests. It looks like missing art, and yours carries the enemy's red.
- **Evidence:** lines 2515-2517 fill one curve with INK and add `tri2` in EMBER. See size-1366x768-battle.png (centre) and a020-wall.png.
- **Fix:** keep the shape. Fill `#c98a4a` (the termite colour), shade the right third `#8a5a2e`, stroke INK at 3, add three small dark holes like the termite nest, and replace the triangle with a small `TEAMC[w.team]` flag. When hit, fill BONE instead of EMBER.

### 6. [low] "your nest" and "enemy nest" have thorny halos
- **Player sees:** cream spikes sticking out of the two labels in every battle. No other lettering does this.
- **Evidence:** `bake()` strokes the rough Rubik Dirt font at width 5 with the default pointed joins (2408 and 2480).
- **Fix:** add `x.lineJoin="round"` beside `x.lineWidth=5` on both lines. Tested: a020-n.png, spikes gone.

## Working well
- Knights and arena paintings share the same ink weight and flat shading, even on the Night Porch.
- The menu's tinted colony portraits, paper panels, hard shadows and crests are one clear identity. The same crests on the field poles link the menu to the battle.
- Nest damage stages are strong and readable. Smooth the edges but keep the designs.

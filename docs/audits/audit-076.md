# Audit 076: Memory on phones

## What I looked at
- code.html 1556-1571, 1985-2137, 2264-2270, 2394-2413, 2484-2560, 2762-2766, 898-925, 2867, 3110-3121, 3715-3745, 3836-3878; app/sw.js.
- Three headless runs of versus.html at 844x390, touch, dpr 3 (the game caps drawing at 2x). I tracked every canvas made and counted width x height x 4 bytes for those still alive after forced garbage collection.
- Limits: this was Chromium on a PC, not a real iPhone, and iOS was not tested. I saw no crash. From general knowledge, not measured here, iOS Safari caps total canvas memory (a few hundred MB, less on old phones) and reloads heavy pages. Images decoded by the browser come on top of these figures.

| Moment (one page, no reload) | Canvas memory alive |
|---|---|
| Menu, fresh | 0 MB |
| Match 1 (ants v beetles) | 124 MB |
| Match 2 (butterflies v flies) | 179 MB |
| Match 3 (crickets v scorpions) | 221 MB |
| Match 4 (bees v termites) | 295 MB |

(The matches were about 47 s of play each, not full rounds.)

## Problems, worst first
1. **[high] Knight picture caches are never emptied, so every new colony adds memory.** Player risk: after several matches the page reloads to the menu, or canvases come up blank.
   Evidence: 124 to 295 MB above. By match 4: walk stills (AN_FR, 2006/2131) 56 canvases, 82 MB; bent march poses (SIDE_BENT, 2012) 115 canvases, 38 MB, plus 6.7 MB of raw arrays. All 41 species fully bent would be 189 MB, and one still each is 60 MB. Neither `newMatch`, `startRound` nor `menu` clears anything.
   Fix: at the top of `startRound` (912), keep only the two colonies in play: `const keep=new Set(M.pl.map(p=>p.cls));for(const o of[AN_FR,SIDE_BENT,spriteCache])for(const k in o){const s=SP[k.split("|")[0]];if(s&&!keep.has(s.cls))delete o[k];}`. `spriteCache` must be included because it holds the same stills. Clearing the caches mid-match in my run drew on without errors.

2. **[high] Two full-field layers per arena are completely empty, and are drawn every frame.** Player sees nothing from them; they cost memory and drawing time.
   Evidence: `drawNest` returns at once when the painted nest is ready (2322), but `bake` (2407) still makes a full layer per nest and runs `fuzz` on it. I scanned both: 2016x780, zero painted pixels. That is 12 MB kept, 24 MB while baking. On an 1180x820 tablet it is about 18 MB kept.
   Fix: in the arena branch of `bake`, start the `nests` callback with `if(nestSpr[i])return null;`, and in `draw` (2499) use `c&&ctx.drawImage(...)`.

3. **[high] Old field layers pile up after each re-bake.** Player risk: memory jumps at round start, on rotation and when the browser bar moves.
   Evidence: each round start baked twice (at oy -171.6, then -203.8 once the dock settled). Ten re-bakes took live canvases from 46 to 100 MB; ten more with `fuzz` switched off fell to 22 MB, so the `fuzz` copies (2266) are what lingers. Browsers without canvas filters skip `fuzz`, but there the old layers still wait for garbage collection.
   Fix: before `baked={...bake(),key}` (2493) set `width=0` on the old `back`, `ground`, `front` and `nests`. `startRound` sets `baked=null` (about 924), so release there too: one helper `dropBake()` used in both places and in `menu`. Fix 2 also removes the only `fuzz` calls in arenas.

4. **[medium] Nothing is released when the player switches apps, and a killed page loses the match.** Player sees: answers a message, comes back to the menu.
   Evidence: `visibilitychange` (3738) only suspends sound and pauses. After `menu()` the caches and the last field were all still alive. No match state is stored (localStorage holds only decks, relics, collection, sound, difficulty, auto and tutorial flags).
   Fix: when `document.hidden`, call `dropBake()` and empty `WALK_POOL` (set each canvas `width=0`, then delete the keys). Both rebuild by themselves on the next frame. Do the same in `menu()`. This lowers the chance of a kill; it does not save the match.

5. **[medium] Every hit knight gets its own second full-size canvas that is kept.** 
   Evidence: `flashSprite` (1571) stores a twin on each pooled canvas (`s.fl`). One pooled fighter is 1000x712 = 2.7 MB, so a flashed one costs 5.4 MB. Match 2: 12 fighters 33 MB, 3 falling 16 MB, 9 flash twins 16 MB. By my arithmetic (k 7.49, px 3.5, 1.26 px per unit) the art is shown at about 59% of that size.
   Fix: at 2550 take the flash canvas from the shared pool, `flashSprite(pspr,poolSprite(u.sp,250,178))`, and let `flashSprite(s,o)` draw into `o` (clearRect first) without storing it. Twins then exist only for knights flashing in the same frame.

6. **[low] Hand cards are encoded far larger than shown.** 
   Evidence: `icon` (2764) makes a 576x448 PNG (1 MB decoded, 120-183 KB of text) for a picture 40-53 px wide, and does it again on every hand redraw.
   Fix: store the result per species in a small object and draw it at 288x224 (still 5x the shown CSS width). Check the dossier and deck screen still look sharp.

If only one hour is available: do 1, 2 and 3. No fix here touches combat numbers or the look of the knights.

## Working well
- Drawing is capped at 2x (`DPR`, 3715), so 3x phones do not pay for 9 pixels per point.
- `poolSprite` reuses canvases between frames; the pool stayed at 12 fighters and 3 falling from match 2 on.
- `sideBend` drops its raw pixel arrays once all 13 poses exist, and builds at most one pose a frame.

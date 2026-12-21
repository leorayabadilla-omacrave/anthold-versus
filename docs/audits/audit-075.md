# Audit 075: Start-up time (what shows while the file loads, splash or progress, font swap)

## What I looked at
- code.html lines 1-8 (head), 123, 215-265, 545-551 (menu HTML), 606 (script start), 912-926 (startRound), 1995-2008 (image creation), 2267 (fuzz), 2322 (drawNest), 2395-2415 (bake), 2488-2493 (draw), 2762 (show), menu(), the last lines, build-app.py, app/sw.js.
- app/index.html cut off just before its script, at 844x390 and 390x844: this is what a player sees during the download.
- Headless timed loads at 844x390, 2x pixels: full speed, 4x slower CPU, font stylesheet delayed 4 s, font hosts blocked. Then timed match starts, with and without the fuzz step.
- Limits: files came from disk, so download times below are arithmetic. Headless Chrome draws without a graphics chip, so the match-start times are worse than on a real phone; trust the ratios, not the exact milliseconds.

## Problems, worst first
1. **[high] During the whole download the player sees a dead, half-empty menu with no "loading" word.**
   - Sees: the title, an empty gap where the knights go, "Bot" with no choices, a live-looking "Sound on" that does nothing, and a faded "Start the match". It looks broken, not busy.
   - Evidence: the first 73 KB holds all the HTML and paints at once. Everything else is one script (line 606) and menu() is called on its last line. The file is 7.48 MB, 5.45 MB gzipped: about 4.4 s at 10 Mbit/s, 11 s at 4 Mbit/s. Upright looks the same.
   - Fix, part 1: at line 547 put `<p id="boot" role="status">Loading the knights...</p>` inside `#classes`. menu() already empties that box, so it goes away by itself. Add `#menu:has(#boot) .foot{visibility:hidden}` and `#boot{grid-column:1/-1;min-height:127px;display:grid;place-items:center}` (127 px is the real card height, so nothing jumps).
   - Fix, part 2, real progress: put the big art constants in their own `<script>` tags, same file, before the main one (ARENA_ART 2.97 MB, WALK_RIG 2.02 MB, WALK_SIDE 0.74 MB). After each, one line sets a bar's width by bytes received. Check that the tests and build-app.py do not expect a single script tag.
2. **[high] A slow Google Fonts reply leaves the screen blank.**
   - Sees: plain empty paper, not even the title.
   - Evidence: line 7 is a normal stylesheet link, which blocks painting. With its reply held 4 s, first paint moved from 356 ms to 4,316 ms. With the hosts blocked outright it was 144 ms, so a hanging connection is the bad case. The game itself needs nothing else from the network.
   - Fix: delete line 7 and embed the Latin fonts as base64 `@font-face` rules in a `<style>` placed after the menu HTML (so they do not delay it), with `font-display:swap`. Sizes: Rubik Dirt 310 KB, or 209 KB cut to basic letters, digits and punctuation; Barlow Condensed three weights 44 KB. That adds about 340 KB (4.6%) with the cut version. Both fonts are free. Quick alternative: `media="print" onload="this.media='all'"` on the link, which fixes the blank screen but not problem 4.
3. **[high] "Start the match" freezes the menu before the arena appears; about half of the wait is spent on blank pictures.**
   - Sees: the tap seems ignored, the menu stays, then the arena shows and hangs once more on "3".
   - Evidence: the first two frames took 634+617 ms and 669+653 ms at full speed, against about 110 ms after that; 2,491+2,420 ms on the 4x slower CPU. Cause A: bake() runs fuzz(c,"fuzzL") on a full-field layer (2016x780) for each nest, but drawNest() returns at once when the painted nest is ready (line 2322). All 4 layers it filtered were completely blank. Skipping them gave 289+236 and 354+352 ms. Cause B: bake() runs twice each time, because the field size or offset in the key (line 2492) changes after the first frame; the dock's ResizeObserver refit is the likely reason.
   - Fix A: at both nest lines (2407 and 2479) use `return nestReady(p.cls)?c:fuzz(c,"fuzzL")`. No visual change.
   - Fix B: in startRound(), after `show(null);renderDock();`, call `hud();resize();` so the dock has its final height before the first bake. Count bake() calls to confirm one, not two.
4. **[medium] The installed app can lose its lettering on its first offline launch.**
   - Sees: title, names, clock and "Fight!" in a plain system font (audit-075-menu-4fail.png and battle-fail.png show the look).
   - Evidence: from code, not run offline. sw.js saves only index.html, the manifest and two icons on install. Fonts are saved only when requested through the worker, but on the first visit they load before it takes over. build-app.py's comment says "fonts included".
   - Fix: embedding the fonts (problem 2) fixes this with no change to sw.js.
5. **[low] If the display font arrives after a match starts, the nest names keep the fallback font.**
   - Evidence: from code; my test could not hold the font back long enough to picture it. bake() paints "your nest" and "enemy nest" into the ground layer (the `x.font="26px 'Rubik Dirt'..."` line), and the key at 2492 has no font part, so the layer is not repainted.
   - Fix: once at start-up add `document.fonts&&document.fonts.ready.then(()=>{baked=null;});`.

## Working well
- The menu is ready fast once the bytes are there: 0.6 s at full speed, 1.1 to 3.2 s on the 4x slower CPU. First paint is 160 to 356 ms when the fonts answer.
- The font swap does not jolt the menu: the page box is about 275 px high with either font.
- Browsers decode the art only when it is drawn. All 12 arena pictures would take 113 MB of memory if decoded together; do not add a "decode everything" preload.

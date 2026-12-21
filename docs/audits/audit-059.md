# Audit 059: colour contrast of UI text and states (WCAG AA)

AA asks for 4.5:1 for normal text, 3:1 for large text (24 px, or 18.7 px bold) and 3:1 for meaningful symbols. Line numbers are code.html / versus.html.

## What I looked at
- CSS 9-552, dock and deck code 2762-2830, canvas text 2409, 2481, 2553, 2719-2736.
- Three headless runs at 844x390. Run 1 walked every visible text item on 12 screens (menu, picked, dossier, deck, relics, countdown, merge, low food, disasters, coach, pause, end) and worked out text and background colour with opacity included. Run 2 sampled the real pixels behind "GET READY" in all six arenas. Run 3 took clean countdown shots on the two worst arenas.
- Limits: the display font is speckled, so its true contrast is a little lower than the figures. Gradients were checked by eye.

## Problems, worst first
1. **[high] "GET READY" vanishes on dark arenas.** Every round opens with it. It is plain ink #17110e with no outline (line 2736). Median contrast: Creek 1.62 (average background #423722), Garden Bed 2.02 (#5c361b), Night Porch 3.61 (33% of it under 3:1). Meadow 8.06, Log Hollow 8.27 and Sandpit 7.31 are fine. The big number above it is ink too and also sinks into the Garden Bed soil.
   Fix: in the countdown block of drawOver, set `ctx.lineJoin="round";ctx.strokeStyle=BONE` and stroke before the ink fill: lineWidth 10 for the number, 6 for "GET READY". The nest labels already do this.
2. **[high] The Merge button is unreadable when you cannot afford it yet.** This is when a player checks the merge price. Line 469 fades the whole button to 50%: "MERGE x2" #b1a58c on #ecd188 = 1.63; bonus line #a8956d = 1.96; price #878071 = 2.63; old price #b4a47b = 1.64.
   Fix: line 469 `.cmerge.poor{background:#d9cfae;color:#4a3f36;opacity:1;box-shadow:none}` gives 6.56 and still looks off. Line 422: the struck-out price goes from opacity .55 to .8 (it is 3.36 even when affordable).
3. **[high] Deck card headers (food cost and role) fail for five of eight colonies.** 9 px bone text on the colony colour (lines 70, 307): Bees #e2b33c 1.68, Termites #c98a4a 2.51, Crickets #7fa32a 2.52, Flies #7c6fae 3.81, Ants #cf3d26 4.16. Beetles sit on the line at 4.50; Butterflies 4.90 and Scorpions 4.61 pass. Relic headers: Legendary #c9910f 2.40, Common #8a8174 3.31, Rare #2d6fb5 4.46.
   Fix: line 70 `.tc-rar{background:var(--ink);border-bottom:3px solid var(--rc)}`: about 16:1 for all, and it matches the battle cards. Raise line 307 from 9px to 10px.
4. **[medium] The one red just misses AA wherever it carries small text.** #cf3d26 with #f6eed3 = 4.16, and 4.01 on #f2eacd. Hits: food cost on each hand card (10 px), Easy/Normal/Hard when chosen (16 px), Start and To battle (22 px, regular weight), small red labels such as BATTLE DECK (14 px), dossier roles and cost (11 px).
   Fix: line 10 `--ember:#c2361f` gives 4.71 and 4.54. One value, hardly visible change. Leave the canvas EMBER (line 1546) alone.
5. **[medium] The main button on the first screen reads at 1.89.** Before a colony is picked, "Start the match" is #f6eed3 on #e49e85 and "My deck" #f6eed3 on #928b7a = 2.93, from `button:disabled{opacity:.45}`. AA exempts disabled buttons, but a new player should still be able to read what comes next.
   Fix: add `#menu .foot button:disabled{opacity:1;background:#d8c9a0;color:#4a3f36;box-shadow:none}` = 6.22.
6. **[medium] The role marks over knights are nearly invisible.** Line 2553 draws them 12 px in world units (about 8 px on a phone), 85% opaque, no outline. Against average ground colours: enemy red 1.12 (Night Porch) to 2.09 (Creek), your blue 1.19 to 2.27. Symbols need 3:1.
   Fix: add `ctx.lineWidth=3;ctx.strokeStyle=INK;ctx.strokeText(...)` before the fill and set globalAlpha to 1, as the merge stars do on line 2555. Against the ink edge blue is 4.26 and red 3.87.
7. **[low] Relic symbols are pale.** Legendary heart #c9910f on #f6eed3 = 2.40; Common symbols in your slots #8a8174 on #e5ddc4 = 2.82.
   Fix: lines 61 and 72, `.gl{color:color-mix(in srgb,var(--rc) 65%,var(--ink))}`.

None of these fixes touch combat numbers.

## Working well
- Body text and score strip: ink on bone is about 16:1, and muted brown #6b5b45 passes 4.5 on every plain panel (only exception: the small food rate over the pink food fill, #edc7ad, is 4.17).
- Nest labels have a pale outline, and damage numbers a dark one, so both read on any arena.
- Pop-up messages and the yellow coach tip pass easily. "Get ready" on a disaster card is #f0c24d on #8f2617 = 5.10.

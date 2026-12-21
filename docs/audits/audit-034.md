# Audit 034: Large phones (932x430) with notch insets
## What I looked at
- Three headless touch runs at 932x430 with simulated iPhone Pro Max insets: 59 px left, 59 px right, 21 px bottom (Chrome's safe-area override). I drew the camera island at about x 11-48, y 152-278; its exact place is my estimate, the insets are the measured layout input. Not tested on a real phone.
- Menu, dossier, deck, battle, pause and end card, with element positions measured. The battle was also run with no insets.
- code.html lines 26, 41, 123, 159, 254-265, 293-328, 340-372, 390-460, 2789, 3715-3721, 3846. app/index.html has `viewport-fit=cover`, so the page really does go under the notch.
- The fixes marked "tried" below were injected in the headless page and looked at. No game file was changed.

## Problems, worst first
1. **[high] Menu, dossier and deck run under the camera island.** Player sees: part of the Ant card and its name covered, "Relics you bring" and the "Cards" tab cut off, and Start the match reaching past the safe edge. Evidence: safe area is x 59-873, but the menu panel is x 8-924, the Ant card starts at x 24, the Cards tab is x 30-90, Start ends at x 908. Line 159 sets `.overlay{padding:8px}` with no safe-area values.
   Fix (tried, works): in the max-height:520px block use `.overlay{padding:8px max(8px,env(safe-area-inset-right,0px)) max(8px,env(safe-area-inset-bottom,0px)) max(8px,env(safe-area-inset-left,0px))}`. The menu then sits at x 59-873 and all 8 colonies still fit in one row.
2. **[high] The battlefield ignores the insets, so a nest sits behind the island.** Player sees: the left third of their own nest hidden for the whole round. With the phone turned the other way the right-hand nest takes the hit. Evidence: `resize()` (3720) scales by full `clientWidth/1340`; nests are centred at x 70 and x 862, drawn to the screen edges at x 0 and x 932.
   Fix: at the top of `resize()` set `const s=getComputedStyle($("dock")),pad=on?Math.max(0,Math.max(parseFloat(s.paddingLeft),parseFloat(s.paddingRight))-23):0;VIEW.w=1340*cv.clientWidth/(cv.clientWidth-2*pad);` (after `on` is defined). At 59 px insets pad is 36. I tried that resulting VIEW.w (1452), not the padding-reading code: the nest mostly clears the island, the arena art still fills the screen, and the whole field stays in view. Knights draw 8% smaller (scale 0.696 to 0.642). World distances do not change, so no combat number moves. Full 59 px padding also works but costs 13%.
3. **[medium] The deck screen shows only the top of one card row.** Evidence: the header takes y 30-210 and the pool starts at y 266 of 430, while the relic row leaves about 390 px empty on its right. The title, deck and relics each take a full row.
   Fix (tried with fix 1, works): `@media (min-width:800px) and (min-height:400px) and (max-height:520px){.cx-title{order:-2}.cx-load:nth-of-type(3){order:-1}}`. Relics move beside the title, the pool starts at y 208, and one full card row is visible.
4. **[low] The menu leaves a third of the height empty.** Evidence: the panel is y 77-353, so 154 of 430 px is blank, while the colony art is about 71 px tall inside the picker.
   Fix: in the same media block, `#menu .pick .art{height:100px!important}`. I tried 150 px: it fits (panel y 28-389) but crops weapons and wings, so stay near 100 px and check the Ant and Butterfly art. 100 px itself was not tried.
5. **[low] Card space is blank even with the notch.** Evidence: hand cards are 163 px wide with insets and 197 px without, but hold only a 44 px portrait and one role word. The health and damage chips already exist in the markup (2775) and are switched off by the `display:none!important` rule at line 319.
   Fix: for `(min-width:900px) and (max-height:520px)` turn `.cchips` back on, showing only the first two chips (health, damage), at 11 px or larger. Not tried. Slim cards were a deliberate choice, so ask the owner first.

## Working well
- The top bar and dock already respect both sides: with insets they sit at exactly x 59-873, and all dock controls end at y 404, above the 21 px home bar strip.
- Pause and end cards are 600 px wide and centred (x 166-766), so the island never touches them. The end card fits fully (y 34-383).
- The field fills the full 932 px width with no side bars, and the arena art has enough spare width for fix 2.

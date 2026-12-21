# Audit 039: Menu screen layout on phones

## What I looked at
- Images: menu.png, menu-picked.png, size-667x375-menu.png, size-932x430-menu.png.
- code.html: menu CSS 123-167, 214-227, 254-265, 483-520; menu HTML 545-551; `pickCls` / `pickDiff` 2850; `menu()` 2867-2882.
- One script (KIT\tmp\audit-039.js) at 844x390, 740x360 and 667x375: measured every menu box, then tried the fixes for problems 2, 3, 4 and 5 as injected CSS. Results: KIT\tmp\a039-*-now.png and a039-*-fix.png.
- Not tested: a real notch. The headless browser reports no safe area, so problem 1 comes from the code and arithmetic.

## Problems, worst first
1. **[high] The notch can cover the Ants card.** The page asks for the full screen (`viewport-fit=cover`, line 4), but `.overlay` has a flat 8px padding on phones (line 159) and no safe-area rule. The panel starts at x=8 and the Ants card at x=24. A 47px iPhone notch inset would cover the first 23px of that card, plus most of the title's first letter and the "Bot" label. The panel's shadow also ends exactly on the right screen edge (836 + 8 = 844).
   Fix: in the `max-height:520px` block at line 159, set `.overlay{padding:8px max(16px,env(safe-area-inset-right,0px)) 8px max(8px,env(safe-area-inset-left,0px))}`. With 47px on both sides the panel is 750px wide. The 740x360 phone's 724px panel already fits all 8 cards and the bottom row. This also protects the deck, pause and end screens. Check it on a real notched phone.
2. **[high] On a 667x375 phone the bottom row breaks and names split mid-word.** Players see "Butterfl / y" and "Scorpio / n", and Hard drops alone under Easy. The bottom row grows from 38px to 78px high. Causes: `overflow-wrap:anywhere` on `.pick` (line 133), 13px names in 72px cards, and `#diffs` keeping `.row`'s wrapping.
   Fix: add `@media (max-height:520px) and (max-width:700px){#menu .pick b{font-size:11px;overflow-wrap:normal}#menu .foot button{padding:9px 10px}}` and, for all short screens, `#menu .foot #diffs{flex-wrap:nowrap;gap:6px}`. Tried together with problem 4's move: one 38px row, all names whole.
3. **[medium] About 30% of the height is empty while the knights are tiny.** At 844x390 the panel is 266-276px high, leaving about 115-125px of blank paper. The picture box is only 71px high (`height:64px`, line 264). The approved art is the best thing on this screen and it is thumbnail size.
   Fix: on `max-height:520px` set `#menu{--ah:clamp(64px,calc(100vh - 286px),92px)}`, `#menu .pick .art{height:var(--ah)}` and `#menu .pick{padding-top:calc(.24*var(--ah) + 2px)}`. I tried a 104px cap: the panel fits at 341px, but more wing and weapon tips are cropped at the sides, so 92px is the safer cap. Only menu pictures change, not battle knights.
4. **[medium] "Sound on" looks like a fourth bot level.** It sits 9px after Hard, in the same black style and size, while Easy, Normal and Hard are 9-10px apart. So the row reads "Easy, Normal, Hard, Sound on".
   Fix: move `<button id="sndMenu">` from `.foot` (line 549) into `<header class="mh">` (line 546). On short screens add `#menu .mh{justify-content:space-between;align-items:center;flex-wrap:nowrap}`. The handler uses the id, so no script change is needed. On upright phones, change `#deckBtn` in line 509 from `grid-column:2/4` to `1/4` to fill the gap.
5. **[medium] The line that explains your pick is the weakest thing on screen, and the panel jumps when you pick.** Strength and weakness are 13px text under a 30px title. The hint is 33px high and the summary 23px, so the centred panel moves 5px down on the first tap at all three sizes. "Meet the knights" is a 23px high target.
   Fix: on short screens set `#menu .sum{display:grid;grid-template-columns:1fr auto;gap:2px 14px;min-height:44px;font-size:15px}`, `#menu .sum .pro,#menu .sum .con{grid-column:1}` and `#menu .sum button{grid-column:2;grid-row:1/3;min-height:40px}`. Tried: no jump, and the longest line (Ants) fits at 667px.
6. **[medium] Every visit opens with the main button dead.** `pickCls` starts as `null` (line 2850) although the bot level beside it is saved. Returning players see a faded Start and My deck and must find their colony again.
   Fix: save it in the card's `onclick` in `menu()` with `localStorage.setItem("anthold-cls",k)` inside try/catch. Read it on line 2850, accepting it only if `CLASSES[d]` exists. Leave first-time players on "Tap a colony to pick it."
7. **[low] Bottom row buttons are short for thumbs.** Easy, Normal, Hard, Sound and My deck are 34px high and Start is 38px; 44px is the usual minimum.
   Fix: on short screens set `#menu .foot button{min-height:44px}`. By arithmetic this adds 6px to the row and still fits at 360px high with the fixes above (304px panel becomes about 310px).

## Working well
- All 8 colonies are visible at once with no scrolling at every landscape size measured. Keep the single row.
- Start the match is clearly the main action: largest, red, bottom right by the thumb.
- The picked card is obvious: pink fill, red border and a class-colour frame.

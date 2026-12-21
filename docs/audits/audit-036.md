# Audit 036: Desktop 1366x768 layout (field size, dock, menu, hover states)

## What I looked at
- Images: shots/size-1366x768-menu.png and -battle.png, plus my own 1366x768 captures of menu hover, dossier, deck, battle, card hover, placing and pause.
- code.html: CSS 9-552 (mainly 215-227, 319, 374-450), dock, hand, deck, menu and dossier 2762-2900, input 3490-3551, resize 3716.
- Three headless runs at 1366x768 with real mouse and keyboard events, measuring boxes, fonts and states.

## Problems, worst first

1. **[high] Desktop cards are mostly blank and hide the information needed to choose.**
   - Player sees: a 333x103 px card with a name, a 62 px portrait and one word ("WALKER", "DISASTER"). The right half is empty. Health, damage, reach and ability appear only in a slow browser tooltip.
   - Evidence: `.cchips` and `.cdesc` both measure `display:none`. Line 319 hides them with `!important` at every screen size, which defeats the desktop card styles at 374-388.
   - Fix: on line 319, wrap these rules in `@media (max-height:520px),(max-width:700px){...}`: `#dock #units .hc .cchips,#dock #units .hc .cdesc{display:none!important}` and `#dock #units .hc:not(.merge) .crole{grid-row:2/4;align-self:center;font-size:15px!important}`. Both must move: when I only un-hid the stats, the role word printed on top of them. In that test the dock grew just 1.2 px (top 638 to 636.8), so the field does not shrink. Phone cards stay slim.

2. **[high] One click on the tiny Quit button throws the match away.**
   - Player sees: Quit sits directly under Pause; a slip ends the round with no question and no way back.
   - Evidence: Pause and Quit are 84x21 px with a 3 px gap (y 715 and 739). `$("quitBtn").onclick=menu` (line 3551) and `menu()` sets `M=null`. My single click went straight to the menu.
   - Fix: at desktop size add `#dock .acts #quitBtn{display:none}` to the block at line 393, as the upright layout does. The Pause screen already has "Quit match". This also frees room for problem 5.

3. **[medium] The class page can show one colony while Start launches another.**
   - Player sees: pick Butterflies, open "Meet the knights", click next to Fly Knights, then press the big red "Start the match": the round starts as Butterflies.
   - Evidence: in the run, the title was "Fly Knights", `pickCls` was "butterflies", the strengths line below still described Butterflies, and Start was visible and enabled at 894,673 (255x40 px). Line 510 hides this footer only on upright layouts.
   - Fix: move the line 510 rule `#menu .page:has(#clsInfo:not([hidden])) .foot, ... #clsSum{display:none!important}` out of its media block so it applies everywhere. The page already has "Choose" and "Choose and start".

4. **[medium] The keyboard can pause the game but not resume it.**
   - Player sees: P pauses; pressing P again, or Escape, does nothing. They must use the Resume button.
   - Evidence: state stayed "pause" after P, P, Escape. The keydown handler (line 3542) begins with `if(state!=="play")return;`.
   - Fix: before that line add `if(state==="pause"){if(!e.repeat&&(e.key==="Escape"||e.key.toLowerCase()==="p"))$("resume").click();return;}`. Change the help text to "P pause / resume".

5. **[medium] Dock controls and Merge are phone-tiny on a desktop with room to spare.**
   - Player sees: hard-to-read 10 px labels and a small gold Merge pill inside a wide empty card.
   - Evidence: Sound, Pause and Quit are 21 px high with 10 px text; Auto text is 10 px; Merge is 88x19 px with its price at 9.2 px. Missing Merge picks the single card instead.
   - Fix (line 393 block): `#dock .acts button{font-size:12px;min-height:32px}`, `#dock #autoBtn{font-size:12px}`, and set the third dock column from 84px to 96px. Add `#dock #units .hc .cmerge{font-size:13px;padding:6px 12px}#dock #units .hc .cmerge small{font-size:12px}` in a `(min-width:701px) and (min-height:521px)` block placed after line 421. Two 32 px buttons fit the current 69 px column once Quit is hidden.

6. **[medium] The card hover lift does not work on newly dealt cards.**
   - Player sees: some cards rise under the mouse, others only change shadow, so the hand feels inconsistent. The press-in movement is blocked too.
   - Evidence: hovering a dealt card gave no movement (matrix 0,0); the same card after a redraw moved up 3 px. The finished `dealIn` animation (lines 428-429) uses fill `both`, so its final `transform:none` keeps overriding the hover rule at 410.
   - Fix: on line 428 change `both` to `backwards`.

7. **[low] The deck screen footer is unstyled and slot names are unreadable.**
   - Player sees: Back, Default deck and To battle jammed together at the left, with the other two thirds of the footer empty; 8 px names under the deck slots.
   - Evidence: `.deckpg .cf` is `display:block`; Back ends at x 230.6 and Default deck starts at 230.6; To battle ends at 501 on a page that runs to 1213. Slot names measure 8 px in 56 px slots.
   - Fix: line 53, add `display:flex;align-items:center;gap:10px` to `.deckpg .cf` and add `.deckpg .cf .sp1{flex:1}`. At desktop size, set `.deckpg #dkDeck .slot{width:68px}` and `.deckpg .slot b{font-size:11px}`; the deck row may wrap onto its own line, which the header already allows.

## Working well
- Field size is right: it fills all 1366 px, sits in 581 px between score strip and dock, and shows both nests. Keep `VIEW` and `resize()` as they are.
- The menu fits without scrolling (980x651 px), all 8 colonies show at once, the hover tilt and red shadow are clear, and double-clicking a colony starts a match.
- Placing is clear with a mouse: ghost knight, gold landing ring, dimmed enemy side. A click past the line lands safely at the line.

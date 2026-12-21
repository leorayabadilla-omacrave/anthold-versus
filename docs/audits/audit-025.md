# Audit 025: The dock layout on phones

## What I looked at
- Shots: battle-10s, battle-merge-hand, battle-placing (844x390); size-667x375, size-740x360 and size-932x430 battle.
- code.html: dock CSS 315-509, renderHand 2767-2783, hud 2832-2850, resize 3716, ResizeObserver 3875.
- Headless runs with touch at 667x375 and 844x390. I set known hands (three different cards, and a pair) and measured every dock box. I then injected a trial of the fixes for problems 1, 3 and 5 at both sizes.

## Problems, worst first

### 1. [critical] On small phones the Merge button is a broken 23 px sliver
- **Player sees:** with a matching pair at 667x375, "MERGE x2" is cut to "ERGE", sits over the portrait and runs off the card. The merge price cannot be read. At 740x360 it still spills out of its button.
- **Evidence:** each card is 109 px wide. The merge layout reserves a fixed 58 px portrait column (line 478), so the button is 23x64 while its title needs 63 px and its bonus line 77 px (scrollWidth 48 against 19 available). See size-667x375-battle.png and size-740x360-battle.png.
- **Fix:** add after line 479:
  `@media (max-width:760px) and (max-height:520px){#dock #units .hc.merge{grid-template-columns:minmax(0,1fr);grid-template-areas:"name" "merge" "send";grid-template-rows:auto 1fr auto}#dock #units .hc.merge .cart,#dock #units .hc.merge .cbonus{display:none!important}#dock #units .hc .cmerge{min-height:36px;padding:2px}}`
- **Trial at 667x375, together with the widths in problem 3:** the button became 106x44, with "MERGE x2 / 8 food" and "SEND 1 - 5" both fully readable. The trial used `!important` on the grid rules.

### 2. [high] Getting or losing a pair makes the dock, and the battlefield, jump 22 px
- **Player sees:** the whole field, nests included, slides up when a pair is dealt and drops back when it is played. The cards and buttons move under the thumb too.
- **Evidence:** dock height is 95 px with three different cards and 117 px with a pair, at both sizes measured. The ResizeObserver (line 3875) calls resize(), which refits the field. Compare the nests in battle-10s.png and battle-merge-hand.png.
- **Fix:** give every hand card the pair's height. In a `@media (max-height:520px)` block set `#dock #units .hc{box-sizing:border-box;height:100px}`. The dock then stays at 117 px. Cost: the field keeps the size it already has whenever a pair is held. Not trialled at exactly 100 px; check that --dockH is equal for both hands, and that the stacked pair from problem 1 (107 px in the trial) fits, trimming its button by 7 px.

### 3. [high] Food, Next and the right-hand column take space the cards need
- **Player sees:** on a small phone names and types are cut: "EMPEROR SCO...", "W...", "DIS...". Walker, flyer and ranged cannot be told apart by word.
- **Evidence at 667x375:** the type label gets 37 px and needs 57 to 62. The food box is 96 px wide for a number and "+0.6/s" (22 px of text). Next is 60 px although line 342 asks for 44, because padding and border are added outside the width. Three cards share 337 of 667 px.
- **Fix:** in the phone block: `#dock{grid-template-columns:68px minmax(0,1fr) 76px}` and `#dock #units .card.next{box-sizing:border-box;width:44px;padding:3px}` with `#dock #units .card.next img{max-width:100%}`. Also set the type label to 13px below 760 px wide (line 319 forces 15px with !important).
- **Trial:** cards grew from 109 to 126 px at 667 and from 168 to 185 px at 844, and "EMPEROR SCORPION" fits whole. At 15px the type label is still 8 px short (54 of 62), hence the 13px. The 13px size is calculated, not trialled.

### 4. [medium] Plain cards are mostly empty paper around a tiny knight
- **Player sees:** a 46x42 portrait in the corner, one word beside it, then blank card. It is worst beside a pair, when the plain card stretches to 100 px tall and its lower third is empty.
- **Evidence:** at 844x390 the card is 168x100, while the portrait covers 46x42 (about 11% of it) and the word is one 17 px line. See the Ladybug card in battle-merge-hand.png.
- **Fix:** with the 100 px card from problem 2, on phones set `#dock #units .hc:not(.merge){grid-template-columns:60px minmax(0,1fr)}` and `#dock #units .hc:not(.merge) .cart{width:60px;height:62px}`. Below 760 px wide use 46px instead of 60px so the type label keeps its room. This enlarges card art only, not knights on the field. Not trialled.

### 5. [low] Pause does not line up with Auto
- **Player sees:** a full-width Auto button above a narrow Pause button, with a hole at the right end of the dock.
- **Evidence:** Auto is 84 px wide and Pause 51 px at both sizes. The `.acts` grid still has three columns (line 343), for Sound and Quit, which are hidden on phones (line 166).
- **Fix:** in the phone block `#dock .acts{grid-template-columns:1fr}`. In the trial both buttons were 76 px wide with matching edges.

## Working well
- The order is sensible: food, three cards, next, refresh, then auto and pause. Pause is far from the cards, so mis-taps are unlikely.
- Food as a filling box with one large number reads at a glance.
- At 844 px and wider the pair card is clear: gold Merge button, small "Send 1" on the other side.

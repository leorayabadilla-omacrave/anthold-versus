# Audit 068: Tap card, then tap field (speed, mistakes, arming, double tap, disabled buttons)

## What I looked at
- code.html lines 287, 319, 442, 793-846 (food, cap, playCard), 2725-2733 (drop marks), 2770-2784 (renderHand), 2844 (hud disabling), 2853-2861 (coach), 3524-3542 (input).
- shots/battle-placing.png, plus my own shots tmp/a068-sheet.png and tmp/a068-poor.png.
- Two headless runs with real touch events at 844x390 (tmp/audit-068.js, tmp/audit-068b.js), Chromium only. The second run also tested the small fixes for problems 1, 2 and 3. No real phone or Safari was available.

## Problems, worst first

1. **[high] Fast two-thumb play loses the drop.**
   Player sees: one thumb taps a card, the other taps the field a moment before the first thumb lifts. Nothing lands; the card is only ringed.
   Evidence: card down, field down 30 ms later, field up, card up gives 0 knights, food still 10, card armed. A card is armed only on finger lift (3536-3537), and the field ignores touches while `drag` is set (3541, `place&&!drag`).
   Fix: first line of the `cv` pointerdown handler (3541), after the state check: `if(drag&&!drag.moved&&SP[M.pl[0].hand[drag.i]]){place={i:drag.i,merge:drag.merge,x:null};drag=null;}`. Tested: the same touches then drop the squad at the finger, and normal drag still works.

2. **[high] A slightly sliding tap is thrown away without a word; disasters cannot be dragged at all.**
   Player sees: a hurried thumb tap that slides 15 px does nothing. Dragging Hailstorm onto the field also does nothing.
   Evidence: slides of 10 and 13 px armed the card; 16, 19 and 20 px gave no arm, no toast, no sound cue of failure. The limit is 14 px (3534) and release over the dock cancels (3538). For a disaster, 3534 sets `drag=null`, so a 16 px slide or a full drag to the field cast nothing.
   Fix: in 3534 remove `else drag=null`. In pointerup (3536), before the other checks: `const near=d.moved&&!overField(e)&&Math.hypot(e.clientX-d.sx,e.clientY-d.sy)<40; if(near)place=null; if(!d.moved||near){armCard(d.i,d.merge);return;} if(!SP[M.pl[0].hand[d.i]]){place=null;if(overField(e))playCard(0,d.i);renderHand();return;}`. The knight part was tested and works; the disaster part was not run.

3. **[high] On a phone an armed card has no cancel, and the natural "undo" spends the food.**
   Player sees: they pick the wrong card and tap it again to unpick it. The squad leaves at once from the nest.
   Evidence: second tap spent 6 food and spawned at x 171-188, while a drop can reach x 472. With the army full, tapping the armed card, the field and the food panel all left it armed. Escape and right click (3542, 3545) are the only direct cancels, and phones have no Escape key. Dragging the card a short way and releasing it on the dock also cancels, but nothing says so.
   Fix: `$("dock").addEventListener("pointerdown",e=>{if(place&&!e.target.closest("button")){place=null;renderHand();}});` (tested) and, while a knight is armed, show "Tap here to cancel" on the food panel. Keep double tap = send from nest, since the game teaches it (3530).

4. **[medium] Merge and Send 1 look exactly the same once armed.**
   Player sees: a red ring round the whole card, whichever half was hit, so a near miss is found only after the food is gone (9 food for one merged squad, or 6 for a plain one).
   Evidence: tmp/a068-sheet.png rows 2 and 3 have the same ring and buttons. Send 1 is only 58x22 px beside the 82x64 px Merge. `renderHand` adds just `armed` (2777); the field ghost needs pointer movement, so a tapping thumb never sees it.
   Fix: in `renderHand` and the 3534 class toggle, also toggle `am` when `place.merge`. CSS: `#dock #units .hc.armed.am .cmerge,#dock #units .hc.armed:not(.am) .csend{background:var(--ember);color:var(--bone)}` and `#dock #units .hc.armed.am .csend,#dock #units .hc.armed:not(.am) .cmerge{opacity:.4}`.

5. **[medium] A card you cannot afford still arms, and says why only after the wasted field tap.**
   Player sees: a greyed card at 0 food gets the full "ready to drop" ring and field strip. The field tap is then refused.
   Evidence: at 0 food all three cards were `disabled`, yet a tap armed card 1 with no toast; only the field tap said "Not enough food: 6 needed" (tmp/a068-poor.png). Merge does the same at 8.5 of 9 food. This rests on Chromium sending pointer events from a disabled button; other browsers may swallow the tap instead (not tested).
   Fix: in `armCard`, after `place=` is set, work out `cost=playCost(0,i,merge)` and, if food is short, `` toast(`Needs ${cost} food: ready in ${Math.ceil((cost-p.food)/elixRate(0))} s`) ``. In `hud` (2844) replace `el.disabled=X` with `el.setAttribute("aria-disabled",X)` so every phone acts alike; change `:disabled` to `[aria-disabled=true]` in the `.hc` rules at 287, 410 and 442.

6. **[medium] Drops during 3-2-1 are ignored silently.**
   Player sees: the card arms and the field lights up in the countdown, but tapping the field does nothing.
   Evidence: with `R.count` about 0.8, the card armed; the field tap gave 0 knights and no toast. `playCard` returns false on `R.count>0` (839) before any message.
   Fix: at the top of `playCard`: `if(R&&R.count>0&&team===0&&!M.pl[0].auto)toast("Wait for Fight!");`. The card stays armed, so one tap after "Fight!" still works.

7. **[low] A tap past the dashed line drops somewhere else without saying so.**
   Player sees: a tap near the enemy nest puts the squad back at the line.
   Evidence: tap at screen x 650 landed at world x 472, on the line at about screen x 278. `deployX` clamps it (825); no toast.
   Fix: keep the clamp, it saves the tap. In the 3541 handler, when `world(e)[0]>dropEdge(0)+60`, show once per session "Knights land on your side of the line".

## Working well
- The basic path is quick: the field drop fires on touch down, not on lift, and needs no hold. Cards are 168x78 px, a safe thumb size.
- The field makes its drop zone clear: dashed line, shaded far side and a bright strip.
- A failed drop keeps the card armed, and a third fast tap only armed the newly dealt knight; it did not spend more food.

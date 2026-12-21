# Audit 080: thumb reach in landscape, two thumbs, left-handed play
## What I looked at
- Images: battle-30s, battle-placing, menu-picked, end-win, size-667x375-battle, size-932x430-battle.
- code.html: phone dock CSS 341-500, playCard and deployX 825-846, hand 2766-2783, coach 2850-2862, input 3508-3541.
- Two headless touch runs, 844x390 and 667x375: every button measured, and one- and two-finger touches sent to the real input handlers with playCard replaced by a recorder. No real phone was tested. "mm" is an estimate: 844 px = about 140 mm (iPhone 14 size).

Dock at 844 wide, left to right (x range): food 8-104, card 1 116-284, card 2 289-457, card 3 462-630, Next 635-695, Refresh 700-744, Auto 752-836, Pause 752-803.

## Problems, worst first
1. **[high] The other thumb breaks a card drag.** While one thumb drags a card, any lift of the other thumb cancels the card or drops it in the wrong place.
   - Evidence: `drag` (2778) stores no finger id, and `pointermove`/`pointerup`/`pointercancel` (3533-3540) accept any finger. Test at 844x390: card 2 dragged to field x=405. Second finger tapped the food box: card cancelled, and the real release did nothing. Second finger moved on the field: the drop spot jumped from 405 to 97, and lifting it played the card at 97.
   - Fix: add `id:e.pointerId` to `drag` at 2778 and start that handler with `if(drag)return;`. In the window move, up and cancel handlers, ignore the event when `drag&&e.pointerId!==drag.id`. Make Refresh do nothing while `drag` is set (2783), or it would swap the card being dragged.

2. **[high] Hold a card with one thumb, tap the field with the other: nothing drops.** This is the natural fast two-thumb play. The card is only picked, and the player must tap the field again.
   - Evidence: the canvas handler (3541) needs `place&&!drag`. Test: finger 1 down on card 2, finger 2 taps the field, finger 1 lifts: 0 cards played.
   - Fix: at the top of the canvas `pointerdown`, if `drag&&!drag.moved` and the card is a knight (`SP[M.pl[0].hand[drag.i]]`), set `place={i:drag.i,merge:drag.merge,x:null}` and `drag=null`, then continue to the existing playCard line. Do this together with fix 1.

3. **[medium] The easiest corner holds a box you cannot press, and the cards sit off-centre.** Food fills the bottom-left 96x105 px. Next, also not a button, sits between card 3 and the right thumb. Card 1's centre is 200 px (33 mm) from the left edge; card 3's is 298 px (49 mm) from the right.
   - Fix: in the last `(max-height:520px)` block add `#dock #units .card.next{order:-1}`. The three cards move 65 px right: card 1 is then 265 px from the left edge and card 3 233 px from the right, so the longer of the two reaches drops by 33 px. No size changes.

4. **[medium] On small phones the Merge button is a sliver.** At 667x375 it is 23 px wide (82 px at 844) and its text is cut to "ERGE". A miss picks the single knight instead.
   - Evidence: measured `.cmerge` 23x64 in a 109 px card; the fixed 58 px portrait column (rule near 478) takes the room. See size-667x375-battle.png.
   - Fix: after that rule add `@media (max-height:520px) and (max-width:760px){#dock #units .hc.merge{grid-template-columns:minmax(0,1fr);grid-template-areas:"name" "merge" "send";grid-template-rows:auto 1fr auto}#dock #units .hc.merge .cart{display:none}#dock #units .hc.merge .cmerge{min-height:44px}}`. Merge becomes about 90 px wide. The knight's name stays.

5. **[medium] Players are told to reach further than they need to.** The hint says "tap your side of the field", and the marked zone ends near x=278, about 566 px (94 mm) from the right edge. A right thumb cannot get there. In fact a tap anywhere on the bare field works: it is pulled back to the front of your zone.
   - Evidence: `deployX` (825) limits x to `dropEdge`; the canvas handler accepts any x. Nothing says so.
   - Fix: change coach line 2 (`t` array in `coach()`) to "Now tap the field to drop your knight", and the toast in `armCard` to "Tap anywhere on the field: your knight lands on your side. Tap the card again to send it from the nest." No rule change.

6. **[medium] Auto sits where the right thumb rests, 8 px from Refresh.** One slip hands your army to the computer, and the setting is remembered for later games (`setAuto`, 1005). Auto is 84x51 at x=752, directly right of the 44 px Refresh button.
   - Fix: in the phone block swap the two rows and widen the gap: `#dock{grid-template-areas:"food units acts" "food units auto"}` and `#dock #autoBtn,#dock .acts{margin-left:8px}`. Limit it to `min-width:701px` so the upright layout is untouched. In `$("autoBtn").onclick`, ask for a second tap within 2 s to turn Auto on (toast "Tap again to let the computer play"); turning it off stays one tap.

7. **[low] No left-handed layout.** A search for left-hand or mirrored dock code finds none. With the left thumb, Refresh is centred 722 px (120 mm) away.
   - Fix: a "Left-handed: off/on" button in the pause card, saved in localStorage, that toggles `body.lefty`. In the landscape phone block: `.lefty #dock{grid-template-columns:auto minmax(0,1fr) 96px;grid-template-areas:"auto units food" "acts units food"}` and `.lefty #dock #units .card.reroll{order:-2}`. Keep card order 1-2-3, and do not mirror the field.

## Working well
- Single-finger play is sound: tap-tap and drag both work, a release over the dock cancels, and the 14 px threshold separates tap from drag.
- Battle buttons on an 844 px phone are big enough: cards 168x100, Refresh 44x100, Auto 84x51, Pause 51x51. All are in the bottom strip, with nothing to press in the top bar.
- With 47 px notch padding on both sides (simulated), all controls stay clear and cards are still 142 px wide.

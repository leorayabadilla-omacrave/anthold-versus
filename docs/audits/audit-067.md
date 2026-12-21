# Audit 067: Drag to deploy (mobile)
## What I looked at
- code.html 838-847 (playCard), 2725-2731 (drop preview), 2769-2788 (hand), 3525-3542 (pointer code), 3551 (pause), 3847-3850.
- shots/battle-placing.png, plus two headless runs at 844x390 with real touch events (KIT/tmp/audit-067.js, audit-067b.js; stills 067-hold.png, 067-dock.png).
- Measured layout: dock starts at y 295, cards 168x78 px, lane centre y 226, drop strip x 88 to 278 (190 px wide).
- Not tested on a real phone. The touches are Chromium's emulated ones.

## Problems, worst first
1. **[high] A second finger steals or kills the drag.** `drag` never stores a pointer id, so every finger drives it (lines 2778, 3533-3539).
   - Holding card 1 at x 220, a second finger slid to x 520 and lifted: the knight was dropped at the second finger's spot while the first was still down, and the food was spent.
   - A second finger tapping the food panel cancelled the drag. A second finger tapping card 2 threw card 1 away and picked card 2.
   - Fix: add `id:e.pointerId` to `drag` in `b.onpointerdown`, and return there if `drag` is already set. In the window `pointermove`, `pointerup` and `pointercancel` handlers, start with `if(drag&&e.pointerId!==drag.id)return;`. Set `drag=null;place=null` in `startRound()` and `pause()` so a lost touch cannot block the next one.
2. **[high] A slightly rolling tap does nothing.** Past 14 px a tap becomes a drag, and letting go over the dock cancels it without a word (3534, 3538).
   - A 15 px slip inside the 168 px wide card gave: no card picked, no knight, no message. A 30 px slip did the same.
   - Fix: remember if the finger ever reached the field: `drag.out=drag.out||overField(e)` in `pointermove`. In `pointerup`: `if(d.moved&&!d.out)place=null; if(!d.out){armCard(d.i,d.merge);return;}`. Going out and back to the dock still cancels. The `place=null` stops the slip counting as a second tap.
3. **[high] Dragging a disaster card does nothing.** Line 3534 sets `drag=null` for any card that is not a knight.
   - Hailstorm dragged onto the field with 10 food: no cast, no message, food still 10. Tapping works, so the same three-card hand has two sets of rules.
   - Fix: remove that `else drag=null`. In `pointerup`, after the tap check, add `if(!SP[M.pl[0].hand[d.i]]){if(overField(e))playCard(0,d.i,d.merge);else renderHand();return;}`.
4. **[medium] Tap-to-place fires on touch-down, so you cannot aim or back out.** The canvas `pointerdown` calls `playCard` at once (3541).
   - With a card picked, touching x 700 spent 5 food before the finger lifted. No preview knight ever showed; a finger has no hover.
   - Fix: in that handler replace the `playCard` call with `drag={i:place.i,merge:place.merge,id:e.pointerId,sx:e.clientX,sy:e.clientY,moved:true,out:true};place.x=world(e)[0];place.lane=laneAt(...world(e));return;`. The existing `pointerup` then drops it, or cancels over the dock.
5. **[medium] A refused drop leaves the card live, and the countdown refuses in silence.** `pointerup` ignores the result of `playCard`.
   - Dropped during the countdown: nothing happens, no message, and the card stays picked. Short of food (merge at 8 with 5.1): a message, but the card and its preview stay on the field, so the next touch on the field tries again.
   - Fix: in `pointerup`, `if(!playCard(...)){place=null;renderHand();}`. In `playCard`, when `team===0&&!p.auto&&R.count>0`, `toast("Wait for Fight!")` before returning false.
6. **[medium] Each drop redraws the whole hand, costing a frame.** `renderHand()` took 16 to 17 ms on this PC, a full 60 Hz frame. `icon()` is 4.25 ms of that per knight, because it encodes a new PNG every time (2764).
   - It runs on every pick, cancel and drop, exactly when the player is watching for a response. A phone will be slower (not measured).
   - Fix: keep the result in a `WeakMap` keyed by the canvas `bugSprite(sp,1)` returns: `if(IC.has(s))return IC.get(s);`. A new sprite canvas still makes a new icon.
7. **[low] Nothing says where to let go to cancel.** Over the dock the card only keeps its red outline (067-dock.png), the same look as a picked card. The dark enemy half looks forbidden, yet letting go there spends the food and drops at the 278 px limit.
   - Fix: while `drag.out` is true and `place.x` is null, toggle a class on `#dock` that shows "Let go to cancel" (`#dock.cancel::before`, bold 15px, ember background, above the cards, `pointer-events:none`). Remove it in `pointerup` and `pointercancel`. Keep the clamp.

Fixes 1 to 5 touch the same few lines: do them together. None changes a combat number.

## Working well
- The finger does not hide the spot in practice. Only left-right position matters, so a finger just above the dock (y 270 to 290) leaves the preview knight clear above it, and the preview shows the real, limited landing spot.
- The browser never takes over the drag: `touch-action:none` on cards and canvas, and no card is rebuilt under the finger (2770).
- Coach line and toasts have `pointer-events:none`, so they never block a drop.

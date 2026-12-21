# Audit 023: Vertical budget at 844x390

## What I looked at
- Images: battle-start, battle-30s, battle-crowd-133s, battle-merge-hand, battle-placing, arena1, size-740x360-battle.
- Code: CSS 340-410, 448-490; coach() 2853; bake() 2394-2411; draw() 2493; resize() 3715-3722.
- Two headless touch runs at 844x390, measuring the page itself and trying the fixes for problems 1 and 2 (problem 3 only in part).

| Band (normal hand) | y | px | share |
|---|---|---|---|
| Top bar: 4 margin, 35 bar, 6 gap | 0-45 | 45 | 11.5% |
| Field above the feet | 45-226 | 181 | 46% |
| Ground below the feet (nest base, then label) | 226-295 | 69 | 18% |
| Dock | 295-390 | 95 | 24% |

Dock height by case: normal 95, matching pair in hand 117, normal with a 21 px iPhone home-bar inset 116, both together 138 (35% of the screen).

## Problems, worst first
1. **[high] The dock grows 22 px when two cards match, and the whole field jumps.**
   - Player sees: ground, nests and knights shift up mid-fight, then drop back when the pair is gone.
   - Evidence: dock 95 -> 117, cards 78 -> 100, field 250 -> 228, feet y 226 -> 204. The merge card has a 56 px button (line 479) beside an art row plus a SEND row (474-477). A ResizeObserver on the dock (line 3875) calls resize(). `oy` is in the bake key (2492), so the whole arena is also re-baked: 93 ms the first time, 25-27 ms after, on this PC at 2x.
   - Fix: in `@media (max-height:520px)` add `#dock #units .hc.merge{margin-top:-22px}`. The card then pokes up over dead soil. Tested: dock stays 95 and field stays 250 with two merge cards.
2. **[high] The coach tip covers the lane while dead ground below it is empty.**
   - Player sees: "Now tap your side of the field" sits on the strip they are told to tap (battle-placing: tip y 197-233, drop strip about y 195-212).
   - Evidence: line 488 sets the bottom to `--dockH + 40px`. The tip is 37 px tall and the ground under the feet is 69 px.
   - Fix: line 488, change `+ 40px` to `+ 12px`. It then spans about y 246-283, below the feet. I tested +6: it cleared the feet but touched raised merge cards, hence 12.
3. **[medium] 69 px of ground sits under the feet, and the last 32 px only holds the nest labels.**
   - Player sees: a thick band of soil or water, while flyers and crowds stack up close to the top bar (arena1).
   - Evidence: feet are at world y 520, the nest base at 580, the label baseline at 620 (line 2409) and `VIEW.bottom` is 630 (line 3715). Flyers are already squashed to 49% of their height (`VIEW.air` = 0.489).
   - Fix: line 3715 `bottom:630` -> `612`; label offset `NEST.sink+40` -> `NEST.sink+26` in lines 2409 and 2481. This moves 11 px from soil to sky. Tested at 610 without moving the label: feet moved to y 238 and nests stayed whole, but the labels were cropped, so both edits must go together. The new label offset is not tested.
4. **[medium] On iPhones the home-bar inset adds an empty strip under the cards.**
   - Player sees: 26 px of blank paper below the cards. With a matching pair the field also shrinks sideways.
   - Evidence: line 341 uses `5px + env(safe-area-inset-bottom)`. Simulated with a 21 px inset: dock 116. With a pair: dock 138, field 207, and scale drops 0.630 -> 0.591 (6% smaller knights and nests).
   - Fix: line 341 bottom padding -> `max(5px, calc(env(safe-area-inset-bottom,0px) - 8px))`. That is 13 px instead of 26. Check on a real iPhone. Fix 1 removes the shrink.
5. **[low] A third of each normal card is blank.**
   - Player sees: one role line, then empty paper beside the picture.
   - Evidence: in a 78 px card the role text is y 334-351. Below it, about 96x25 px is empty down to y 376.
   - Fix: do not shrink the card (it is a good tap target, and the Auto + Pause column needs 83 px anyway). Use the space: print health and damage under `.crole` at 11 px, as the merge button already does.

## Working well
- The top bar is lean: 45 px for both names, both nest bars, both numbers and the clock.
- With a normal hand the field gets 250 px (64%) and width sets the scale, so the whole lane shows edge to edge.
- Cards at 168x78 px, and Auto and Pause at 40 px tall, are comfortable to tap.

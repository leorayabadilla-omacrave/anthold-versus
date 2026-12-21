# Audit 063: the placement preview (drop zone, ghost knight, drop edge, cancel, valid and invalid spots)

## What I looked at
- shots\battle-placing.png; code.html lines 786, 824-847 (dropEdge, deployX, playCard), 1011-1032 (spawn), 2529 (real knight size), 2725-2730 (the preview), 2772-2779, 2844, 3525-3551 (armCard, drag, tap, cancel), 483-488 (coach line).
- Three headless runs at 844x390, touch, dpr 2, Bees v Ants (KIT\tmp\audit-063.js, -063b.js, -063c.js): real taps and drags, reading `place`, food and spawned knights after each. Two arenas seen (daylight sand, night deck).
- Measured: field scale 0.63; own nest at screen x 63, zone runs x 88 to 278, midfield 422. The zone is 190 px wide, 23% of the screen.

## Problems, worst first

1. **[high] On touch, a picked card cannot be cleanly put back.** Tapping the same card again does not cancel it: it plays it from the nest and spends the food (run: food 10 to 8, Honeybee spawned; line 3529). Tapping the dock gap or the top bar left the card armed. Only Esc and right-click cancel (3542, 3545), plus dragging back to the dock for a drag. A phone player who only taps must play the card or pick another.
   Fix: add one listener beside line 3541: on `pointerdown` over `#dock` or `#top` with no `closest("button")`, if `place&&!drag` then `place=null;renderHand()`. Keep the double-tap send. Add "Tap the bar below to put it back" to the armCard tip (3530).

2. **[high] A tap on a forbidden spot still spends the card, somewhere else.** Tapping at screen x 770, on the enemy nest, dropped a Honeybee at the edge, x 278: 492 px from the finger, no message. The far side is shaded as forbidden, yet it behaves as valid (`deployX` clamps, 825). Dragging there is clearer, since the ghost waits at the edge, but releasing also plays.
   Fix: keep the forgiving clamp up to midfield. Past `WW/2` treat it as "no": in 3538 and 3541, if `world(e)[0]>WW/2`, do not call playCard. A tap shows toast "Too far: drop on your side" and stays armed; a drag release sets `place=null;renderHand()`. In 3535 set `place.x=null` past `WW/2` so the ghost disappears there.

3. **[medium] The ghost looks ready when the drop will be refused.** With 0 food the same yellow strip, yellow ring and 72% ghost appear; the release then says "Not enough food: 2 needed" and leaves the card armed, so the next field tap can play it. A full army does the same. During the 3-2-1 countdown the drop is refused with no message at all (839).
   Fix: in drawOver compute `ok=!(R.count>0)&&M.pl[0].food>=playCost(0,place.i,place.merge)&&!capFull(0,id,place.merge?mergeN(hand,place.i):1)`. When not ok use EMBER for the hot strip and ring, ghost alpha .35, and one word above it ("4 food", "Army full", "Get ready"). In 3538, if a drag's playCard returns false, set `place=null;renderHand()`.

4. **[medium] With taps there is no preview, only an empty strip, and the strip nearly vanishes on dark arenas.** After tapping a card `place.x` is null, so no ghost or ring is drawn, and the field tap plays on finger-down (3541). The idle strip is BONE at .34 (2727). On the night deck its average colour is 155,126,98 against 206,141,67 on the floor beside it: contrast 1.05 to 1. On daylight sand it is about 1.7.
   Fix: raise idle alpha .34 to .55, use "#ffd257", and give the strip outline lineWidth 3 in BONE over INK. While `place.x==null`, draw a faint ghost (alpha .4) at `(R.bases[0].x+40+dropEdge(0))/2`, so the picked knight is seen on the field straight away.

5. **[medium] A second finger can drop the knight early.** `drag` stores no pointer id (2778) and the window pointermove and pointerup listeners (3533-3538) accept any finger. In the run, a second touch lifting ended the first finger's drag and spent 2 food. Two-thumb landscape play makes this likely.
   Fix: store `id:e.pointerId` in `drag`; in the pointermove, pointerup and pointercancel listeners return early when `drag&&e.pointerId!==drag.id`.

6. **[low] The landing spot jumps after a drop when the hand changes shape.** A hand with a Merge card makes the dock 22 px taller (dock top 295 to 273) and the whole field moves up with it (lane y 226 to 204). Drop a Bumblebee, get dealt a pair, and the knight lands about 20 px above where the ghost stood.
   Fix: in the phone block near line 474 give `#dock #units .hc` the merge card's height as a fixed `min-height` (about 100 px, about 22 px more than now; check 667x375), so the dock never changes height. This costs 22 px of field on plain hands, the same as merge hands today.

7. **[low] The ghost does not show squads or merges.** Killer Bee drops 2 knights (x 401 and 409) but previews one. A Merge x2 lands 15% bigger with two stars (2529, 2555) but previews as a plain single.
   Fix: at 2729 use `3.5*(n>1?1+.15*(n-1):1)` with `n=place.merge?mergeN(hand,place.i):1`, and write "x2" or the stars above the ghost in 700 13px.

## Working well
- The ghost is the real knight at real size (both draw at 3.5), and it lands at the previewed x: 395 previewed, 395 spawned.
- The drop edge is exact: the dashed line, the shading and the real limit all come from `dropEdge(0)`.
- Dragging back to the dock or up to the top bar cancels and costs nothing (food stayed 10), and the ghost disappears first.

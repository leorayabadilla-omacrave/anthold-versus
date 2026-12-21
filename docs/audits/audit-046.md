# Audit 046: Affordability states (poor, busy, full, armed, dealt in): distinct and immediate?

Short answer: "ready", "poor" and "armed" are distinct and update every frame. "Full" has no look at all, blocked cards can still be picked as if ready, and "busy" and "dealt in" are weak.

## What I looked at
- code.html: card CSS 273-323, 385-485; `capFull` 793, `playCard` 838-851, `renderHand` 2769-2783, `hud` 2832-2845, `armCard` 3526-3530, pointer input 3533-3541.
- shots/battle-placing.png, battle-crowd-133s.png.
- Three headless runs at 844x390 touch. I forced each state, read computed styles, tapped the cards, and ran three normal matches with Auto on. "Full" was forced by lowering the cap, "busy" by filling the disaster queue. Images are in KIT\tmp\a046 (sheet.png has all states, fix.png has the proposed look).

## Problems, worst first
1. **[high] A card blocked by a full army looks exactly like a playable card.**
   Player sees: red cost gem, black name strip, full-colour knight, 10/10 food. The drop is then refused with a toast. The only hint is a pill above the food panel.
   Evidence: line 289 sets `.hc.full::after{content:none}` and no other rule styles `.full`. Computed styles for ready and full matched: portrait opacity 1, gem rgb(207,61,38), no label. In the beetles v crickets Auto match, 1,231 of 7,410 card samples (17%) were affordable but full; ants and bees had 0. The pill can also say "Army almost full" while a knight does not fit, because it only says "full" at 12 slots (line 2842).
   Fix: in `hud()` (2844) use `const block=busy||full;`, toggle class `busy` from `block`, and set the label to "No room" when `full`. CSS: `#dock #units .hc:is(.poor,.busy) .cart{opacity:.45}` and `#dock #units .hc.busy .ccost em{background:var(--ink)}`. In 2843, show "Army full" if any knight card in hand is full.

2. **[high] Tapping a card you cannot use picks it up as if it were ready, with no message.**
   Player sees: the poor card lifts with the same solid red outline as a ready one. Tapping the field then does nothing but show a toast, and the card stays picked.
   Evidence: with 1 food, touch taps on the art, name, role and blank area of a 5-cost knight all set `place` and showed no toast. `el.disabled` does not stop them, because pointerdown reaches the window listener. A poor disaster does say "Not enough food: 4 needed", so the two card types differ.
   Fix: keep early picking (it is useful), but mark it. CSS: `#dock #units .hc.armed:is(.poor,.busy){outline:3px dashed var(--muted)}`. In `armCard`, before `renderHand()`, toast "Need N food: ready in Xs" when `p.food<playCost(0,i,merge)`, or "Army full: wait for a knight to fall" when `capFull(0,c,merge?mergeN(p.hand,i):1)`.

3. **[medium] "Busy" barely shows, and a tap on it is silent.**
   Player sees: a disaster in full colour with a red gem and tiny "QUEUE FULL" text in the name strip. Tapping it does nothing.
   Evidence: the label is 9px (line 433), portrait opacity stays 1, and the tap gave no toast (`playCard` returns false when `cast` fails, line 845). The label also reserves 72px of the name strip (434). Rare: 0 samples in three matches.
   Fix: move the label into the empty lower half of the card: `#dock #units .hc.busy:not(.merge)::after{top:auto;bottom:9px;right:10px;font-size:13px;color:var(--ember-d)}` and `#dock #units .hc.busy:not(.merge) b{padding-right:8px}`. On a failed cast call `say(el.dataset.busy)` with that card's label. Checked in fix.png: "No room" and "Queue full" both fit and read clearly.

4. **[medium] During 3-2-1, knight cards look ready but drops are refused silently.**
   Player sees: only the disaster card says "Get ready". A knight can be picked, but a tap on the field does nothing.
   Evidence: countdown is 3 s every round (line 917). Test: knight tapped, field tapped, 0 units, no toast, card still picked. `playCard` returns false at line 839 before any message.
   Fix: in `playCard`, when `R.count>0&&team===0&&!p.auto`, toast "Wait for Fight!" before returning false. Keep the pick, so the player can drop at once when the round starts.

5. **[medium] The moment a card becomes affordable has no cue, and the wait time is tiny.**
   Player sees: a small gem changes colour and the portrait un-fades in one frame. "7s" is 9px.
   Evidence: all three cards were poor at once in 93%, 87% and 58% of samples in the three Auto matches (Auto spends quickly, so a person may see less), so this is the change players wait for. Poor and ready name strips differ by only 1.8:1. There is no animation on losing `.poor` (line 2845).
   Fix: `.ccost::after{font-size:13px}` (checked, fits). In `hud()`, if the card had `.poor` and now is affordable and not blocked, run `el.querySelector(".ccost").animate([{transform:"scale(1)"},{transform:"scale(1.35)"},{transform:"scale(1)"}],{duration:220,easing:"ease-out"})`, skipped under reduced motion.

6. **[low] A replacement of the same knight does not deal in.**
   Player sees: the card just played appears not to have been used.
   Evidence: `renderHand` adds `deal` only when `prev[i]!==c` (2777). Test: a bombardier replaced by a bombardier gave deal=false. I did not measure how often decks do this.
   Fix: in `dealHand`, when `p===M.pl[0]`, set `p.fresh=[...slots]`. In `renderHand` use `if(prev[i]!==c||p.fresh?.includes(i))`, then clear `p.fresh` after the loop.

## Working well
- Poor is easy to tell from ready: black gem, faded portrait, seconds to wait and a progress bar. It updates every frame.
- Armed on a ready card is unmistakable: 3px red outline, 6px lift, and a ghost knight on the field.
- Merge has its own dimmed state, so "can send 1, cannot merge yet" is clear.

# Audit 047: The merge control (discoverability, wording, cost, layout, mis-taps)

## What I looked at
- Images: battle-merge-hand.png, plus my own shots of a pair and a triple at 844x390, 667x375 and 1366x768.
- Code: CSS 290-291, 388, 420-423, 447-479; text 580; cost and merge 786, 819-847; army slots 792-793; hand 2769-2783; hud 2844; coach 2853-2859; input 3527-3549.
- Headless runs: measured the button at widths 568, 667, 740, 812, 844, 932 and 1366, tapped the real controls, replayed the coach line, dealt 20,000 opening hands per class, and tried the layout fix as injected CSS.

## Problems, worst first

1. **[high] On phones narrower than about 830 px the Merge button is crushed and unreadable.**
   - Player sees: at 667x375, a thin gold strip reading "ERGE" with the text running under the portrait and off the card.
   - Evidence: button width is 82 px at 844, 71 at 812, 47 at 740 and 23 at 667. "MERGE ×2" needs 63 px and the bonus line 79 px. The 58 px portrait column (line 478) never gives way. Even at 844 the bonus line touches both borders. By arithmetic, a notch inset of 47 px a side (dock padding, line 341) would also cut an 844 phone's button to about 56 px.
   - Fix: stack the pair card on every short screen. Add after line 479: `@media (max-height:520px){#dock #units .hc.merge{grid-template-columns:minmax(0,1fr)!important;grid-template-areas:"name" "merge" "send"!important}#dock #units .hc.merge .cart,#dock #units .hc .cbonus{display:none!important}#dock #units .hc .cmerge{min-height:36px!important;padding:2px 0}#dock #units .hc .cmerge em{font-size:15px}}`. Tried it: button becomes 137x44 at 812, 113x44 at 740, 89x44 at 667, all readable. Dock grows 7 px (117 to 124). At 568 the words just touch the edges; use 13 px there.
   - Cost: the portrait leaves paired cards. The name stays, and the ghost on the field still shows the knight.

2. **[high] After tapping, nothing shows whether you picked Merge or Send 1.**
   - Player sees: the same red outline round the whole card either way. The field ghost is the same too.
   - Evidence: I compared the card's HTML armed both ways: identical. Line 2777 adds only `armed`; ghost code 2728-2729 never reads `place.merge`. Tapping the portrait and then Merge silently changes the choice, so a slip of a few pixels (6 px gap between the halves) spends 5 instead of 8, or the reverse, unnoticed.
   - Fix: line 2777 `b.classList.add("armed",place.merge?"am":"as")`, and toggle the same classes in the drag branch at 3534. CSS: `.hc.am .cmerge,.hc.as .csend{outline:3px solid var(--ember)}` and `.hc.am .csend,.hc.as .cmerge{opacity:.45}` with the `#dock #units` prefix. In drawOver at 2729 draw `★★` above the ghost when `place.merge` (repeat by mergeN). Do not enlarge the ghost.

3. **[high] The one lesson about merging usually never appears.**
   - Player sees: no line explaining the gold button if the first pair arrives after the short tutorial window.
   - Evidence: line 2857 ends the coach as soon as a pair is in hand and 9 seconds have passed. Replay: pair dealt 11 s into the step, hint shown for 0 frames. Pair there from the start, 541 frames (9 s). Only 11% (ants) to 32% (bees) of opening hands on default decks hold a pair. The lesson is then marked done for good (`anthold-met`).
   - Fix: in `coach()`, step 4: record `coach.pair=R.t` when a pair first appears; finish 9 s after that, or at 120 s with no pair. Blank the "Break the enemy nest" line after 9 s. Text: "Two the same! Tap the gold MERGE button for one stronger knight".

4. **[medium] You can pick a merge you cannot pay for, and only learn it on the field.**
   - Player sees: with 6 food, tapping an 8-food Merge lifts the card and invites a drop. The drop then says "Not enough food: 8 needed" and the card stays armed.
   - Evidence: tested; result was `place={merge:true}`, no knight, food still 6. `armCard` (3527) checks no cost. The dimmed button gives no wait time; the seconds counter on the cost badge covers the single price only (2844). At 50% opacity its ink text falls to about 2.6:1 contrast and the bonus line to 2.0:1 (calculated).
   - Fix: in hud 2844 while merge is unaffordable, set the `small` text to `8 food · 4s` (`Math.ceil((mc-p.food)/elixRate(0))`), or `army full` when capFull is the reason. Replace `.cmerge.poor{opacity:.5}` (469) with `opacity:1;background:#e9d49a`. Keep early picking, but show "Merge ready in 4 s" in the armCard toast.

5. **[medium] On a mouse desktop, Merge is a small pill and Send 1 is not mentioned.**
   - Player sees: "Merge ×2 8 food" in a corner of a 333 px card with a large empty area beside it. No sign that the rest of the card sends one, and no visible bonus.
   - Evidence: at 1366x768 the pill is 91x19 px, 5% of the card; its price text is 9.2 px; `.cbonus` and `.csend` are `display:none` (472). The benefit is only in a hover tooltip.
   - Fix: in `@media (min-height:521px) and (pointer:fine)` set `.cmerge{min-height:32px;font-size:14px;padding:4px 12px}`, `.cmerge small{font-size:12px}` and `.cbonus{display:inline!important;margin-left:8px}`.

6. **[low] The merge wording is wrong or incomplete in places.**
   - Evidence: "one stronger knight" (845, 2774, 2776, 2858) is untrue for the 8 squad cards: a Fruit Fly pair gives 4 stronger flies. The pause text (580) says "at half price", but a 5-food pair costs 8, not 5; only the extra copy is half price. It names no button. Emperor scorpions (8 food) can never merge because `mergeN` caps the cost at 10 (822), and nothing says so. A merged knight still fills the slots of every copy (792), also unsaid.
   - Fix: line 580: "Holding two or three of the same card? Press the gold Merge button to play them together: +60% health and damage per extra copy, and each extra copy costs half. It still uses the army room of every copy. 8-food knights cannot merge." In the toast at 845 use `sp.n>1?"one stronger squad":"one stronger knight"`.

## Working well
- Merge is a choice, not automatic, and both options sit on the card with prices. The struck-out full price makes the saving clear.
- Tap, drag and Shift+number all work from the same card, and a cancelled or unaffordable play spends no food.
- At 844 wide with no notch, the button is a good 82x64 px target with 9.6:1 main text.

# Audit 035: Tablet 1024x768 layout (field size, dock, menu)

## What I looked at
- Images: size-1024x768-menu.png, size-1024x768-battle.png, and my own touch-mode shots in KIT\tmp: a035-battle, a035-dossier, a035-deck, a035-merge, a035-fix, a035-pause.
- Code: CSS lines 214-227, 300-312, 393-401, 414, 448-479, 496-520; draw() 2489-2493; resize() 3716-3722; line 3557 (Quit); line 3875 (dock watcher).
- Runs: headless at 1024x768 with touch on; sizes read from the live page. Times are from this PC without a graphics card, so a real tablet will differ. The proposed CSS for problems 1 to 3 was tried in the page; the final values for 1 and 2 differ slightly from what I tried, as noted.

## Problems, worst first
1. **[high] The field jumps 6 px and the game stalls each time a Merge card appears or goes.**
   - Player sees: a hitch and a small vertical jolt when a matching pair enters or leaves the hand.
   - Evidence: the dock is 127.3 px tall normally and 133.3 px with a pair. The dock watcher (line 3875) calls resize(), the ground moves from y 587.2 to 581.2, and because the bake key holds `oy` (line 2492) the whole arena is painted again. That frame took 441-486 ms at dpr 2, against 72-120 ms for the next one.
   - Fix: `@media (pointer:coarse) and (min-width:701px) and (min-height:521px){#dock #units .hc{box-sizing:border-box;min-height:108px!important}}`. I tried 106px: the jump fell to 0.3 px but still caused a repaint, because the pair card is naturally 106.3 px. 108 clears it; check that `baked.key` stays the same.

2. **[high] Quit is a 21 px strip about 2 px under Pause, and it ends the match at once.**
   - Player sees: a thumb aimed at Pause can throw the match away.
   - Evidence: Sound, Pause and Quit are each 84x21 px with 10px text (y 692, 716, 739). Auto is 84x35. Quit calls menu() directly (line 3557); after one tap the state was "menu" and the round was gone, with no question asked. Lines 395-396 set this.
   - Fix: in the same media block add `#dock{grid-template-columns:76px minmax(0,1fr) 112px!important;grid-template-rows:44px auto} #dock .acts #sndBtn,#dock .acts #quitBtn{display:none} #dock .acts #pauseBtn{min-height:56px;font-size:15px} #dock #autoBtn{font-size:13px}`. Tried with a 60px minimum: Auto became 112x44, Pause 112x64, and each card lost only 10 px (219 to 209). Sound and Quit are already on the pause page.

3. **[medium] The deck page buttons are stuck together at the bottom left.**
   - Player sees: Back, Default deck and To battle form one block, with half the bar empty beside them. A slip off Default deck starts the match; a slip onto it replaces a custom deck.
   - Evidence: dkBack ends at x 96 where dkClr starts; dkClr ends at 214 and dkGo starts at 213. Heights are 28, 28 and 34 px. `.cf` is only a flex row under `.council` (line 247), so on `.deckpg` it is `display:block` and the `.sp1` spacer does nothing.
   - Fix, after line 312: `.deckpg .cf{display:flex;align-items:center;gap:12px}.deckpg .cf .sp1{flex:1}.deckpg .cf button{min-height:44px}`. Tried: To battle moves to x 834 and all three are 44 px tall.

4. **[medium] Tablet space goes to sky while the dock text stays tiny.**
   - Player sees: a wide band of empty sky over a dock that is hard to read at arm's length.
   - Evidence: the field is 578 px tall, but width sets the scale (1024/1340 = 0.764), so the lane needs only 267 px (350 x 0.764). Flyers keep full height down to 420 px, so about 158 px is spare. Yet the food rate and "1 food" are 10px and the wait time under the cost is 9px.
   - Fix: raise text in the same media block: `#dock .food small,#dock #units .card small{font-size:13px!important} #dock .food b{font-size:32px} #dock #units .hc b{font-size:15px} #dock #units .hc .ccost::after{font-size:12px}`, and use `min-height:124px` in fix 1 in place of 108. This costs only sky; knights keep their size. Not tried in the page.

5. **[medium] Menu and dossier buttons are below finger size.**
   - Evidence: Easy, Normal, Hard, Sound and My deck are 34 px tall; Start is 40. In the dossier, All classes and the two arrows are 28 px. "Meet the knights" is 23 px, the smallest of all.
   - Fix: `@media (pointer:coarse) and (min-height:521px){#menu .foot button,#menu .sum button,#clsInfo .nav button{min-height:44px}}`. The picked menu page is 643 px of 768, so about 31 px more still fits.

6. **[low] The dossier cuts off the fifth knight and says things twice.**
   - Evidence: the roster is 384 px tall, so the Dung Beetle card loses its bottom edge. Below it, the summary row repeats the strength and weakness already shown on the left.
   - Fix: `#menu .page:has(#clsInfo:not([hidden])) #clsSum{display:none}` (line 510 already does this upright) and raise `#menu #clsInfo` max-height from 64vh to 68vh (line 223) for screens over 520 px tall.

## Working well
- The whole lane and both nests fit at 1024 wide with no scrolling, and the art fills the taller screen with no gaps.
- The colony menu fits one page: eight 226x225 px cards, clear names, large pictures.
- Hand cards are generous drag targets at 219x100 px, and the touch Merge button is 133x64 px.

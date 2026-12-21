# Audit 066: Tap target sizes at 844x390 (every button against 44x44 px)
## What I looked at
- Two headless touch runs at 844x390 (KIT\tmp\audit-066.js, audit-066b.js). Run 1 read every button's box and checked with elementFromPoint how much of it can really be tapped. Run 2 injected trial CSS and measured again.
- Images: menu, deck-cards, battle-30s, and my own merge-hand shot (KIT\tmp\audit-066-play.png). Code: CSS lines 17, 53, 63, 188, 225, 303-313, 343-367, 448-490; JS lines 2769-2900, 3513-3557.
- Sizes are CSS px at 844x390, with no notch padding.

| Screen | Passes 44x44 | Fails |
|---|---|---|
| Battle | cards 168x100, refresh 44x100, Auto 84x51, Pause 51x51 | none (merge split: see 4) |
| Menu | colony cards 94x127 | Easy 57x34, Normal 76x34, Hard 58x34, Sound 89x34, My deck 80x34, Start 237x38, Meet the knights 138x23 |
| Dossier | none | All classes 117x28, Previous 63x28, Next 108x28, Choose 125x40, Choose and start 158x34 |
| Deck | deck slots 56x68, collection cards 123x125 (55 px showing) | Back 58x28, Default deck 118x28, To battle 152x34, 4 tabs 60-83x24, 6 relic slots 42x50 |
| Pause / end | Resume 180x52, Rematch 196x52 | Sound 97x34, Quit match 109x34, Menu 68x34 |

## Problems, worst first
1. **[high] Deck: Back and Default deck are thin and touch each other.** Back is 58x28 (x 30-88) and Default deck is 118x28 starting at x 88: a 0 px gap. Default deck touches To battle too (206 / 205). A slip is costly: Default deck replaces the hand-built deck at once (`dkClr.onclick`), and Back leaves without saving (`dkBack.onclick=()=>menu()`; only To battle calls `saveDeck`). Cause: the footer is only laid out as a row under `.council .cf` (line 247), but this page is `.deckpg`, so its spacer does nothing.
   Fix, in the max-height:520px block: `.deckpg .cf{display:flex;align-items:center;gap:12px;padding:4px 20px 6px}.deckpg .cf .sp1{flex:1}.deckpg .cf button{min-height:44px}`. This also puts To battle on the right, away from Default deck. Min-height was tested; the flex row was not.
2. **[high] Deck tabs are 24 px tall, about half the target.** Cards 60x24, All relics 83x24, Universal 82x24, Beetles 70x24, with 5-6 px between them. Line 304 sets 4px padding. Below them is the card row and above them the relic slots, where one tap removes a relic.
   Fix: grow the touch area only, so no card space is lost: `.cx-tabs button{position:relative}.cx-tabs button::after{content:"";position:absolute;inset:-12px -3px}`. Tested with -12px -5px: all four tabs then passed 44 px, and the layout did not move.
3. **[medium] Menu: the whole bottom row is short, and Meet the knights is 23 px tall.** Difficulty, Sound and My deck are 34 px and Start is 38 px (line 490, 9px padding). Meet the knights is 138x23 (line 225, 5px padding), the only visible way into the dossier on a phone.
   Fix: `#menu .foot button,#menu .sum button{min-height:44px}` in the max-height:520px block. Tested: every menu button passed, and the page still fits (y 49-342 of 390, no scroll).
4. **[medium] A near miss on Merge picks a single knight instead.** Merge is 82x64 at x 192-274, y 312-376. The card runs x 116-284, y 285-385, so the 27 px title above Merge, 10 px on its right and 9 px below all count as "send 1". `renderHand` only tests `e.target.closest(".cmerge")`. The player taps the gold side, a single is armed, and the next field tap drops it.
   Fix in `renderHand`, `b.onpointerdown`: `const mg=b.querySelector(".cmerge"); merge:!!mg&&e.clientX>=mg.getBoundingClientRect().left-4`. The right half (about 96x100) then merges and the left half (about 72x100) sends one. Phone layout only: on desktop first check where Merge sits. No combat numbers change.
5. **[medium] Pause: Quit match is 109x34, 10 px from Sound on, and quits with no question.** In my run one tap ended the match (state "menu", M null). The end screen's Menu is 68x34, 10 px from Rematch.
   Fix: `.page.narrow .row button{min-height:44px}` and `#pQuit{margin-left:24px}` in the same block.
6. **[medium] Dossier: arrows and back are 28 px tall.** All classes 117x28, Previous 63x28 and Next 108x28, with 8 px between Previous and Next, though players tap them repeatedly to browse eight classes. Choose (40 px) and Choose and start (34 px) also fall short.
   Fix: `#clsInfo .nav button,#clsInfo .dr .row button{min-height:44px}`. The nav part was tested and passed; this page already scrolls.
7. **[low] Small leftovers.** Relic slots are 42 px wide (line 313): make `#dkSlots .slot` 44px (tested, fits). Pause passes at 51x51 but sits 3 px under Auto while the 32 px to its right are dead: `#dock .acts{grid-template-columns:1fr}` in the phone block should make it 84 px wide like Auto (not tested).

## Working well
- The battle dock: every button there is at least 44x44 and fully tappable. Keep the 168x100 cards and the full-height refresh.
- Colony cards (94x127) and deck slots (56x68) are easy to hit.
- `touch-action:manipulation` on all buttons (line 17) avoids double-tap zoom.

# Audit 040: Deck and relics screen layout on phones

## What I looked at
- Images: deck-cards.png, deck-relics.png, plus my own headless shots at 667x375, 740x360, 844x340, 844x390 and 932x430.
- code.html 53-93, 120, 232, 302-319, 481-519 (styles), 2763 (toast), 2784-2834 (deckScreen).
- Three headless runs with touch on. The last two also tried a new layout with injected CSS (no repo file changed).

## Problems, worst first

### 1. [critical] No card in the pool can be seen whole when the screen opens
- Player sees: a big header and the coloured tops of six cards. At 667x375 no cards at all, and the tabs are cut in half.
- Evidence: whole cards visible before scrolling = 0 of 13 cards and 0 of 10 relics at all five sizes. At 844x390 the header takes 180 px, the grid starts at y=266 and the footer at y=322, so 56 px of a 125 px card shows. At 667x375 the deck wraps to two rows, the header is 253 px, tabs sit at y=295-319 and the footer covers from y=307.
- Fix, CSS only: two columns, with deck and relics on the left and tabs and pool on the right. Add after line 519:
```css
@media (max-height:520px) and (orientation:landscape){
#draft .page.deckpg{height:calc(100dvh - 16px);max-height:none;overflow:hidden;grid-template-columns:270px minmax(0,1fr);grid-template-rows:auto minmax(0,1fr) auto;gap:6px 14px;padding:8px 14px 0}
.deckpg .cx-head{grid-column:1;grid-row:1/3;flex-direction:column;flex-wrap:nowrap;align-items:stretch;justify-content:flex-start;gap:6px}
.deckpg .cx-title .sig,.deckpg .cx-title .tag{display:none}.deckpg .cx-load{display:block}
.deckpg .slots{display:grid;gap:5px;margin-top:4px}.deckpg #dkDeck{grid-template-columns:repeat(4,1fr)}.deckpg #dkSlots{grid-template-columns:repeat(6,1fr)}.deckpg .slots .slot{width:auto;min-width:0;height:48px}
.deckpg .cx-tabs{grid-column:2;grid-row:1}.deckpg .cx-tabs button{min-height:36px}
.deckpg .cx-grid{grid-column:2;grid-row:2;overflow-y:auto;align-content:start;grid-auto-rows:max-content;padding:4px 4px 8px}
.deckpg .cf{grid-column:1/3;position:static;display:flex;align-items:center;gap:10px;margin:0 -14px;padding:5px 14px}.deckpg .cf .sp1{flex:1}.deckpg .cf button{min-height:44px;margin:0}}
```
- Tried: whole cards before scrolling go from 0 to 4 at 844x390 (plus most of a second row), 3 at 740x360, 2 at 667x375. Relics end at y=277 and the footer starts at 324, 294 and 309. At 340 px tall they overlap by 3 px; use a 44 px slot below 350 px.

### 2. [high] The "deck is full" message is hidden behind the screen
- Player sees: tap a card, nothing happens. A new player starts with a full default deck (8 of 8), so the very first tap on any card does this.
- Evidence: after the tap #toast held "A deck holds 8 cards: take one out first" and was not hidden, yet it is absent from my screenshot. .overlay is z-index 50 (line 319) and #toast has no z-index above it. The same happens to the relic, copy and disaster limit messages.
- Fix: add `#toast{z-index:60}` after line 319.

### 3. [high] Your deck and the tabs scroll away as soon as you reach the cards
- Player sees: to swap one card you scroll up, tap the deck slot, scroll down, then tap the new card. Pool cards only add; only the slots at the top remove.
- Evidence: page content is 709 px in a 362 px window (795 in 347 at 667x375). Scrolled 230 px to reach the cards, the deck row ends at y=-80. Scrolled to the relics, the tabs are at y=-60. The whole .page scrolls (line 232); only .cf is sticky.
- Fix: the layout in problem 1 makes only #dkPool scroll. In `draw()`, keep `$("dkPool").scrollTop` across a card tap and set it to 0 on a tab tap.

### 4. [medium] Footer buttons touch each other and are short
- Player sees: Back, Default deck and To battle jammed together at the left, with the right half of the bar empty. A slip from Back onto Default deck replaces the deck being edited.
- Evidence: Back spans x=30-88 and Default deck starts at x=88: 0 px gap. Both are 28 px tall, To battle 34 px; the tabs are 24 px. The markup has a `.sp1` spacer, but this .cf computes to `display:block`; only `.council .cf` (line 247) is flex.
- Fix: the .cf and tab rules in problem 1 (10 px gap, 44 px buttons, To battle on the far right).

### 5. [medium] Back throws away deck changes without saying so
- Player sees: they edit the deck, tap Back, and the edits are gone. The only other way out is to start a fight.
- Evidence: I removed a card (7 of 8), tapped Back and reopened: 8 of 8, nothing stored. `dkBack` calls menu() only; saveDeck and saveLoadout run only in `dkGo`.
- Fix: `$("dkBack").onclick=()=>{if(deckOk(cls,deck))saveDeck(cls,deck);else toast("Deck not saved: it needs 8 cards");saveLoadout(cls,load);menu();}`.

### 6. [medium] Knights sit in the bottom corner of their round frame, half cut off
- Player sees: mostly empty circles with a small knight in the lower right.
- Evidence: my scrolled 844x390 shot, all five knights. The image is 62x62 inline (deckScreen), but line 481 shrinks the frame to 40 px.
- Fix: `@media (max-height:520px){.tc-art img{width:100%!important;height:100%!important}}`.

### 7. [medium] No allowance for the notch
- Player sees: on a phone with a side notch, the title, labels and Back can sit under it. Not tested on a real phone.
- Evidence: the page uses viewport-fit=cover (line 4). #top and #dock use safe-area insets, but .overlay and .page have none. Content starts at x=30, and a notched iPhone reserves about 47 px in landscape.
- Fix: `#draft{padding-left:max(8px,env(safe-area-inset-left,0px));padding-right:max(8px,env(safe-area-inset-right,0px))}` in the max-height:520px block.

## Working well
- The footer stays on screen at every size, so To battle is always reachable.
- Cards are 114 px wide or more: easy to tap, with a clear count badge or tick.
- Six cards per row at 844 px, so the pool itself is short once you reach it.

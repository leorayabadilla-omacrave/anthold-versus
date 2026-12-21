# Audit 053: Deck building usability (adding, removing, limits, feedback, saving, defaults)

## What I looked at
- Shots: menu-picked, deck-cards, deck-relics.
- code.html 52-84, 301-313, 480-519 (deck styles), 524-556 (page structure), 786, 799-815, 838, 870-877, 916-926, 2762-2763, 2784-2828 (deckScreen), 3520.
- Two headless runs (Beetles) at 844x390, 667x375 and 1280x800: full deck, remove, add, short deck, Back, relic change. I also tried the fixes for problems 1 and 2 on the live page.

## Problems, worst first

### 1. [critical] Every deck message is invisible
- Player sees: tapping a card when the deck is full does nothing. Tapping "To battle" with 7 cards also does nothing. The game looks broken.
- Evidence: the text is set ("A deck holds 8 cards: take one out first", "Your deck needs 8 cards"), but it measures 0x0 px. #toast (line 541) sits inside #hud (line 524), and #hud is hidden (display:none) with no match running (show(), line 2762). All limit messages at lines 2794-2798 and 2827 are lost. Other messages shown on the menu are lost the same way ("The host left the match", line 3709).
- Fix: move `<div id="toast" hidden></div>` out of #hud to after the #pause overlay, and add `#toast{z-index:60}` (overlays are 50). Tested: it then shows at 241x30 px near the top. Add `role="status"`.

### 2. [high] On a phone the cards you choose from are almost off screen
- Player sees: two rows of slots, tabs and a footer, with only a sliver of the cards. Names and stats are hidden. After scrolling down, the deck slots and the "7 of 8" count are gone, so adding gives no sign of what changed in the deck.
- Evidence: at 844x390 the cards start at y 266 and the footer at y 322, so 56 px of a 125 px card shows. At 667x375 the cards start at y 339, below the footer top at 307: no card is visible and the tabs are cut (the 8th slot wraps). Scrolled to the bottom, the deck slots sit at y -265.
- Fix: in draw(), show only the row for the open tab: `$("dkDeck").parentElement.hidden=tab!=="deck";$("dkSlots").parentElement.hidden=tab==="deck";`. Add `.cx-load[hidden]{display:none!important}`. In `@media (max-height:520px)` add `.deckpg .cx-title{display:none}`, `.deckpg .cx-head{position:sticky;top:-16px;z-index:2;background:var(--bone)}` and, for narrow phones, `#dkDeck .slot{width:48px}`. Tested without the sticky part or slot width: cards start at y 154, showing 168 px, a full row with stats. Check the sticky offset against the page padding.

### 3. [high] "Back" silently throws the deck away, and there is no other way to save
- Player sees: builds a deck, taps Back, returns, and the default is there again. To use a custom deck online, they must first start a bot match, because "To battle" is the only save.
- Evidence: I built a valid 8-card deck, pressed Back and reopened: default deck, saved value null. A relic change was lost too. saveDeck and saveLoadout are called only by dkGo (line 2827). Online play reads the saved deck (line 3520).
- Fix: at the top of draw() add `if(deckOk(cls,deck))saveDeck(cls,deck);saveLoadout(cls,load);`. In dkBack, if the deck is not valid, call `toast("Deck not saved: it needs 8 cards. Your last full deck is kept")` before menu(). Needs fix 1 to be seen.

### 4. [medium] Eight disaster cards all say the same thing
- Player sees: "Disaster · hits the whole field" on every disaster. On touch there is no way to learn what Gale does differently from Boulder before giving it a slot. Knights hide their description too.
- Evidence: cardInfo gives one fixed `stats` string for all disasters (line 829); the real text is only in the hover `title` (line 2813). See the scrolled run: seven disasters with identical text.
- Fix: in deckScreen's card template, for disasters print the existing chips instead: `dis?`<span class="cchips">${f.chips}</span>`:f.stats`. disChips already gives damage, duration and nest damage. Add `.tc .cchips{display:flex;flex-wrap:wrap;justify-content:center;gap:2px 6px;font:700 11px var(--body)}`.

### 5. [medium] Small, touching buttons; one tap wipes the deck
- Player sees: "Default deck" is stuck to "Back". A slip replaces the deck with no undo.
- Evidence: Back is x 30-88 and Default deck starts at x 88: 0 px gap, both 28 px high. Tabs are 24 px high. The footer has a spacer (sp1), but the flex rule exists only for .council (line 247), not .deckpg.
- Fix: `.deckpg .cf{display:flex;align-items:center;gap:12px}.deckpg .cf .sp1{flex:1}.deckpg .cf button{min-height:40px}.cx-tabs button{min-height:36px}`. For undo, keep the old deck when dkClr is pressed and turn the button into "Undo" until the next change.

### 6. [low] Slot names are 8 px, and costs and limits are not shown
- Player sees: "BOMBARDIER ..." cut off in tiny text. No food cost on deck slots, no average cost, and no mention of 3 copies per knight or 2 disasters until the tap that fails.
- Evidence: slot name computed at 8 px (line 303). Slot cost is only in the hover title (line 2800). The count shows "8 of 8" only (line 2802). Average cost of the default decks runs from 2.5 (Bees, Flies, Butterflies) to 4.6 (Ants), and players are never told.
- Fix: replace the slot name with `${cardCost(0,c)} food` at 11 px (name goes in aria-label). Set dkDN to `8 of 8 · average 4.3 food`. Change the badge from `×2` to `2/3` (knights) and `1/1` (disasters), with `width:auto;padding:0 5px`.

## Working well
- Defaults are playable: all eight classes get a legal deck of 8, with every knight, cheap second copies and one Hailstorm. A new player never has to open this screen.
- One tap adds, one tap removes, and the scroll position stays put (347 before and after an add).
- A damaged or outdated saved deck falls back safely to the default (deckOk, loadDeck).

# Audit 037: The upright phone (turn-sideways screen, menu, dossier, deck, pause, end)

## What I looked at
- Shots: size-390x844-menu.png, size-390x844-battle.png. My own touch runs at 390x844 and 360x640 of the menu (top, bottom, picked), dossier, deck, relics, turn screen, pause, win card and rematch (KIT\tmp\a037-*.png, a037b-*.png).
- Code: 220-225, 303-313, 486-520 (upright CSS), 572 (#rotate), 2762 (show), 2784-2829 (deck), 2851 (quickStart), 2867-2897 (menu, dossier), 3490-3495 (goLandscape), 3738 (pause on hide), 3855-3876 (frame, resize).
- Emulated touch only. I did not test a real phone or its rotation lock.

## Problems, worst first

1. **[critical] The battle runs unseen behind "Turn your phone sideways".**
   - The player sees only the message while the enemy is already playing.
   - Evidence: I tapped Start upright and waited 12 s with the real loop. Round time went 0 to 11.7 s, food filled 6 to 10 and stuck, and 7 units spawned. In the 360x640 run the player's nest had already lost 28 health. The 3-second countdown is spent there too. Line 493 only covers the screen; frame() (3855) keeps calling update().
   - Fix: add `const TURN=matchMedia("(orientation:portrait) and (pointer:coarse)");`. In frame(), change `if(state==="play"){` to `if(state==="play"&&!(TURN.matches&&M&&!M.online)){`. Online matches must keep running. No combat numbers change.

2. **[high] Start never turns the phone, although the code to do it exists.**
   - Android players must turn the phone themselves, or hunt for the rotation-lock setting.
   - Evidence: goLandscape() (3490) goes full screen and locks landscape, but only draftScreen() (3495) calls it, which is the hidden online path. I counted full-screen requests: 0 after "Start the match", 0 after the deck's "To battle", 1 when I called goLandscape() by hand.
   - Fix: call `goLandscape();` first in quickStart() (2851), after the deck check in dkGo.onclick (2827), and in rAgain.onclick (1539). iPhones may refuse the lock; the turn screen stays as the fallback.

3. **[high] The turn screen is a dead end.**
   - Two lines of text on an empty page: no picture, no button, no way back to the menu, no word about rotation lock. With rotation locked, the only way out is to reload.
   - Evidence: size-390x844-battle.png; #rotate (572) holds 0 buttons and covers Pause and Quit.
   - Fix, line 572: change the small line to "The battle waits for you. Not turning? Switch off rotation lock." Add `<button class="go" id="rotGo">Turn it for me</button><button id="rotMenu">Menu</button>`, both min-height 48px, wired to goLandscape and menu. Hide rotGo when `!document.documentElement.requestFullscreen`. Do fix 1 first, so "waits" is true. For online matches use the old text.

4. **[high] In the deck screen, "To battle" does nothing visible when a card is missing.**
   - Evidence: I took one card out (7 of 8) and tapped To battle. The toast text was set to "Your deck needs 8 cards" but its height was 0, because #toast sits inside #hud, which show() hides when no round exists. All the "take one out first" messages are lost the same way. The code path is the same in landscape.
   - Fix: move `<div id="toast" hidden></div>` out of #hud to just before #rotate, and add `#toast{z-index:60}` so it shows over .overlay (z-index 50).

5. **[medium] The menu shows 4 of 8 colonies, and tapping one explains nothing on screen.**
   - Evidence at 390x844: cards are 250 px tall, the fixed footer covers y 660 to 844, and rows 3 and 4 start at y 616 and 876. The strength/weakness line and "Meet the knights" sit at y 1136, a full scroll away, and are cut to "Armor shrugs... / Slow and...". Line 221 overrides the 120 px art height meant for phones on line 220.
   - Fix, in the upright block (496): `#menu .pick{padding-top:27px}#menu .pick .art{height:104px}` and `#menu #clsSum{position:sticky;bottom:168px;z-index:3;background:var(--bone);flex-wrap:wrap}#menu #clsSum .pro,#menu #clsSum .con{white-space:normal}`. In the short-phone block (520) use `bottom:134px`.

6. **[medium] On a short phone the dossier opens with no Choose button.**
   - Evidence at 360x640: "Chosen" is at y 680 and "Choose and start" at y 728, both below the screen. Their sticky rule only works inside .dr, which starts below the fold.
   - Fix, line 513: add `#clsInfo .dr{display:contents!important}` after the existing .dr rule. I tried it: the buttons moved to y 508 and y 556, on screen from the start.

7. **[low] The upright deck page is off centre, and its small parts are too small.**
   - Evidence at 390x844: the page spans x 16 to 390, so its right border and shadow are cut off. The 8 deck slots use 242 of 346 px. Slot names are 8 px. Card pictures are 62 px in a 42 px disc, so knights hang out at the lower right. Sound, Quit match, Menu and "Choose and start" are 34 px tall.
   - Fix, lines 514-518: `#draft .page{width:100%!important}` (tried: at 360 wide it now has 15 px each side); `#draft #dkDeck,#draft #dkSlots{width:100%}`; `#draft .slot b{font-size:10px;max-width:100%}`; `#draft .tc-art img{width:36px!important;height:36px!important}`; `#pause .row button,#rend .row button,#clsInfo .dr .row button{min-height:44px}`.

## Working well
- The win and pause cards appear over the turn screen, fit 390x844, and read clearly upright. Rematch and Resume are big.
- The menu keeps Bot level, My deck and a 54 px Start button in thumb reach at all times. Deck tabs are 40 px and nothing scrolls sideways.
- The turn message itself is large (34 px and 19 px) and plain.

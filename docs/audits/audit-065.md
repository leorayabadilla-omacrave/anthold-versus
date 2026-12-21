# Audit 065: Accessibility beyond colour (focus, labels, keyboard, disabled reasons, reduced motion)

## What I looked at
- code.html lines 4, 20, 113-116, 171-178, 533-585, 817-857, 1500-1550, 2252, 2494-2585, 2700-2750, 2762-2899, 3490-3560.
- Two headless runs at 844x390 using real key presses. I logged the focused element, the state and the toast after each press, and read the browser's accessibility tree in battle.
- Images: my own shots of menu focus, hand focus and full army; pause.png. No real screen reader was used.

## Problems, worst first

1. **[high] Pressing almost any button with the keyboard throws focus back to the top of the page.**
   Measured: Tab to Butterfly, press Enter, and focus is on BODY; the next Tab is Ant again. The same happened after picking a difficulty, closing the dossier with Esc, opening the deck, removing a deck card, and picking a hand card.
   Cause: `menu()` (2867), deck `draw()` (2803) and `renderHand()` (2769) wipe and rebuild their buttons.
   Fix: give the rebuilt buttons fixed ids (`pk_`+class, `df_`+difficulty, `dkc_`+card, `dks_`+slot; hand cards already have `h_0` to `h_2`). At the top of each function save `const f=document.activeElement.id`; at the end call `if(f&&$(f))$(f).focus({preventScroll:true})`. When the dossier closes, focus `sumDos`. When `deckScreen()` opens, focus `dkBack`.

2. **[high] Pause and the end card do not take focus, and Esc or P will not resume.**
   Measured: after Pause, focus stays on the Pause button behind the panel. Tabbing past "Quit match" lands on the hidden-behind hand cards. Esc and P both left state = "pause". At the end card focus was still on hand card 1, and the next four Tabs were hand 2, hand 3, Refresh and Auto, not Rematch.
   Cause: `show()` (2763) only toggles `hidden`; the key handler (3543) returns unless state is "play".
   Fix: in `show(id)` add `$("hud").inert=!!id;` and focus `{pause:"resume",rend:"rAgain"}[id]` (use `rGo` if Rematch is hidden). Put `role="dialog" aria-modal="true" aria-labelledby` on #pause and #rend. In the key handler, first: `if(state==="pause"&&/^(Escape|p)$/i.test(e.key)){$("resume").click();return;}`.

3. **[medium] The keyboard cannot choose where a knight lands, and focused Enter cannot merge.**
   Measured: press 1, then Right arrow: `place.x` stays null. Pressing 1 again always sends from the nest. Only a pointer sets `place.x` (3534-3536). Enter on a merge card arms "Send 1"; merging needs Shift+number, and the key list is hidden on phone heights (490).
   Fix: in the key handler, while `place` is set, Left/Right do `place.x=deployX(0,(place.x??R.bases[0].x+40)+(right?40:-40))`; Enter with `place.x!=null` calls `preventDefault()` then `playCard(0,place.i,place.merge,place.x,0)`. Pass `e.shiftKey` into the hand card's keyboard `onclick` (2779) as the merge flag. Same drop limits, so no balance change.

4. **[medium] Some refused presses say nothing.**
   Measured at 0 food: R and a click on Refresh both gave no toast. The first tap or key press on an unaffordable card gave no reason; it armed the card, and only the second press said "Not enough food: 6 needed".
   Cause: `refreshHand()` (815) returns false silently, and real `disabled` on the button blocks its click. `armCard()` (3527) never checks cost.
   Fix: for Refresh use `aria-disabled` in `hud()` (2843) instead of `disabled`, and before the return toast "Refresh needs 1 food" or "Refresh ready in N s" (player only, not Auto; move the `:disabled` style at 318 across). In `armCard`, when food is below `playCost(0,i,merge)`, toast "Not enough food: N needed" but still arm it, so planning ahead keeps working.

5. **[medium] Reduced motion has no in-game switch and misses the biggest battle flashes.**
   `calm` (2252) is a constant read once from the phone's system setting; the menu and pause screens offer only sound. With it on, shake and hit flashes stop, but `drawOver()` still draws the special's additive gold flash, 8 flying rays and shockwave (2709-2713), the wide nest waves (2720) and the countdown zoom (2733), with no `calm` check. The tornado's spin (2633) also ignores it.
   Fix: make it `let calm=localStorage["anthold-calm"]?localStorage["anthold-calm"]==="1":matchMedia(...).matches` in a try block, and add a "Less motion" button beside `sndPause` (575). When calm: skip the gold glow and rays, hold the ring at t=.5, skip `R.waves`, use s=1 in the countdown. Pass `calm` at 2581. Set a `calm` class on `<html>` that repeats the existing reduced-motion CSS rules.

6. **[medium] A screen reader misses the messages and the state of the match.**
   The accessibility tree showed the canvas with no name. A merge card reads "FIRE ANT MERGE x2 8 food 10 [heart] 77 [swords] 11". `#toast` (541) is not announced, so "Not enough food" and "Overtime!" are silent. Nest bars are bare numbers. Difficulty buttons show the choice only by a class (2878). Sound changes both its words and its pressed state, so it reads "Sound off, not pressed".
   Fix: `role="status"` on #toast. `role="img" aria-label="Battlefield"` on the canvas. `aria-label` "Your nest health" and "Enemy nest health" with `role="group"` on the two `.side` blocks. `aria-pressed` on difficulty buttons. Remove `aria-pressed` from the three sound buttons (3744; check the muted style at 415). In `renderHand` set `aria-label` to name, role, "N food", and "Shift+Enter merges 2 for M food" once fix 3 is in.

## Working well
- The focus ring is clear: 3 px solid ember, 3 px off the button, seen on every button I tabbed to. Keep line 20.
- The dossier focuses its Back button and supports Esc and arrow keys. Copy that pattern elsewhere.
- Full army shows a clear "ARMY FULL n of 12 slots" pill, and "Tap a colony to pick it" explains the grey Start button.

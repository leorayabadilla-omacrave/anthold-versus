# Audit 051: Main menu flow (colony, difficulty, sound, deck, start)

## What I looked at
- Images: menu, menu-picked, dossier, deck-cards, deck-relics, size-667x375-menu.
- code.html: menu HTML 545-551, match setup 898-925, `show`/`toast` 2762-2763, `deckScreen` 2784-2829, `quickStart`/`coach` 2851-2860, `menu` 2867-2882, `dossier` 2884-2898, sound 3552 and 3724.
- Three touch runs at 844x390 (KIT\tmp\audit-051.js, 051b, 051c): taps, box sizes, deck edits, a reload, and a trial of the fix for problem 1.
- Result: the first fight takes 2 taps (colony, Start), plus a 3 second countdown. That part is good. The trouble is in the deck page and in returning visits.

## Problems, worst first
1. **[high] "To battle" does nothing with an unfinished deck, and never says why.**
   With 7 of 8 cards the player taps the big red button and stays on the same page. The game does write "Your deck needs 8 cards", but `#toast` sits inside `#hud` (line 541), and `show()` (2762) hides `#hud` when no round is running. Measured: right text, 0 visible boxes. All the deck page's other messages (card limits, relic limits) are lost the same way.
   Fix: move `<div id="toast" hidden></div>` out of `#hud` to just before `<canvas id="game">`, and give it `position:fixed;z-index:60;pointer-events:none` (overlays are 50). Tried live: it lays out as a 161x30 px box at the top centre of the deck page.

2. **[high] "Back" on the deck page silently throws away your deck.**
   I took out one card and added one relic (7 of 8, 4 of 6), pressed Back, and opened My deck again: 8 of 8, 3 of 6. Only `dkGo` saves (2828); `dkBack` just calls `menu()` (2827). There is no warning and no Save button.
   Fix: in `dkBack.onclick`, call `saveLoadout(cls,load)`, then `if(deckOk(cls,deck))saveDeck(cls,deck);else toast("Deck not saved: it needs "+KC.deck+" cards")`, then `menu()`. Needs fix 1 for the message to show.

3. **[medium] A returning player starts from nothing every time.**
   After a reload `pickCls` is null and Start and My deck are disabled, although difficulty, sound, Auto, deck and relics are all remembered. Tapping the dead Start gives no response. Line 2850 loads only `anthold-diff`.
   Fix: save `anthold-cls` in `quickStart()` and `dkGo`, and load it at 2850 only if it is a key of `CLASSES`. Returning players then need 1 tap. New players still choose for themselves.

4. **[medium] The class page hides its Choose buttons and leaves browsing and choosing out of step.**
   At 844x390 "Choose Beetles" sits at y 502, and "Choose and start" at y 505, on a 390 px screen: over 110 px below the edge, with no hint to scroll. After browsing to Ants, "All classes" returns to the menu with Beetles still chosen.
   Fix: in `dossier()` move `ciPick` into the `.nav` row, in place of the "Class 2 of 8 · field dossier" tag (hide the tag under 520 px high). Make `.nav` `position:sticky;top:0;z-index:2` with a bone background.

5. **[medium] Phone players cannot learn what Easy, Normal and Hard do.**
   The bot gets 20% less, equal, or 20% more food, but this is only in `b.title` (2878), a mouse hover tip. On touch there are just three words.
   Fix: add a small `<span id="diffNote">` after `#diffs`, filled by `menu()` with "Bot food -20%", "Bot food equal" or "Bot food +20%". Text only; combat numbers stay the same. To make room, shorten the sound button as in problem 6.

6. **[low] "Sound on" reads as a fourth bot level.**
   It starts 8 px after Hard, in the same black 34 px high style (Hard ends at x 270, Sound starts at 278). When sound is on it is black, while the chosen bot level is red, so "on" has two looks in one row.
   Fix: move `#sndMenu` into the `.mh` title row, right aligned, and label it "Sound: on" / "Sound: off" in `setSound()`.

7. **[low] First-match setup is skipped when starting from the deck page.**
   `quickStart()` puts a new player in the calm Meadow (`M.arena=0`, 2851). `dkGo` (2828) lacks that line, so someone who opens My deck first gets a random arena.
   Fix: add `if(!coach.done)M.arena=0;` after `newMatch(cls,pickDiff)` in `dkGo`.

## Working well
- Two taps to the first fight, with a legal 8-card deck and three relics already filled in. Double-tapping a colony also starts at once.
- New players default to Easy, the Meadow and step-by-step hints. Keep all three.
- One tap shows the chosen colony clearly, with its strength and weakness; Start is the largest button on the page.

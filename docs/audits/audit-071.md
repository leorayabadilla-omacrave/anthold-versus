# Audit 071: the turn sideways flow
Short answer: the screen appears and clears reliably, but it is only a cover. The battle runs on underneath, and the game never tries to turn the phone itself.

## What I looked at
- code.html 490-512 (upright rules), 572 (the message), 898-926 (startRound), 1504 (countdown), 2851 (quickStart), 3490-3498 (goLandscape), 3551-3555 (pause, resume), 3738 (tab hidden), 3856-3876 (frame loop, resize); app manifest and build-app.py.
- Run 1, touch phone: menu upright, tap Start upright, turn to 844x390, arm a card, turn back to 390x844 for 20 s, tap, return, pause and lose while upright, then 768x1024.
- Run 2: whole matches played upright with nobody touching the cards (Auto off), then a trial of pausing on turn.
- Headless Chromium, not a real iPhone or Android phone. Real rotation lock was not tested.

## Problems, worst first
1. **[critical] The battle keeps running behind the turn sideways screen.**
   A player who tilts the phone comes back to a damaged nest and wasted food. Over about 20 s of real time upright, the round clock went from 5.2 to 17.3 s, units from 3 to 9, and food sat full at 10. `state` stayed "play" and sound kept running. Left upright, the ants lost the whole match in 73 s (easy), 47 s (normal) and 68 s (hard), one run each. Hiding the tab already pauses (3738); turning the phone does not.
   Fix: next to frame(), add `const upMQ=matchMedia("(orientation:portrait) and (pointer:coarse)"),turned=()=>upMQ.matches&&M&&!M.online;` and in frame() change `if(state==="play")` before the update loop to `if(state==="play"&&!turned())`. This one check also covers starting, Rematch and Resume while upright. No combat numbers change.
2. **[high] Nothing turns the phone for the player any more.**
   goLandscape() (fullscreen plus landscape lock) is called only from draftScreen (3495), which offline play no longer uses. quickStart (2851) goes straight to startRound. I logged both browser calls while tapping Start on a touch phone: zero calls. The installed app has the same code, and its manifest says "orientation": "any".
   Fix: call `goLandscape();` in quickStart after the pickCls check, and at the start of the $("rAgain").onclick handler (1539). Both are taps, so the browser may allow it. Keep the manifest on "any": the menu works upright. iPhone browsers may refuse the lock, so problem 1 is still needed.
3. **[high] The countdown and first seconds are spent on a screen you cannot see.**
   The menu works upright, so many players will press Start upright. The turn screen shows at once, but 0.7 s after the tap the 3-2-1 was already at 2.53. A new player misses "Get ready" and the first coach line.
   Fix: the check in problem 1 holds the countdown at 3 until the phone is sideways. No extra code.
4. **[medium] Coming back is abrupt.**
   The field is live as soon as the phone is sideways, while hands are still moving. Resume (3552) is just as sudden.
   Fix, after problem 1: `upMQ.addEventListener("change",()=>{if(!upMQ.matches&&state==="play"&&M&&!M.online&&R&&!R.over&&R.count<=0)R.count=1.5;});`. This reuses the existing countdown (1504), which already stops everything and draws the number. Not tried in a run; check that a disaster in progress holds too.
5. **[medium] The screen is a dead end if rotation lock is on.**
   It has two lines of text and no button, picture or help (a071 start-up shot: about 90 px of text on an empty 844 px screen). It covers the pause button, so the only way out is to turn the phone or close the page. It does not say what is happening to the match.
   Fix (572): title "Turn your phone sideways"; line "Your battle is paused and will carry on when you turn."; small line "Screen not turning? Switch off rotation lock."; and `<button id="rotQuit">Quit to menu</button>` with min-height 44px and `$("rotQuit").onclick=menu`. Add a simple CSS outline of a phone turning, still under reduced motion.
6. **[medium] An online player is not warned that the match goes on.**
   Online matches cannot pause (3551), so problem 1 must skip them. The screen looks identical there while the rival keeps playing.
   Fix: set the line when a round starts: `M.online ? "Quick! Your rival is still fighting." : "Your battle is paused and will carry on when you turn."`.
7. **[low] Tablets are told to turn their "phone".**
   At 768x1024 with touch the same words appear.
   Fix: "Turn your screen sideways" fits both.

## Working well
- Detection is right: it shows only during a match, only on touch screens held upright, and needs no script. The menu stays usable upright.
- The field refits exactly: scale 0.630 and position -102 before and after the turn, with cards, food and top bar intact.
- The Paused and end cards sit above the turn screen and are readable upright, so a result is never hidden.

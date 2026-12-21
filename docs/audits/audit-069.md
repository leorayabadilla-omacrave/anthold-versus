# Audit 069: touch feedback feel (pressed states, tap sound, haptics, response under 100 ms)
Short answer: every enabled button makes a sound and the field drop is instant. But cards answer late on slow phones, nothing ever vibrates, and refused taps feel the same as accepted ones or do nothing.

## What I looked at
- code.html: button and card CSS (17-25, 95-99, 315-335, 405-452), playCard (838-848), refreshHand (815-818), renderHand, deckScreen, hud and menu (2762-2882), input (3524-3557), sound (3724-3800).
- Three headless runs at 844x390 with real touch events, logging each touch, click, sound and toast, at normal speed and with the CPU slowed 4x to imitate a cheap phone. Card timings were taken with field drawing switched off, so a real phone in battle will be slower. No real phone was tested.
- Pressed looks were judged from the CSS only: headless touch never triggers :active, even on a plain test button.

## Problems, worst first
1. **[high] Cards and deck taps miss the 100 ms target on a slow phone.**
   Evidence: finger up to tap sound on a battle card was 24-32 ms at normal speed, but 112-169 ms at 4x slowdown. renderHand() alone took 97-118 ms there. In the deck screen each add or remove took 262-331 ms. Cause: icon() (line 2764) turns the knight into a PNG again on every redraw, 16-23 ms per picture at 4x, and nothing is kept.
   Fix: remember the result. `const ICON=new WeakMap();` and in icon(), after `s=bugSprite(sp,1)`: return `ICON.get(s)` if present, otherwise store the finished text before returning. Keying by the sprite itself keeps it correct when art loads late, since a new sprite means a new key.
2. **[high] No vibration anywhere.**
   Evidence: a search for "vibrate" in code.html finds nothing, and a counter on navigator.vibrate read 0 after picks, sends, a refresh and pause. Dropping a knight, merging and a nest hit all feel dead in the hand.
   Fix: `const buzz=p=>{try{if(hapticOn&&navigator.vibrate)navigator.vibrate(p)}catch(e){}}`, with hapticOn saved in localStorage and a "Vibration on/off" button in pause. Card pick 8; playCard success for team 0 when not Auto 15, merge [15,40,25]; refused [20,40,20]; own nest rally (line 1082) 60. Do not buzz on ordinary hits. iPhones ignore this in Safari, so sound and looks must still carry the message.
3. **[high] Touching a card is silent until the finger lifts, and a dragged card never makes a pick-up sound.**
   Evidence: the only tap sound hangs on "click" (line 3554). With a 400 ms hold the sound came at 451-480 ms. b.onpointerdown (line 2778) only stores the drag. A drag produces no click, so by the code it is silent until the drop.
   Fix: in b.onpointerdown call `audioInit();sfx("pick");buzz(8);b.classList.add("down")`. Add sfx case "pick": `tone(620,.05,{type:"triangle",to:820,vol:.12})`. Skip `.hc` pointer clicks (e.detail>0) in the line 3554 listener so sending a card no longer plays "hatch" and "ui" together. Remove "down" on pointerup and pointercancel.
4. **[medium] Refused taps say nothing, or sound like success.**
   Evidence: during the countdown, the first tap lifts the card and says "Tap your side of the field", but the next tap on the card only ticks and a tap on the field gives no sound or message (playCard returns false at line 840 while R.count>0). A refresh with no food is a disabled button: touch down and up, no click, no sound, no message. With 0 food a card still ticks and lifts exactly like an affordable one.
   Fix: add `deny(el,msg)`: sfx "no" (`tone(170,.12,{type:"square",to:110,vol:.12,cut:900})`), buzz([20,40,20]), toast(msg) and a 160 ms, 3 px sideways shake (none under reduced motion). Call it when armCard or the canvas pointerdown tries to play with R.count>0 ("Wait for the fight to start"), and from playCard's `say` for team 0. For #hRe use aria-disabled plus a grey class instead of disabled, and on tap deny with "Refresh needs 1 food" or "Refresh is recharging". Let a poor card still lift, but show the wait already on its cost gem.
5. **[medium] The pressed look is too small on cards and missing on Refresh.**
   Evidence: a held card moves 1 px and its shadow goes from 2 px to 1 px (line 442), under a thumb covering a 168x78 px card. Refresh has no pressed look: `.card:active` sets transform none (97), and its 1 px shadow (99) loses to the stronger `#dock #units .card.reroll` rule (335). Also, no touchstart listener exists; older iPhone Safari is known to skip :active without one (not tested here).
   Fix: for `#dock #units .hc.down, #dock #units .hc:not(:disabled):active, #dock #units .card.reroll:not(:disabled):active` use `transform:translateY(3px) scale(.97);filter:brightness(.9);box-shadow:0 0 0 var(--ink);transition-duration:0s`. Place it after line 452. Add `document.addEventListener("touchstart",()=>{},{passive:true})`.
6. **[low] The start button gives no visible sign while the battle is built.**
   Evidence: "Start the match" spent 275 ms inside startRound() at 4x (236 ms of it in renderHand), then another 264 ms in bake(), with nothing changing on screen meanwhile.
   Fix: in $("startMatch").onclick set its text to "Marching…" and disable it, then run quickStart after two requestAnimationFrame calls; menu() must restore the "Start the match" text. Problem 1's fix also shortens this wait.
7. **[low] Turning sound on is silent.**
   Evidence: the tick runs in the capture phase, before setSound(true), and sfx() returns while soundOn is false (3554, 3757). Turning sound off does tick.
   Fix: at the end of setSound add `if(on)sfx("buy")`.

## Working well
- Dropping on the field acts on touch down: the hatch sound followed 2 ms later, with dust and a small shake. Keep it.
- Tap flash, text selection, long-press menu and double-tap zoom are already off (lines 14-17), so taps feel native.
- Holding a card over the field shows the knight and landing spot, which is clear feedback while dragging.

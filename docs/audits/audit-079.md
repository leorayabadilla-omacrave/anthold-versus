# Audit 079: Browser gestures during play
(long press, double-tap zoom, pull to refresh, edge swipe back, text selection, context menus)

## What I looked at
- code.html: 3-17 (viewport, body, canvas, buttons), 319 (cards), 2762-2783 (toast, hand), 3490-3555 (fullscreen, input, pause), 3738-3742 (tab hidden); build-app.py and the manifest.
- Two headless touch runs at 844x390 (kit\tmp\audit-079.js and audit-079b.js): computed gesture rules, element sizes, a 1.2 s hold then drag, two-finger drag, browser back and forward, context menu events.
- Limit: headless Chrome does not show the phone's own long-press menu, zoom or edge swipe. I had no real phone. Points marked "expected" come from the web platform rules and need one check on an Android phone and an iPhone.

## Problems, worst first
1. **[high] One back swipe throws the match away.** The player lands on the previous page. Coming forward again shows the menu, not the battle.
   - Evidence: I went back mid-battle: the page left at once. Forward gave state "menu" and no round. The code has no `popstate`, `pushState` or `beforeunload`. Normal matches also never ask for fullscreen, because `goLandscape()` is only called at 3495.
   - Fix: in `startRound(preview)`, when not a preview and `history.state?.m` is not set, call `history.pushState({m:1},"")` inside try. Add a `popstate` listener: if state is "play", push again and call `pause()`. Online, `pause()` already shows a toast instead. If state is "pause", push again and stay paused; Quit is the way out.

2. **[high] Holding a card can open the phone's picture menu (expected on Android).** A player who presses a card and thinks for half a second can get "Open image / Download image", or lift the picture itself. The drag is then cancelled.
   - Evidence: the hand picture is a plain image with `draggable` true, and it is what the finger hits (53x48 px). Line 3542 blocks the menu on the canvas only. A `contextmenu` event was not blocked on the card, card picture, Next picture, food icon or Pause. The iPhone version is already blocked by `-webkit-touch-callout:none` (14).
   - Fix, two lines: `addEventListener("contextmenu",e=>{if(e.target.tagName!=="INPUT")e.preventDefault();});` and `addEventListener("dragstart",e=>e.preventDefault());`. Keep the canvas listener; it also cancels a picked card.

3. **[high] A second finger ends or places the first finger's card.** A resting thumb is enough.
   - Evidence: with card 1 held at x 250, lifting a second finger over the dock cancelled it. Lifting one over the field played the card at the second finger's spot (field x 554, not 427). `drag` stores no pointer id (2778, 3533-3539).
   - Fix: save `id:e.pointerId` in `drag`, ignore a new card press while `drag` is set, and return early in the three window listeners when `drag&&e.pointerId!==drag.id`. (Also found by audits 063 and 067.)

4. **[medium] An iPhone can zoom the page and get stuck there (expected).** A double tap or pinch on the food panel, Next card or score strip can enlarge the page. The field and cards refuse pinches, so they cannot shrink it back.
   - Evidence: `touch-action` is "auto" on #hud, #dock, .food, .next, the pause panel and the menu, but "none" on the canvas and cards. Only `user-scalable=no` (4) guards the rest, and iPhone Safari ignores it. My pinch test did not zoom in headless Chrome, so confirm on an iPhone.
   - Fix: add `body{touch-action:pan-x pan-y}` and `#hud,#hud *{touch-action:none}`. Panels still scroll. Trade-off: menus can no longer be pinch-zoomed; the phone's accessibility zoom still works.

5. **[medium] Holding a card to read it picks it instead.** Phone players expect a hold to explain the card. Here nothing appears, and letting go arms the card; if it was armed already, it is sent.
   - Evidence: a release without movement always calls `armCard` (3537), with no time check. The full explanation is only in the `title` tooltip (2774), which touch players do not see.
   - Fix: store `t:performance.now()` in `drag`. In `pointerup`, before `armCard`: if the pointer is touch, it did not move and more than 450 ms passed, call `toast($("h_"+d.i).title)` and return. Do problem 2 first. No combat numbers change.

6. **[low] The room code box inherits "no text selection".** Some iPhone versions may then refuse typing, pasting or selecting. This affects online play only.
   - Evidence: #netCode has computed `user-select: none`, inherited from line 14.
   - Fix: `input{-webkit-user-select:text;user-select:text}`.

7. **[low] The pull-to-refresh guard sits on `body` only.** Computed `overscroll-behavior` is "none" on body but "auto" on html. Browsers differ on whether body's value counts for the page. I did not see a refresh happen.
   - Fix: `html{overscroll-behavior:none}`.

## Working well
- Dragging is safe from scrolling: cards and canvas have `touch-action:none`. A 1.2 s hold followed by a drag still played the card (food 10 to 4) in the headless run.
- Text selection, the blue tap flash and the iPhone long-press menu are off for the whole page (14). Buttons use `touch-action:manipulation`, so fast taps on them do not zoom.
- The first card starts 116 px from the left edge, so a normal card drag does not begin in the back-swipe strip.

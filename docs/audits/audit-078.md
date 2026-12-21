# Audit 078: Interruptions (phone call, tab switch, lock screen, resume)

## What I looked at
- code.html: 493 (upright screen), 912-928 (startRound), 1504 (countdown), 1526-1540 (endRound), 2851 (quickStart), 2867 (menu), 3490-3496 (goLandscape), 3539-3554 (input, pause, resume), 3644-3675 and 3707 (online ticks), 3726-3742 (audio, visibilitychange, pagehide), 3856-3874 (frame loop). Also app/sw.js and app/manifest.webmanifest.
- shots/pause.png, plus one touch run with the real frame loop: KIT/tmp/audit-078.js (images a078-upright.png, a078-back.png, a078-resumed.png).
- Hiding the page was simulated (document.hidden plus the event). No real phone was used. Points about real calls and phone settings are marked "not tested on a phone".

## Problems, worst first

1. **[high] The battle keeps running behind "Turn your phone sideways".**
   - Player sees: the phone tips upright (picking up a call, putting it down), the whole field is covered, and the nest can fall unseen.
   - Evidence: `#rotate` (line 493) is only CSS. In the run the cover was up and R.t went from 7.92 to 11.72 with state still "play".
   - Fix: at the end of `resize()` (3717) add `if(state==="play"&&M&&!M.online&&getComputedStyle($("rotate")).display!=="none")pause();`. Turning back shows the Paused screen. No loop: pause() changes state before show() calls resize().

2. **[high] A reload, a closed tab or the Android Back button loses the match without a word.**
   - Player sees: they come back after a call to a blank menu, with no match and not even their colony picked.
   - Evidence: after a reload mid-round state="menu", M=null, pickCls=null; storage held only anthold-sound and anthold-auto. The code has no popstate or beforeunload handler. Phones may drop a 7.4 MB background page (not tested on a phone).
   - Fix, two small parts (do not try to save the whole battle):
     a) In startRound (not preview, not online) store `anthold-live` = {cls, foe, diff, arena, deck, boosts}; remove it in endRound and in the two Quit buttons. At boot, if it exists, set pickCls and pickDiff and show a menu button "Restart interrupted match", built like `$("rAgain").onclick` (1539).
     b) In startRound call `history.pushState({m:1},"")` inside try, once per match. On `popstate` while state is "play" and offline, call pause() and push again.

3. **[medium] Resume drops you straight into the fight, sometimes with a card still armed.**
   - Player sees: tap Resume and the battle moves at once, before the field has been re-read. A stray tap on the field spends a card picked before the call.
   - Evidence: 3552 only does `state="play";show(null)`. 100 ms after Resume, R.t had moved from 12.48 to 12.62, with no countdown. `place` stayed set through hide, return and resume.
   - Fix: in pause() add `place=null;drag=null;aim=null;`. In resume.onclick, after show(null), add `if(R.count<=0)R.count=3;renderHand();`. This reuses the opening 3-2-1: update() returns early at 1504, so clock, food and bot all hold. No combat numbers change.

4. **[medium] Interruptions that leave the page visible do not pause.**
   - Player sees: a call banner, notification shade or control centre takes the screen or the sound, and the round plays on, possibly silent.
   - Evidence: only visibilitychange pauses (3738). After a window blur R.t ran on from 5.23 to 5.90; with audio suspended on a visible page it ran on from 5.90 to 7.42. No blur or AudioContext onstatechange handler exists. Which of these events a given phone sends was not tested.
   - Fix: `addEventListener("blur",()=>{if(matchMedia("(pointer:coarse)").matches&&M&&!M.online)pause();})`, and in audioInit() `AC.onstatechange=()=>{if(AC.state!=="running"&&!document.hidden&&M&&!M.online)pause();}`.
   - Same handler, small extra: on return, battle music leaks about 1 s over the Paused screen (gain .163 at 0.36 s, .033 at 0.96 s). When hiding, also set `MUS.gain.cancelScheduledValues(0);MUS.gain.value=0;musMode="off"`.

5. **[medium] The game does not keep the screen awake.**
   - Player sees: watching with Auto on (a saved setting), nobody touches the glass, so a phone with a short screen timeout can dim and lock mid-round. The game interrupts itself.
   - Evidence: wakeLock appears nowhere in the code; 0 requests in the run. A round lasts 4:00.
   - Fix: `let wl;const awake=on=>{if(on)navigator.wakeLock?.request("screen").then(l=>{wl?.release();wl=l;}).catch(()=>{});else{wl?.release();wl=null;}}`. Call awake(true) in startRound and resume, awake(false) in pause, endRound and menu. For online play also call it when the page becomes visible.

6. **[medium] Online: about 8 seconds away from the host's phone ends the match.**
   - Player sees: the guest watches a frozen field, then "The host's game stopped". The returning host can be told the opponent left.
   - Evidence (code read, not run): snapshots are sent from the frame loop, which stops when hidden; the guest quits at 8000 ms (3663). In netTick() line 3646 tests the 9000 ms limit before 3647 refreshes NET.seen, so a long hide can trip netLost() on the first frame back while the other player is still there.
   - Fix: swap lines 3646 and 3647. In the visible branch (3740) set `NET.seen=performance.now();if(NET.gT)NET.gT=NET.seen;`. On hide, send `NET.rm.presence({away:1})`, clear it with `{away:null}` on return; while the host is away the guest shows "Your opponent stepped away" and waits 30000 ms instead of 8000.

7. **[low] Full screen and the landscape lock are never asked for in a normal match, at start or on return.**
   - Player sees: in a phone browser the phone is free to flip upright whenever it is picked up, which leads to problem 1.
   - Evidence: goLandscape() (3490) is only called from draftScreen (3495), the online path. quickStart (2851) and the deck's battle button (2827) skip it: 0 requestFullscreen calls in the run.
   - Fix: call `goLandscape()` in quickStart, dkGo.onclick and resume.onclick. It already ignores mouse devices and phones that refuse.

## Working well
- Hiding the page pauses the match: R.t stayed at 12.48 through 2.5 s hidden and 2 s back. No catch-up burst, because frame() caps its backlog at 4 steps.
- Sound is suspended while hidden and resumed on return, and every tap retries it through audioInit().
- The Paused screen puts a large Resume button first, and the end card still appears if the round ends just before hiding.

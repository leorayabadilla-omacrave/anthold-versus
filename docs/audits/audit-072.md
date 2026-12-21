# Audit 072: Fullscreen and orientation lock

## What I looked at
- code.html lines 1-6, 492-494, 572, 912-925, 1526-1539, 2762, 2827, 2851, 2896, 3490-3518, 3551-3558, 3608-3615, 3738-3742, 3853-3879.
- app\manifest.webmanifest, build-app.py, app\sw.js, and the git history of the manifest orientation.
- shots\size-390x844-menu.png, plus one touch run (kit\tmp\audit-072.js) at 844x390, then turned to 390x844. Fullscreen and lock were replaced with recorders, so I know when the game asks. I had no real Android phone or iPhone: device behaviour below is from the web platform rules, not from a device test.

## Problems, worst first
1. **[high] Normal matches never go fullscreen or lock sideways.** An Android player keeps the browser bars and can tip out of landscape at any time.
   - Evidence: `goLandscape()` (3490) has one caller, `draftScreen()` (3495). `draftScreen()` is reached only by online play (3614), or by "Next round" (1538), when the round is already past 1. "Start the match" (2851), the deck screen's start (2827) and Rematch (1539) all go straight to `startRound()`. In my run a real "Start the match" recorded 0 fullscreen and 0 lock requests; calling `draftScreen()` recorded both. The app hides online play (line 169), so there the function never runs.
   - Fix: call `if(!preview)goLandscape();` as the first line of `startRound(preview)`. That covers start, double tap, deck start and rematch, all inside the tap. Delete the line 3495 call.

2. **[high] The battle keeps running behind "Turn your phone sideways".** The player loses time and nest health on a fight they cannot see or touch. Starting while upright also burns the 3-2-1 countdown.
   - Evidence: after turning upright, the round clock went from 5.6 s to 11.9 s in about 6 s, and the player's nest fell from 1900 to 1887, with only the turn screen showing. `frame()` (3862) checks only `state==="play"`; auto-pause (3739) covers only a hidden tab.
   - Fix: add `const UPRIGHT=matchMedia("(orientation:portrait) and (pointer:coarse)");`. In `frame()` run the update loop only if `!(UPRIGHT.matches&&!M.online)`, otherwise set `acc=0`. It resumes by itself when turned. Online must keep running. No combat numbers change.

3. **[medium] The installed app no longer opens sideways.** On Android it opens upright, shows the tall menu, then asks for a turn at the start of battle.
   - Evidence: manifest line 7 is `"orientation": "any"`. It was `"landscape"` until commit 1967257 (portrait play). Commit 372831f brought back the landscape layout but left build-app.py alone.
   - Fix: in build-app.py set `"orientation": "landscape"` and rebuild. Already installed copies may take a while to pick it up. iPhone ignores this field, so problems 2 and 4 still matter there.

4. **[medium] The turn screen is a dead end if the phone's rotation lock is on.** iPhones offer no page-controlled orientation lock, so this screen is all those players get.
   - Evidence: line 572 is two sentences, no button and no mention of rotation lock. It covers Pause and Quit (screenshot kit\tmp\a072-up.png).
   - Fix: change the span to "Screen not turning? Switch off rotation lock in your phone's quick settings." Add a "Quit match" button with `onclick=menu` and min-height 44px.

5. **[medium] Leaving fullscreen once loses it for the rest of the match.** An Android back swipe or an app switch can drop fullscreen and its lock; nothing asks again.
   - Evidence: there is no `fullscreenchange` listener, and Resume (3557) only sets the state and hides the panel.
   - Fix: `$("resume").onclick=()=>{goLandscape();state="play";show(null);};`. Resume is a tap, so the browser allows it.

6. **[low] In an installed app the lock depends on an extra fullscreen request.** If that request is refused, the lock is skipped, though the app is already fullscreen. An early return also skips the lock whenever the page is already fullscreen.
   - Evidence: in 3490-3491 the lock sits only in the `.then` of `requestFullscreen`.
   - Fix: in `goLandscape()` make `const lock=()=>screen.orientation?.lock?.("landscape")?.catch(()=>{});`. If `document.fullscreenElement` or `matchMedia("(display-mode:fullscreen),(display-mode:standalone)").matches`, call `lock()` and return; else request fullscreen, then `lock()`.

7. **[low] Online play asks for fullscreen when no one has tapped.** The browser will usually refuse.
   - Evidence: `netMatch()` (3611) runs from a network message, not a tap, then calls `draftScreen()`.
   - Fix: call `goLandscape()` first inside `$("dGo").onclick` (3518), the "Ready" tap. Do this along with fix 1.

Not checked: whether the claude.ai page that hosts the game lets it go fullscreen. If not, the request fails quietly and the turn screen remains the fallback.

## Working well
- `goLandscape()` fails safely: missing or refused requests are caught, and `resize()` runs after. Keep that.
- The turn screen shows only on touch devices held upright with a match on screen, and Pause correctly sits above it.
- The iPhone home-screen tags are present (line 6 and build-app.py), so an installed iPhone copy opens without Safari's bars.

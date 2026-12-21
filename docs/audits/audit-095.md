# Audit 095: Camera shake and screen effects

## What I looked at
- code.html: every place that sets `R.shakeT` (844, 960, 967, 1082, 1162, 1421, 1493, 1522, 2573), draw() 2494-2508, hits and callouts 2697-2722, disasters 2569-2660, pause 3551, frame loop 3857, all `calm` and `prefers-reduced-motion` rules.
- One headless run at 844x390: four full rounds with Auto on for both sides, counting shakes, plus shake offsets logged frame by frame, 5 s of pause, 5 s of end card, and a 120 Hz test.

| Round | Length | Shake starts | Time shaking | Most kicks in 10 s |
|---|---|---|---|---|
| ants v beetles | 98 s | 55 | 6.0% | 10 |
| bees v termites | 84 s | 69 | 7.5% | 13 |
| butterflies v flies | 261 s | 254 | 9.7% | 17 |
| crickets v scorpions | 87 s | 58 | 7.3% | 10 |

## Problems, worst first
1. **[high] Every shake is the same strength and stops dead.** Player sees: a knight landing jolts the field as hard as an earthquake, so it reads as jitter, not weight.
   Evidence: line 2495 uses a fixed 10 x 6 world px range (about +/-3.1 x +/-1.9 screen px on this phone). `shakeT` only sets how long. Logged: a 4-tick deploy reached -4.3 world px; the quake was still at 3.5 on its last frames, then 0.
   Fix, in draw(): `const k=sh?Math.min(1,R.shakeT/24):0`, then multiply both offsets by `k`. Special (9) peaks at 38%, deploy (4) at 17%, quake (46) holds full then fades over 0.4 s. No call site changes.

2. **[high] Both nests go pale and shudder non-stop once the clock runs out.** Player sees: from 4:00 to the end, two rattling, washed-out nests.
   Evidence: line 1524 calls `hurtBase(i,k*DT,"ot")` every tick and line 1076 sets `b.flash=8` each time, so the pale layer (flash above 5) and the shudder (2497) never fade. The 261 s round spent 21 s like this and ended with flash [8,8].
   Fix, in hurtBase(): `if(kind!=="ot"||b.flash<=0&&R.t-(b.otF??-9)>1){b.flash=8;b.otF=R.t;}`. That gives one pulse a second. Looks only; damage is untouched.

3. **[medium] The field keeps moving behind the pause and end cards.** Player sees: the blurred battlefield trembling while they read.
   Evidence: `shakeT` and `flash` only count down in update(), which stops outside play. Paused with shakeT 9, it was still 9 and moving 5 s later. Pausing needs to catch a shake (6-10% of the time), but the losing nest does it after a nest kill: flash was still 7 after 5 s on the win card, in 3 of 4 rounds.
   Fix, in draw(): add `&&state==="play"` to `sh` (2494), to the `nj` test (2497) and to the pale-flash test (2504).

4. **[medium] Small events shake far too often.** Player sees: a twitch every 1 to 2 seconds that carries no news.
   Evidence: knights dropped on the field (line 844, either side, so the enemy's too on Normal and Hard) made 20, 37, 107 and 18 kicks a round; specials made 32, 32, 146 and 40. Specials already have a gold burst, a shockwave and a callout.
   Fix: delete the `R.shakeT=...4` at line 844 (the dust puff stays), and raise the special's gap at line 1162 from `.7` to `2.5` s.

5. **[medium] Reduced motion is only partly obeyed, and there is no switch in the game.** Player sees: with the phone setting on, shake stops, but the tornado still spins and special shockwaves still sweep out. A player who dislikes shake but has not changed a phone setting has no way to stop it.
   Evidence: drawDisasters0 (2583-2660) and the special burst never check `calm`; the pause card has only Resume, Sound and Quit. `calm` (2252) is read once: changing the setting mid-session left it false until reload.
   Fix: make `calm` a `let`, true if the media query matches or `localStorage["anthold-shake"]==="off"`; refresh it on the query's `change` event; add a "Shake on/off" button beside `#sndPause`. When calm, draw the special burst with `t` fixed at .3, and pass `drawDisasters0(calm?0:clock)`. Loose debris would still move.

6. **[low] The shake is random noise per drawn frame, so it depends on the screen.** Player sees: a harsher buzz on 120 Hz phones.
   Evidence: `Math.random()` at 2495; a 36-tick shake gave 64 different offsets at 120 Hz, against at most 36 at 60 Hz.
   Fix, with the `k` from problem 1: `sx=Math.sin(R.shakeT*1.3)*5*k*scale`, `sy=Math.cos(R.shakeT*1.7)*3*k*scale`. That is about 12 and 16 swings a second on every screen.

7. **[low] A smaller event can cut a bigger shake short.** Evidence: 967, 1082, 1421 and 1522 assign `R.shakeT` directly. The quake asks for 46 (2573) and is cut to 36 on the same tick (1421).
   Fix: delete the one at 1421; use `Math.max(R.shakeT,...)` in the other three.

## Working well
- The sky stays still while the ground moves, so shakes are easier on the eyes, and the frame I forced to an extreme offset showed no gap at the edges.
- The shake is small, and specials have no freeze-frame. Keep both.
- `calm` already stops the shake, nest shudder, hit flashes and knight bob, and the red warning area holds steady.

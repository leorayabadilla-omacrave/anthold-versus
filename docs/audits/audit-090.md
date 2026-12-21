# Audit 090: Idle and waiting (queueing, breathing, side-on versus squared, the turn between marching and fighting)

## What I looked at
- code.html 2042-2137 (poseBig, fightSprite, gait, animPose), 1190-1250 (stepUnits, the queue rule), 1549-1552, 2529-2570 (draw), 3836-3850 (tween, spread), 784 (KC.gap 14, KC.rank 3).
- film\rhino-attack.jpg, battle-60s.png, battle-crowd-133s.png.
- Headless runs: two 75-second auto battles (ants v beetles, termites v crickets), every frame logged from the drawn position for walkers on the ground; staged stop and "foe gone, march on" strips for worker, rhino and tworker, one cell every 2 or 6 ticks.
- Not measured: a staged queue (that part of the run crashed), flyers, 120 Hz screens. No fix below was tried in the game.

## Problems, worst first
1. **[high] After a fight, knights skate forward with their feet planted.** The foe falls and the knight glides on in its fighting stance, legs apart, then starts stepping.
   - Evidence: gait line 2112 holds `u.sqr=1` until `goT>.8`. In the staged run the worker slid from x 441 to about 540 with stA 1.00 (about 99 world px, 62 screen px at 844x390); the rhino slid 47, the tworker 60.
   - Fix: in gait(), just before the `if(u.atk||u.alt>4...` line, add `if(!u.atk&&u.goT>.2)u.foughtT=-1e9;`. This also releases the test `n-u.foughtT<1500`, so the feet start about 0.2 s after moving off. Drawing only.
2. **[high] Knights drift sideways while swinging or waiting.** Fighters slide along the ground, often backwards, without a matching step.
   - Evidence: in the two battles 39% and 46% of moving frames had stA above .5 (feet set). 16% and 25% of moving frames went backwards, and only 63 of 1165 and 2 of 2438 of those were blows shoving them. The likely mover is spread() (line 3843), which shifts `u.sx` up to 1.1 px every frame, attack or not.
   - Fix: in spread(), only update the offset between swings: `if(!u.atk)u.sx=(u.sx||0)+...;` and keep `u.x+=u.sx||0`. Drawing only; check crowds still file out.
3. **[medium] A stopping knight freezes with one boot in the air.** It halts mid-step like a paused video, then its feet snap into place.
   - Evidence: `u.idleT>.3` (line 2112) and the stride stops at once. worker-stop strip: 10 identical cells (about 0.3 s), rear boot up at shin height, then stA 0 to .84 in about 0.17 s.
   - Fix: `u.idleT>.3` to `u.idleT>.07`, and the stA rate `dt*11` to `dt*(u.atk?11:8)`, so the foot starts down almost at once and lands softly.
4. **[medium] Waiting knights barely breathe.** A held line looks like cardboard cut-outs.
   - Evidence: once stopped (W=0) the side-on branch of poseBig (2069-2077) has no breath of its own; only `lean:.018*br` and `dy:.018*br` remain. Over 50 idle frames the helmet moved 0.29 screen px up and down on the worker, 0.57 tworker, 1.06 rhino; sideways 0.88, 0.85, 2.47. Walkers stood neither moving nor attacking in 16% to 30% of knight-frames.
   - Fix: in fightSprite raise lean to `.035*br` and dy to `.03*br` when `!at`; in the side-on `g.transform(turnK,0,...)` change the vertical scale to `1+S*.012*Math.sin(f.br)+W*(...)`. Aim for 1.5 to 2 px at the helmet.
5. **[medium] Knights march front-on for 2.5 s after every fight.** The body faces the viewer while the legs walk sideways, then it turns for no visible reason.
   - Evidence: `n-u.foughtT<2500` in gait line 2113. All three staged knights still had vw 1.00 at the end of the 2.3 s strip, 1.5 s after their legs began walking.
   - Fix: covered by the one line in problem 1. A knight that stays put between swings remains squared, as now.
6. **[low] Many halts are only a twitch.** Knights stop and restart within a third of a second.
   - Evidence: 40 of 97 and 41 of 145 stops lasted under 20 frames. Some come from spread(). The queue rule (line 1247) also has no slack: it stops at 3 allies inside KC.gap and goes the instant one leaves.
   - Fix: do problem 2 first and re-count. If twitches remain, set `u.qT=R.t` when queueing and stay queued while `R.t-u.qT<.25`. That second step touches movement rules: needs a balance retest.
7. **[low] With reduced motion on, waiting knights are stuck mid-stride and front-on.**
   - Evidence: animPose line 2131 returns `spr`, the still from animSprite(sp,0,0), whether marching or waiting; that still never uses the side-on painting. Read from code, not run.
   - Fix: `return fightSprite(u,calm?u.id:clock);`. A fixed clock removes breath and wing beat but keeps true steps, set feet and the side-on view.

## Working well
- The turn into a fight is quick: vw moves at rate 14 (about 50 ms to the swap), and a knight was still side-on in under 0.5% of attack frames.
- Marching and waiting share one side-on painting, so a queue does not flip between two drawings.
- Each knight breathes on its own phase (`+u.id`), so a line does not pulse in unison.

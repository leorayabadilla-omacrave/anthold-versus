# Audit 101: The 3-2-1 countdown, the "Fight!" moment and the first ten seconds

Short answer: the 3-2-1 itself is well timed and has a good punch. The trouble is around it: three seconds in which the player can do nothing, a "Fight!" that nothing on the field answers, and a quiet stretch until the first blow.

## What I looked at
- code.html: 786 (KC.wave), 839 (playCard), 917 and 926 (startRound), 1501-1521 (cosmetics, update), 2494 (shake), 2720 (nest waves), 2732-2736 (countdown drawing), 2853-2858 (coach), 3785-3786 (sounds).
- Images: battle-start, battle-10s.
- Run 1 (KIT\tmp\audit-101.js): the real start in real time, then a 21-frame film of 0 to 13 s (101sheetA, B and C.png), then 48 rounds: 8 match-ups, 3 bot levels, Auto on and off.
- Run 2 (audit-101b.js): a new player tapping during the countdown, and a trial of fixes 1 and 2 (101b-sheet.png). The PC draws in software, so its real-time figures are only a guide to a phone.

## Problems, worst first
1. **[high] Your first order is accepted by eye and then thrown away.**
   - Player sees: during "3" a card lifts, the ghost knight stands on the field and the drop zone lights up. They tap the field. Nothing happens and nothing says why. "Fight!" comes and the knight still does not go.
   - Evidence: card and field tapped with 2.0 s left. One second after "Fight!" the player had 0 knights and the bot had 1; the card was still armed. `playCard()` returns false while `R.count>0` (839). Audits 046, 057, 067 and 068 also found the silence and suggest a "Wait for Fight!" message. Keeping the order is better: it turns dead time into the first decision.
   - Fix: at the top of `playCard()`: `if(R&&!R.over&&R.count>0&&team===0&&!M.pl[0].auto&&!M.online&&M.pl[0].hand[i]){R.first=[i,merge,x,lane];toast("Ready! Goes in on Fight");return false;}`. In `update()` line 1504, after `sfx("go")`: `if(R.first){playCard(0,...R.first);R.first=null;}`. A second tap before "Fight!" replaces the first. Tried: the Bullet Ant was on the field 0.17 s into the round, food charged correctly. Online play is left as it is.

2. **[medium] "Fight!" has no effect on the field.**
   - Player sees: the word pops and fades over a still picture. Nests, banners and ground do not react.
   - Evidence: film frames at 0.02 to 0.6 s after zero: only the word changes (plus one small egg at the beetle nest). Line 1504 sets `fightT` and plays a sound, nothing else.
   - Fix: on the same line, beside `sfx("go")`: `R.shakeT=12;for(let i=0;i<2;i++)R.waves.push({x:R.bases[i].x,team:i,t:0});`. This reuses the arc a Last Stand sends out of a nest. Tried: both nests answer the word at once. It moves drawings only; no freeze and no combat change. Skip the waves when `calm` is on.

3. **[medium] The first blow comes about ten seconds after Start.**
   - Player sees: countdown, then an almost empty lane. In ants against beetles with no card played, the field shows one tiny egg until 3.5 s and the free insects only appear at 6 s.
   - Evidence: with both sides played by the computer from the first tick, the median first hit was 6.5 s into the round (3.2 to 9.2, 24 rounds). Add the 3 s countdown. If the player waits, food goes from 6 to the full 10 at 6.7 s and then is wasted.
   - Fix: `KC.wave.first` 6 -> 1 (786), so three insects leave each nest right after "Fight!" and the lane is alive while the player chooses. Both sides get the same, but every later wave also moves 5 s earlier, so this is a combat number and needs a balance retest.

4. **[medium] The bot always moves on the very first tick.**
   - Player sees: an enemy knight or egg is already there while "Fight!" is still on screen, even on Easy. It feels as if the bot started early.
   - Evidence: in all 48 rounds the bot's first knight appeared at 0.02 s, because `botT` starts at 0 (917). No person can match that, since taps before zero are refused.
   - Fix: `botT:0` -> `botT:1.2` in `startRound()`. Auto uses the same timer, so computer-against-computer rounds stay even. It changes the opening slightly: include it in the balance retest.

5. **[medium] "GET READY" disappears on dark arenas.**
   - Player sees: on the creek the words sink into the bridge planks (battle-start.png); the worn "1" also breaks up over the water and rocks.
   - Evidence: near-black text with no outline (2735-2736). Audit 043 measured 1.6:1 there; 3:1 is the minimum for large text.
   - Fix: before each ink fill add a bone outline: `ctx.lineJoin="round";ctx.strokeStyle=BONE;`, `lineWidth=10` for the number and "Fight!", 6 for "GET READY". For the number, stroke before the red shadow copy is filled.

6. **[low] A new player gets the same words twice, and no use for the time.**
   - Player sees: "GET READY" in the middle, a yellow "Get ready..." bubble just under it, and a black "The Meadow: break their nest!" tag above.
   - Evidence: 101b-sheet.png, first picture: three messages stacked in about 200 px while the three cards go unmentioned.
   - Fix: in `coach()` line 2858 drop the countdown case so step 0 always says "Tap a knight card". Ship it with fix 1, so that the tap it asks for counts.

## Working well
- Timing: the numbers changed at 1.10, 1.01 and 1.02 s in the real loop, and the whole start took 3.5 s from the button. Keep three seconds.
- The punch: each number lands about 1.5 times size and settles in 0.3 s, with a beep per number and a higher two-note "go". No freeze is needed.
- Clear roles: both nests, names, health and the opening hand are visible for the whole countdown.

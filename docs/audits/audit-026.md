# Audit 026: Top score bar layout (names, crests, bars, numbers, clock; balance and use of width)

## What I looked at
- Images: battle-60s, battle-overtime, battle-late, size-667x375-battle, size-1366x768-battle.
- code.html: CSS 25-38, 153, 184, 263, 419, 432, 496-497; HTML 525-529; hud() 2832-2839; timers 1474 and 1523.
- Two headless runs measuring every part of the strip at 568x320, 667x375, 844x390, 1366x768 and 1920x1080, all 8 colony names, and the normal, overtime and crumbling clock texts (states set by hand). I also tried the layout fix below at 844x390 with a temporary style.

## Problems, worst first

### 1. [high] In overtime and the crumble, the clock text squeezes the names and one health bar
What a player sees: at the tensest moment "Butterflies" is cut to "Butterfli...", then "Butter...". The bars stop being the same length, so they cannot be compared fairly.
Evidence: Butterflies v Ants. The clock text grows from 40 px to 127 px ("0:55 · overtime") and 205 px ("The nests are crumbling").

| Screen | Normal bars (you / enemy) | Overtime | Crumbling |
|---|---|---|---|
| 844x390 | 131 / 131 | 127 / 131 | 109 / 131 |
| 667x375 | 101 / 104 | 82 / 104 | 65 / 91, names "But..." and "Ant..." |

Cause: hud() line 2838 puts sentences in the auto-width middle column of the grid (line 27).
Fix: in hud(), show only `m:ss`, and `0:00` once R.t>KC.round. Show the state by colour: `$("rnd").classList.toggle("hot",!!R.ot)` with `#rnd.hot{color:var(--ember-d)}` (7.4:1 on the strip). The crumble already has its own announcement, say(-1,...) at line 1523. Add `#score{min-width:64px}` so the middle never moves.

### 2. [medium] The nest bars are thin and use only about a third of the strip
What a player sees: the two things that decide the match are thin lines, with empty paper either side of the clock.
Evidence: at 844x390 each bar is 131x13 px in an 812 px strip (32% for both). At 1366 they are 204 px each (31%), and at 1920 still 204 px (22%), leaving gaps of about 468 px and 552 px around the clock. Line 432 caps them at min(200px,15vw), and line 153 makes them 9 px plus borders.
Fix: after line 497 add:
`@media (min-width:641px) and (orientation:landscape){#top .who{flex:0 0 7.4em}#top .side.r .who{text-align:right}#top .bar{flex:1 1 0;width:auto;min-width:0;height:16px}}`
Then put the numbers inside the bars (problem 3). Tested with a 152 px name column: 190x20 px each at 844x390 (45% longer), both equal, strip still 35 px high, so the field loses nothing. Keep the media limit: the upright rule sets the name font to 0, and an em width would collapse the crest.

### 3. [medium] Nest numbers are small, pale and float away from their bar
What a player sees: the number sits in its own gap beside the clock, the weakest text in the strip.
Evidence: 14 px in muted brown on phones (line 153), against 21 px names and a 16 px clock. At 667x375 "1400" ends 10 px from "3:00", so the two read as one run of digits. Contrast is fine at 5.6:1; size and placement are the trouble.
Fix: lay them over the outer end of each bar. Move each `<b>` inside its `.bar` span (HTML 526 and 528) and use `#top .bar{position:relative}#top .bar b{position:absolute;left:6px;top:0;line-height:16px;color:var(--bone);text-shadow:` a 1 px --ink outline on four sides `}`, `#top .bar.red b{left:auto;right:6px}`. The outline keeps it readable on both filled and empty bar. The ids do not change, so hud() needs no edit.

### 4. [medium] The two halves do not mirror each other
What a player sees: your bar starts at a different place for each colony, so the strip looks lopsided and the eye must find the bar again each match.
Evidence: at 844x390 the name block runs from 78 px (Ants) to 151 px (Butterflies). Butterflies v Ants: your bar starts 173 px in from the strip edge, the enemy's 100 px. Your bar ends 83 px before the clock; the enemy's starts 156 px after it.
Fix: the 7.4em name column in problem 2 cures it. The cost is blank space beside short names, which I judged better than bars that shift.

### 5. [low] The longest name is cut on small phones even in normal play
What a player sees: "Butterfli..." at 667x375 and "Butter..." at 568x320.
Evidence: the name needs about 132 px at 18 px type; it gets 127 px and 106 px. clamp(18px,2.5vw,24px) at line 432 will not go lower.
Fix: 7.4em (133 px) solves 667 px wide. Below 641 px show crests only: `@media (max-width:640px) and (orientation:landscape){#top .who{font-size:0;flex:none}#top .bar{flex:1 1 0;width:auto}}`. The crest and the nest art still identify the colony.

### 6. [low] The clock is smaller than the names on a phone
What a player sees: the colony name, which never changes, outranks the clock, which matters every second.
Evidence: clock 16 px, names 21.1 px at 844x390. On desktop it is 22 against 24.
Fix: `#rnd{font-size:20px}` in the line 153 phone block. Tested: the strip stays 35 px high.

## Working well
- The clock is centred to within a pixel at every landscape size in normal play.
- Bars drain toward the outer edges, mirrored, in blue for you and red for the enemy, matching the team rings on the field.
- The strip is only 34-35 px high on phones, and the class crests are clear at 18x22 px.

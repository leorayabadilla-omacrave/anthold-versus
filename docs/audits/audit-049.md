# Audit 049: Auto and Pause buttons (placement, meaning, state, accidental taps)

## What I looked at
- Images: pause.png, battle-30s.png, plus my own shots of Auto on at 844x390 and 1366x768.
- code.html: 324-416 (dock CSS), 535-537, 573-586, 841, 919, 925, 932, 1004-1008, 1517, 2762, 2854, 2867, 3543-3557, 3738.
- 3 headless runs with real clicks and keys: sizes at 667x375, 740x360, 844x390, 932x430 and 1366x768; Auto on, off and carried over; pause, resume, quit; the online flag set by hand (no real second player).
- Note: the kit shots show "Auto off" while Auto plays. The test kit sets `autoOn` directly without repainting. It is not a game bug.

## Problems, worst first

### 1. [high] On a phone, an online match has no way out and no mute
- Player sees: Pause only answers "An online match can't be paused". Sound and Quit are hidden on phones because they live on the pause screen, which never opens.
- Evidence: line 166 hides `#sndBtn,#quitBtn`; `pause()` line 3551 returns early when `M.online`. With the flag set, the only visible buttons were the 3 cards, Refresh, Auto and Pause. In a full-screen installed app the player must kill it.
- Fix: in `pause()`, when `M.online`, call `show("pause")` but leave `state` as "play", so the battle keeps running. Set the heading to "Match menu: the battle is still running" (give the h1 an id; "Paused" offline). In `$("resume").onclick` use `if(state==="pause")state="play";if(state==="play")show(null);`, so a round that ended meanwhile is not restarted.

### 2. [high] Quit throws the match away in one tap, with no question
- Player sees: a slip while reaching for Sound or Pause lands on the colony menu, and the match is gone.
- Evidence: line 3557 wires `quitBtn` and `pQuit` straight to `menu()`, which sets `R=null;M=null`. One click did it in both places. On the pause screen Quit is 10 px from Sound (both 34 px tall). On desktop, dock Quit is 21 px tall and about 2 px under Pause.
- Fix: one shared handler `askQuit(e)`: the first tap changes the text to "Tap again to quit" for 2.5 s, the second calls `menu()`; restore the label on timeout and in `pause()`. Set `#pause .row button{min-height:44px}` and `#pQuit{margin-left:auto}`. Hide the dock `#quitBtn` on desktop too, as phones already do.

### 3. [medium] Auto stays on for every later match and nothing says so
- Player sees: the next match starts playing itself. A newcomer who tapped it loses the lessons too.
- Evidence: `setAuto` saves to storage and `startRound` line 919 reapplies it. A new match began with Auto on. `coach()` line 2854 hides while `p.auto`: the coach was hidden at step 0. The explanation is only a `title` tooltip (line 535), which touch never shows; the pause help only mentions Auto in the Keys line, and that line is hidden on phones (490).
- Fix: in `setAuto(on)` toast "Auto on: your knights are played for you. Tap again to take over." or "Auto off: you are in command." when `state==="play"`. In `startRound`, if `autoOn&&!preview`, use the first text in place of the arena toast. In `quickStart`, `if(!coach.done){M.arena=0;setAuto(false);}`. Add an "Auto." paragraph to the pause help.

### 4. [medium] With Auto on, your own taps are undone without a word
- Player sees: you pick a card, and before you choose a spot Auto plays something and your pick vanishes. Tapping a card you cannot afford gives no message.
- Evidence: `playCard` sets `place=null` for team 0 even when the bot called it. In 15 test picks held open, the median was cancelled after 5.2 s (easy) and 5.7 s (normal); 1 of 8 and 1 of 7 went within 2 s. Line 841 mutes all messages when `p.auto`: the same unaffordable play said "Not enough food: 6 needed" with Auto off and nothing with Auto on.
- Fix: line 1517, `if(p.bot||p.auto&&!(p.team===0&&(place||drag)))botThink(p.team)`, so Auto waits while you hold a card. Line 841, drop `&&!p.auto`: `botThink` already checks food and army cap before playing. No combat numbers change.

### 5. [medium] The buttons are small, tight and hard to read
- Player sees: 9 px lettering, and a Pause button that does not fill its own column.
- Evidence: at all four phone sizes Auto is 84x40 and Pause 51x40, both 9 px text, 3 px apart, 8 px from Refresh (which costs food). `.acts` keeps 3 grid columns for 2 hidden buttons, wasting 33 px. "Auto on" is bone on red, about 4.1:1, under 4.5:1 for small text. Desktop buttons are 21 px tall.
- Fix: in the `(max-height:520px)` block: `#dock .acts{grid-template-columns:1fr}` and `#dock #autoBtn,#dock .acts button{font-size:12px}`. I tried 12 px: the column grows from 84 to 96 px and the dock stays 95 px tall. Use `var(--ember-d)` for the Auto-on background. Desktop: `#dock .acts button{min-height:30px;font-size:12px}` once Quit is hidden.

### 6. [low] Keyboard: P pauses but cannot resume, and Auto flips by accident
- Player sees: P or Esc does nothing on the pause screen. Holding A flickers Auto. Ctrl+A turns it on. After clicking Auto, Space flips it again.
- Evidence: line 3544 returns unless `state==="play"`. All cases tested; three A key-downs toggled three times.
- Fix: first in the keydown handler, `if(e.ctrlKey||e.metaKey||e.altKey||e.repeat)return;` then `if(state==="pause"&&/^(p|escape)$/i.test(e.key)){$("resume").click();return;}`. Add `this.blur()` after the Auto click (use a `function`).

### 7. [low] Resume drops you straight back into the fight
- Player sees: after a phone call, the blurred field is live the instant Resume is tapped.
- Evidence: line 3556 only sets `state="play"`; `R.count` stayed below 0, so there was no countdown.
- Fix: offline, in `resume.onclick`, `R.count=Math.max(R.count,1)`. `update()` and `drawOver` already hold the battle and draw the count while it is above 0. Check that the "go" cue replaying feels right.

## Working well
- Auto has a real on/off state: a sliding switch, changed words, a red fill and `aria-pressed` all agree.
- Pause is truly safe offline: tapping outside does not resume, and leaving the app pauses by itself (line 3739).
- Resume is the biggest button (180x52), and all three pause buttons are visible at 844x390 without scrolling.

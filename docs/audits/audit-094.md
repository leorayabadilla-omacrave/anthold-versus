# Audit 094: The win and lose moment, from the killing blow to the end card
## What I looked at
- Images: end-win, end-lose, end-victory, plus my own shots of the 1.2 s between the nest falling and the card (KIT\tmp\a094-end30.png, a094-end70.png).
- Code (code.html): 1074-1079 hurtBase, 1257-1259 stepBases, 1495-1543 cosmetics, update, endRound; 2494-2511 nest drawing; 2532-2560 knights; 2732-2737 countdown words; 2832-2838 hud; 3755-3813 sound and music; 3857-3875 frame; CSS 123-129, 252.
- Two headless runs at 844x390. Run 1: a real beetle army lands the last blow on the bee nest. Run 2: values logged over 260 drawn frames after the end, then a trial of the fix for problem 1.

## Problems, worst first
1. **[high] The battlefield freezes at the moment of victory.**
   - Player sees: hit spark and number "38" hang in the air, knights stop mid-swing, the rubble stays washed out and shuddering. Any camera shake never stops, even behind the card.
   - Evidence: `endRound` sets `state="rend"`, and `frame` (3862) only steps the game in "play". After 260 drawn frames: nest flash still 8, shakeT still 9, hit life still 1, honeybee swing still at 0.85, no knight moved. Dust only gets added: 0 to 31 puffs, growing for as long as the card is open.
   - Fix: add `endStep()`: run `cosmetics()`; count down `R.shakeT`, each `b.flash`, `u.flash` and `u.hop`; finish swings with `if(u.atk&&(u.atk.p+=DT/u.atk.dur)>=1)u.atk=null`. In `frame` add `else if(state==="rend"){let n=0;while(acc>=DT&&n++<4){endStep();acc-=DT;}}`. In my trial shake, flash, hits and dust all cleared, with no errors. No combat numbers change.
2. **[high] The dead nest still shows health.**
   - Player sees: a pile of rubble with "14" beside its health bar, then the end card.
   - Evidence: a094-end30.png and a094-end70.png; real health was 0. `hud` (2834) returns unless state is "play" or "draft", so the last blow is never shown.
   - Fix: line 2834, change the test to `state!=="play"&&state!=="draft"&&state!=="rend"`.
3. **[high] The armies do not react, and the nest does not fall.**
   - Player sees: the nest picture swaps to rubble in one frame, with no burst, shake or wave. Winners stand still and losers stay beside them.
   - Evidence: `endRound` (1526-1541) pushes no puffs, waves or shake. A disaster quake sets shakeT 36; the killing blow sets none.
   - Fix: in `endRound`, if w>=0, push 24 puffs and one wave at `R.bases[1-w].x` (copy 1493) and set `R.shakeT=24`. In `endStep`, winners on foot hop at random (`u.hop=20;u.hopH=16`, 4% a tick, not when `calm`); losers set `u.dir=u.team?1:-1` and `u.x+=u.dir*1.6`, so the normal walk carries them off. In the trial the losers walked away. The hop is not yet judged by eye.
4. **[medium] Nothing says who won until the card, 1.2 s later.**
   - Player sees: a frozen field with no words, although the start of the round gets a 120 px "Fight!".
   - Evidence: both mid-moment shots; line 2732 draws big words only in "play".
   - Fix: in `drawOver`, copy the "Fight!" text block for `state==="rend"&&$("rend").hidden` with "Victory!", "Defeat" or "Draw", at 120 px. Raise the delay at 1540 from 1200 to 1800 ms so collapse and word can be read.
5. **[medium] Winning sounds sad, and other sounds bury it.**
   - Player hears: the win and lose tunes are nearly the same minor chord, one going up and one going down. A draw plays the lose tune. The slow menu music starts at once over both.
   - Evidence: `sfx` cases "win" and "lose": win is 293.7, 349.2, 440, 587.3; lose is 440, 349.2, 293.7, 220 (three shared notes). Win notes are volume .14 against .38 for an ordinary nest hit. `music` (3812) turns "calm" as soon as `R.over` is set. Judged from the code, not by ear.
   - Fix: win: change 349.2 to 370 (D major), volume .2, last note 1.0 s. On any fall also call `sfx("rally",{x:R.bases[1-w].x})`. For w<0 play "rally" only. In `music`, use mode "off" while `state==="rend"&&$("rend").hidden`, so the menu tune waits for the card.
6. **[medium] A card tap can hit Rematch by accident.**
   - Player sees: they are tapping cards as the nest falls, the end card pops in, and their next tap starts a new match before they read the result.
   - Evidence: measured on the win card: Rematch is x 142-338, y 298-350; hand card 1 is x 116-284, y 307-385. They overlap by 142x43 px. The buttons are live at once and the card has no entrance (`animation: none`).
   - Fix: in the 1540 timeout, after `show("rend")`, set `$("rend").inert=true` and clear it after 500 ms. Add `#rend .page{animation:pop .3s cubic-bezier(.2,1.4,.4,1)}` and turn it off in the reduced-motion rule at 253.

## Working well
- The rubble picture per colony is clear and appears on the right blow; the battle is not hidden straight away.
- Knights keep breathing after the end (drawn from the clock), so a cheer only needs small additions.
- The end card names the result, the reason and the score in a few plain words.

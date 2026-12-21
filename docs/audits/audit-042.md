# Audit 042: Nest health bars (size, change feedback, damage trail, low-health warning, number usefulness)

## What I looked at
- Images: battle-60s, battle-late, battle-crowd-133s, battle-overtime, win-moment, size-667x375-battle, size-1366x768-battle.
- code.html lines 26-36, 153, 419, 432 (bar CSS), 1074-1079 `hurtBase`, 1523 crumble, 2497-2512 nest drawing, 2689-2721 `drawOver`, 2831-2839 `hud`, 319 disaster banner.
- Three headless runs: bar sizes at 844x390, seven bot-v-bot rounds logging every point of nest damage, and staged shots at 520 health, at 4:05 and on the killing blow. The last run also tried the CSS below.

## Problems, worst first

### 1. [high] The losing nest's bar never reaches zero
Player sees: the nest breaks, but its bar stays lit behind the end card. In a staged kill from 70 health the bar still read "70" and 3.67% after the round ended. In battle-late.png the loser's bar looks almost full (that one is exaggerated, because the test tool skips frames).
Evidence: `endRound` sets `state="rend"`; `hud()` line 2834 returns unless the state is "play" or "draft", so the last blow is never drawn. The end card waits 1.2 s, so there is time to see it.
Fix: in `hud()`, move the two nest lines (2837-2838) above the state check, straight after an `if(!R)return;`. The bar then drains to 0 during the 1.2 s.

### 2. [high] Your own nest nearing death gives no warning
Player sees: at 520 of 1900 (27%) the bar is the same calm blue and the number the same brown as at full health. No message, no sound. Only the nest picture changes, in the corner.
Evidence: staged shot at 520 health. `hurtBase` line 1077 already detects 65% and 30% once each, but only sets `R.stand`, which belongs to the switched-off Last Stand. In six measured bot rounds the losing nest went from 30% to broken in 8 to 53 s (four of them under 22 s), so the warning matters.
Fix: in that loop, when `th===.3`, call `say(team,"Your nest is failing! Defend it",n=>"The "+n+"' nest is failing!")` and `sfx("rally",{x:b.x})`. In `hud()` toggle class `low` on each bar's parent `.side` when hp/max <= .3. CSS: `#top .side.low b{color:var(--ember-d)}` and `#top .side.low .bar{outline:2px solid var(--ember-d);animation:lowNest .8s ease-in-out infinite alternate}`, `@keyframes lowNest{to{outline-color:transparent}}`, with no animation under reduced motion.

### 3. [high] Damage is invisible on the bar: no trail, no reaction
Player sees: the bar creeps. You cannot tell a big push from a scratch, or that your nest is being hit while you look at your hand.
Evidence: 126 px of fill for 1900 health is 15 health per pixel. In five of the logged rounds the typical hit was 4 to 9 health, about half a pixel. The busiest 5 seconds took 165 to 446 health (11 to 30 px), worth showing, but the only effect is `transition:width .15s` (line 33). Nest hits get no damage number either (`hurtBase` makes none).
Fix (trail tested, it renders): `#top .bar{position:relative}#top .bar i{position:relative}#top .bar::before{content:"";position:absolute;inset:0 auto 0 0;width:var(--hp,100%);background:var(--ink);transition:width .4s .35s}#top .bar.red::before{inset:0 0 0 auto}`. In `hud()` set `--hp` on each bar's parent with `Math.ceil(100*hp/max)+"%"`; whole percents let the trail catch up during slow drain. Also toggle a `hit` class while `b.flash>0`: `#top .bar.hit{box-shadow:0 0 0 2px var(--ember)}`.

### 4. [medium] From 4:00 both nests turn pale and shake without stopping
Player sees: in the last seconds the nests look like washed-out ghosts, so the damaged and critical pictures are hard to read, and real hits no longer stand out.
Evidence: line 1523 calls `hurtBase(...,"ot")` every tick, and line 1076 resets `b.flash=8` each time. Measured: flash above 5 on 301 of 301 ticks after 4:00; line 2504 draws a 55% pale layer whenever flash is above 5. The nest thud is also asked for every tick, held back only by its 0.12 s gap (about 8 a second).
Fix: line 1076: `b.hp-=a;if(kind!=="ot"||R.t%1<DT){b.flash=8;sfx("nest",{x:b.x});}`. One pulse a second. Damage is unchanged, so no balance retest.

### 5. [medium] The bars are small although the strip has empty room
Player sees: the most important reading in the game is a thin line: 130.6 x 13 px with border (126.6 x 9 fill) at 844x390, in a strip 812 px wide. Your number ends at x=284 and the clock starts at x=402: 118 px empty on each side.
Evidence: line 432 `width:min(200px,15vw)`, line 153 `height:9px`.
Fix: after line 432: `#top .bar{flex:0 1 19vw;width:auto;min-width:0}#top .who{flex:none}`, and height 14px in the phone block (tested at 14 px: the strip stays 35 px tall). Shorten the clock so it does not squeeze the bars: " · overtime" becomes " OT", and "The nests are crumbling" (205 px wide) becomes "Crumbling!"; toasts already say both in full.

### 6. [medium] The raw number does not match how the game counts nest health
Player sees: "1843" with no maximum. A nest with relics can start at 2128 or more against 1900, yet both bars are full. Disaster cards promise "Nest: 4%", which cannot be checked against 1843 without arithmetic.
Evidence: lines 2838, 705 (Tornado), 856 and 864-865 (nest relics +12% and +15%); line 1524 decides a 6:00 finish by share of health, not by points.
Fix: line 2838: show `Math.max(0,Math.ceil(100*b.hp/b.max))+"%"` for both. Also raise it from 14 to 17 px and use `var(--ink)` (contrast 5.6 to 16.1). Keep the points on the end card.

### 7. [low] A disaster banner covers the enemy's bar
Player sees: for up to 1.6 s the slanted banner hides the enemy bar, at the moment a big hit may land.
Evidence: staged 4:05 shot, "Downpour" covers the whole enemy bar. Line 319 sets `#disBanner{top:9%!important}` and line 171 skews it -5 degrees, lifting the right end about 37 px at 844 wide.
Fix: line 319: `top:22%!important`. Or give `#top` a z-index above the banner's 5.

## Working well
- Blue is always you, red always them, and each bar drains from the middle outwards. The two fills stand clear of the track (3.4 and 3.7 to 1).
- The nest pictures change at 70%, 30% and 0%, which is a lovely second reading of health.
- `hud()` only writes when a value changes; the fixes above keep that by using `setS` and `setT`.

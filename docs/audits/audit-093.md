# Audit 093: Nest under attack and nest destruction

## What I looked at
- code.html lines 1070-1080 (hurtBase), 1132-1157 (strike), 1257-1262 (stepBases), 1429-1541 (update, endRound), 1997-2000 (nestFrame), 2490-2512 (nest drawing), 2836-2839 (hud), 3853-3870 (frame loop).
- All 32 nest pictures (8 colonies x 4 states) on one sheet; shots battle-overtime and end cards.
- Two headless runs at 844x390: Ants v Termites (siege, crossing 70%, the kill at frames 1, 4, 12, 24, 48, 72) and Crickets v Bees (flash timing in a siege, after 4:00, and after the kill). Frames are in KIT\tmp\a093.

## Problems, worst first

1. **[critical] The winning blow freezes the battle instead of toppling the nest.** The picture changes from standing to rubble in one frame: no dust, no debris, no shake, no shockwave. Then everything stands still until the card. Measured 1 frame after the kill: shakeT 0, waves 0. Cause: endRound (1525-1528) adds no effect and sets state="rend", and frame() (3862) only steps the game when state is "play", so nothing already on screen moves either.
   Fix: (a) in endRound, for every base with hp<=0 (this covers the kill, the tie and the online guest), set R.shakeT=40, push 3 R.waves at the nest (t:k*.14, as callSwarm does) and 30 R.puffs across b.x +/-110 with vx +/-2.5, vy -0.5 to -3, life 50; play sfx("rally"). (b) in frame(), when state is "rend" and R exists, spend acc in DT steps on cosmetics(), shakeT-- and both b.flash--. (c) draw the last standing picture sinking behind the dust: endRound stores R.fellAt=performance.now(); in draw() for 500 ms draw state 2 clipped at the ground and lowered by h*t*t, over state 3. With reduced motion on, skip the sink. No freeze-frame, no combat number changes.

2. **[high] The rubble stays bleached white and trembles forever.** The killing hit sets flash to 8 and the only countdown (stepBases, 1259) has stopped. Eight seconds after the kill flash was still 8, so the ruin keeps its 55% pale wash (2504) and 7-unit jitter (2497), even behind the end card. Smoke puffs spawn (2512) but never age: 13 rose to 54 in those 8 seconds.
   Fix: 1(b) cures all of it. The guest's own countdown (3704) also stops at the end of the round, so the same loop must run for both seats.

3. **[high] From 4:00 both nests turn into pale ghosts.** The crumble calls hurtBase every tick, so flash is reset to 8 each time. Measured: pale wash on 120 of 120 frames, shudder on 120 of 120, for both nests (crumble.png). A nest with 60% health left takes about 58 s to crumble, so the most tense minute hides the damage art. The nest thud (3773) also repeats about 8 times a second.
   Fix: in hurtBase, `if(kind!=="ot"){b.flash=8;sfx(...)}`. In the crumble branch of update() add, every 0.5 s for each nest, flash=5 (a shudder with no pale wash, since the wash needs flash over 5), two falling brown puffs from the roof, and one nest thud.

4. **[medium] The health strip never reaches zero.** After the kill the ruin sits under "96" health with a sliver of red bar, and the end run froze at 3584 health and 59.7%. hud() (2834) returns as soon as state leaves "play", so the last blow is never written.
   Fix: let hud() continue when state is "rend" (change the test to `!["play","draft","rend"].includes(state)`).

5. **[medium] Crossing into "damaged" and "critical" passes unnoticed.** At 70% and 30% the picture swaps with no event. For Scorpions only 8% of the nest's pixels change at the first step, Beetles 9%, Flies 18% (others 42% or more), so at phone size those three look untouched until 30%.
   Fix: in stepBases keep b.st (3, 2, 1, 0 by the same .7/.3 limits). When it worsens: 12 puffs, shakeT=max(shakeT,14), one "rally" sound, and for your own nest say(0,"Your nest is breaking!") at the 30% step. Reset silently if the nest regrows.

6. **[medium] Every blow shakes the nest alike and nothing breaks off.** A 7.5 hit and a 57 disaster both set flash=8 and 7 units of jitter. In the siege run hits came every 0.15 s; at that pace the pale wash is on 22% of frames and the shudder on 78%, so it reads as a constant buzz, not blows. Strike (1156) adds a bite mark but no chips.
   Fix: in hurtBase set b.jolt=min(1.6,.5+amt/30) and use it in place of the fixed 7 and 3 in nj (2497); show the pale wash at most once per 0.4 s (b.paleT); in strike, for a nest target, push 3 puffs at the hit point with vx=-u.dir*1.2, vy=-1.5, life 24. Drawing only.

7. **[low] Nests slide sideways as they break, and specks float beside them.** Pictures are not centred alike: from intact to rubble the Ants nest moves 19 px of its 256 px cell, Termites 12, Butterflies 11. Neighbour-cell specks (up to 10 px wide) show at the cell edge for Ants (damaged, critical), Bees (damaged) and Termites (damaged, critical).
   Fix: in nestFrame draw with an x offset per state: ants [0,6,15,19], termites [0,4,12,12], butterflies [0,2,4,11]. Before that, clear columns 0-16 for ants 1 and termites 1, and from 233 on for ants 2, bees 1 and termites 2.

## Working well
- The four-state art is excellent: the critical and rubble pictures suit each colony. Keep all of it.
- The nest shudders on its own layer and settles as the flash fades, so the field does not shake with every bite. It also respects reduced motion.
- The end card waits 1.2 s, enough room for a collapse without lengthening the round.

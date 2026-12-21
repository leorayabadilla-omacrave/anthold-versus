# Audit 091: transitions between states (walk, attack, stun, knocked back, landing)
Short answer: the one live pose blends well inside a state. The snaps come from the moments when a rule changes something in a single tick and the drawing copies it at once. Problems 2 to 7 can be fixed in drawing code only.

## What I looked at
- code.html 1128-1260 (strike, land, stepUnits), 1515-1520, 2049-2128 (poseBig, fightSprite, gait, animPose), 2530-2560 (draw), 3839-3846 (tween, spread).
- Film: rhino-attack, army-special.
- Headless run 1: whole auto matches, state changes counted every tick (ants v beetles 103 s, crickets v flies 67 s; a third match was cut off at 9 s and is not used).
- Headless run 2: seven staged transitions, filmed and logged. Strips: KIT\tmp\091-sheet1.jpg and 091-sheet2.jpg.
- The fixes below come from reading the code. I did not apply or test them.

## Problems, worst first
1. **[high] A katydid's vault never shows: it teleports 90 px, and the jump stays stuck.**
   The player sees it blink through the enemy line, then fight on slightly stretched (12% taller, 8% thinner). Line 1226 does u.x+=90 in one tick and sets hop=20, but hop only counts down in the walking and hold code (1232, 1234, 1240). In the staged run hop stayed at 20 for all 48 ticks filmed. In crickets v flies, 3,581 of 3,617 hop frames (99%) were spent standing or striking. The unused arc then plays later, when the knight next walks. Cricket pounces (1134) stick the same way.
   Fix: in stepUnits, just before `if(st.stun>0)continue;`, add `if(u.hop>0)u.hop--;else u.vault=0;` and delete the other three countdowns. Set u.vault=1 at 1226 and u.vault=0 at 1134. In tween(), after `spread();gait();`, add `for(const u of R.units)if(u.vault&&u.hop>0)u.x-=u.dir*90*u.hop/20;` (tween already restores u.x). **Touches combat:** a stuck hop also makes crickets immune to the quake and boulder (1326, 1330), so retest cricket balance.
2. **[high] After a fight, knights skate forward with their legs locked.**
   When its foe died, the army ant glided from x 508 to about 590 (over 80 px, about 0.8 s) with its feet set apart and not stepping, then began to walk (091-sheet2, rows 2 and 3; stance value stA = 1.00 throughout). This happens whenever a knight advances within 1.5 s of a swing. Cause, line 2112: `u.goT>.8||!(n-u.foughtT<1500)`.
   Fix: change .8 to .15. A brief nudge still does not start a walk, and the skate drops to about 25 px.
3. **[high] Swings freeze or vanish when a knight is stunned or staggered.**
   - Stunned: the pose stops dead, weapon in the air. A stun during a special's leap leaves the knight hanging above its ring for the whole stun (091-sheet1, bottom two rows, 1 s). Swings were frozen 29 times in 103 s and 23 times in 67 s; twice it was in mid-leap. No stunned pose exists, only three small triangles.
   - Staggered (line 1163, atk=null): the raised weapon, or the whole leap, is back at rest on the next frame (091-sheet2, row 1, frames 3 to 4). 19 and 28 swings were cut short in the two matches.
   - A flinch hidden during a swing also pops in part-played when the swing ends: 22 and 37 times.
   Fix: draw a smoothed swing. In gait(), per unit: `const g=u.atk&&!(u.st.stun>0&&u.atk.p<.5)?u.atk.p:0,o=u.dp||0;u.dp=g>o?Math.min(g,o+dt*6):o<.5?Math.max(g,o-dt*5):g;if(u.dp===g)u.dsp=!!(u.atk&&u.atk.sp);u.stK=(u.stK||0)+((u.st.stun>0?1:0)-(u.stK||0))*(1-Math.exp(-dt*14));`
   In fightSprite use p=u.dp||0 and k=u.dsp?1.55:1. Add -.14*u.stK to lean and +.08*u.stK to dy, so a stunned knight sags. In animPose, start hitT only when !u.atk.
4. **[medium] Melee flies jump up to 30 px in one tick as each blow lands.**
   Line 1145 sets u.alt=min(baseAlt, alt+30). The robber fly went from 42 to 63 px between two samples 2 ticks apart, then sat there for the rest of its swing. There were 162 such jumps of over 12 px in 67 s of crickets v flies, about 2.4 a second.
   Fix, drawing only: in tween(), after gait(), for flyers: `u.da=u.da==null?u.alt:Math.min(u.alt,u.da+4);u.alt=u.da;` The hop then takes about 5 frames. Leave the rule alone.
5. **[medium] Walk to attack is a one-frame picture swap.**
   The side-on painting becomes the front-on rig between two frames, and the hammer jumps from behind the back to in front of the face (091-sheet1, top row, frames 2 to 3). turnK (2057) should hide this but narrows only the body, and only by 30%; arms and weapon stay full width. About 1 swing in 10 (62 of 594) starts from side-on.
   Fix: in draw(), after q=sprite2(...), narrow the whole figure: `if(sheet&&!calm&&!(fl&&u.alt>4)){q.w*=1-.6*Math.max(0,1-Math.abs(2*(u.vw??0)-1)*1.6);}` and set turnK to 1. It then reads as a quick turn. Same 14/s speed, no change to timing.
6. **[medium] Flyers land with no weight.**
   The bumble bee dropped at a steady 2.5 px a tick (150 px/s), stopped at 0 with nearly straight legs and no dust, and swapped to side-on about 5 frames later (091-sheet2, last row).
   Fix: in gait(), when a flyer's u.alt reaches 0 after being above it, set u.landT=n and push three ground puffs (as in the line that makes step dust). In fightSprite add `.16*Math.sin(Math.PI*Math.min(1,(clock*1000-(u.landT??-1e9))/260))` to dy so the knees give.
7. **[low] Charges and shoves move the victim in one tick.**
   A rhino charge is +40 px at once (1144) and shoves are +12 or +18 (1174). I counted 13 jumps of over 8 px in 103 s of ants v beetles.
   Fix: beside each t.x+=D, add `t.kbv=(t.kbv||0)-D`. The victim is drawn from its old spot and slides across in about 10 ticks, because kbv already fades by .78 a tick. Its ring and health bar will still lead slightly.

## Working well
- Uninterrupted swings settle back cleanly into the ready stance, with no pop at the end.
- Death starts from the knight's current stride and stance (fallSprite), not from a standard pose.
- Movement is smoothed between ticks (tween), and small hit recoil (kbv) fades nicely. Reuse both for the fixes above.

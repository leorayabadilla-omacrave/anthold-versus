# Audit 030: Pile-up at the nests
How knights stack when a nest is under attack, and what they overlap (nest art, labels, banner pole).

## What I looked at
- code.html: pickTarget 1167-1180, land/hurtBase, stepUnits queue rule, update 1519, laneY 1549, NEST 1473, nest and pole drawing in draw() (from 2489), nest label 2409, drawOver 2689, spread 3842-3847, #clashBox CSS 371 and 461.
- Images: battle-crowd-133s, battle-overtime.
- Runs at 844x390: four staged sieges (9 walkers; 6 flyers; 7 walkers against 3 defenders; ranged mix), knights given 5000 health so the crowd holds. Each was drawn for 330 frames so the drawing-only spacing settled. An Ants v Beetles round played by the bots gave one more crowd picture.
- Limit: the staged crowds are near the 12-slot cap, so they show the worst case. I did not measure how often it happens. None of the fixes below has been built or tested. "Units" are field units; 1 unit is 0.63 px at this size.

## Problems, worst first
1. **[high] A big siege becomes a queue across half the field, and knights at the back swing at empty air.**
   All 9 walkers really stand 150 to 177 units from the nest centre, but they are drawn at 150, 216, 291, 361, 437, 512, 578, 648 and 699. The ones drawn at 578 and 648 were mid-swing. That is over 280 px from the nest they are damaging. The defended siege did the same (weta drawn at 594, emperor at 677, both swinging).
   Cause: spread() line 3845 puts 66 x size^.6 between every knight, with no limit.
   Fix (drawing only): in spread(), when a walker is within 270 of the enemy nest, use 34 instead of 66. Nine knights then end near 430 instead of 699. Do it together with fix 2, so neighbours overlap in depth rather than flat.

2. **[medium] The "ranks" are switched off: every knight stands on one flat line.**
   laneY (1549) is meant to step walkers up to 10 units nearer or farther. All 9 besiegers measured exactly -40. update() at 1519 sets u.ly to the plain lane value, and `u.ly ??` then skips the offset. The online guest step at 3701 does the same. Feet, team rings and shadows all merge on one line.
   Fix: `laneY=u=>(u.ly??LANE_DY[u.lane??2])+(walker?((u.id*7)%5-2)*7:0)`, keeping the existing walker test. That gives up to 14 units (9 px) either way. Side effect: Blue Morpho's dazzle uses posY for distance, so its reach shifts by a few units; give it a quick balance check.

3. **[medium] Defenders pile into one blob on their own nest.**
   Three defending bees were drawn 109, 110 and 110 units from the nest centre: one mass of wings over the hive front.
   Cause: spread() will not file anyone back past 110 (`back`), so everyone behind the first defender lands on the same spot.
   Fix (drawing only): in spread(), count the knights stopped at `back`. Lift each extra flyer by `u.alt+=28*n` (n up to 2); tween() already restores alt. Walkers separate through fix 2.

4. **[medium] The colony banner stands exactly where attackers stand, so it vanishes in every siege.**
   The pole is 130 units from the nest centre (128 x .95 + 8). The front attacker stood at 142 to 156 in the undefended sieges, about 10 px away, and a knight is about 68 units wide. The sigil was partly or fully covered in all four sieges. The pole's foot is also 40 units (25 px) lower than the knights' feet, so it should be in front of them but is drawn behind.
   Fix: in draw(), move the sigil block above the nest block so the pole rises from behind the roof. Use x=b.x-dir*40, pole from g-60 to g-236, ball at g-238, flag at g-226. The top lands near y=102 px, clear of the top bar (bottom about 41 px).

5. **[medium] A nest under siege can flicker white.**
   hurtBase sets b.flash=8 on every hit, and draw() paints the whole nest pale while flash is above 5. That is 3 frames per hit. My estimate for 9 attackers at about one hit a second each is up to 9 flashes a second, which hides the damaged art. The usual safety guideline is no more than 3 a second.
   Fix: in hurtBase, `if(R.t-(b.flT??-9)>.4){b.flash=8;b.flT=R.t;}`. This caps it at 2.5 a second; the nest shudder uses the same value, so it calms too.

6. **[low] The "Army full" chip covers "your nest".**
   Three of the four sieges had 10 or more slots filled, and in each the chip hid the label completely. The chip spans x 12-161, y 271-294; the label baseline is y 289, centred near x 63.
   Fix: in the phone rule at 461 add `left:calc(128px + env(safe-area-inset-left,0px))!important` to `#dock #clashBox.near`.

7. **[low] Blows on a nest burst inside it, not where the weapon lands.**
   land() puts the burst 34 units from the nest centre. The nest's front edge is about 122 out, so the burst is about 55 px behind the wall being hit.
   Fix: in land(), for nest hits, use x `t.x-u.dir*100` and y `groundY(t.x)-70-Math.random()*40`.

## Working well
- Besieging walkers stop short of the nest: the front ones stood 150 to 156 out against a front edge of about 122, so the door and damage art stay visible.
- "enemy nest" sits below the ground line and stayed readable in every siege.
- Ranged walkers stand behind the melee (212 to 243 against 156 to 170), so the attacking side has a sensible order.

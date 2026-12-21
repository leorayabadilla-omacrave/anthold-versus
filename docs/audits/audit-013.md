# Audit 013: Size hierarchy (does size match cost, health and importance?)

## What I looked at
- Code (code.html): SP 624-667, price 669-689 and knightElix 819, merge 821-845, VET 1084-1089, draw 2527-2555, sizing 2096-2100, gait 2114, side spacing 3845, online snapshot 3625-3634 and 3680-3685.
- Shots: battle-60s, arena2-crickets-v-scorpions.
- Two headless runs at 844x390. Run 1 measured the painted height and area of the marching and fighting drawing of all 40 knights and the 8 free insects, in screen px. Run 2 posed line-ups at real field scale (KIT\tmp\a013-ladder.png, a013-species.png, a013-bugs.png).
- Heights include horns, wings, tails and raised weapons. Rank match between health and marching height is 0.69, and between health and painted area 0.57 (1.0 is perfect). The order is broadly right, with the exceptions below.

## Problems, worst first

### 1. [high] Merging and veterancy outgrow the whole species ladder
What a player sees: a promoted small ant stands taller than a rhino, so "big means tough" stops being true mid-round.
Evidence: SP.size is squashed by a power of 0.6, so the largest knight (Emperor, 240 health) is only 1.25x a standard knight. A veteran gets 1.18x (VET.scale, 1084) for only +15% health and damage. A merged pair gets 1.15x for +60%. The two multiply (2529). A plain Worker veteran (41 health) is 1.18x, above a fresh Bullet Ant at 1.14x (95 health). A merged pair of Workers that turns veteran is 1.36x with about 66 health, above the Emperor. Fire Ant x3 veteran is 1.53x with about 111 health. See a013-ladder.png (its Worker x3 is a stress case: that merge costs 12 food and cannot be played).
Fix: add `const grow=u=>(u.vet?1.05:1)*(1+.08*((u.star||1)-1));` and use it for the three inline copies (fallen 1550, px 2529, shadow sz 2543). The most is then 1.22x, so Fire Ant x3 veteran is about level with a Rhino and below the Emperor. Stars and chevrons still mark the upgrade. Drawing only, no balance change; it makes knights smaller, not bigger.

### 2. [high] Online, the guest never sees merged knights as merged
What a player sees: the joining player gets no stars and no extra size on any merged knight, his own or the enemy's, though it has 60 to 120% more health and damage.
Evidence: netSnap (3633) sends vet but not star; netApply (3682-3685) never sets u.star. All draw checks are `u.star>1`, so they are always false for the guest. Found by reading the code; I did not run an online match.
Fix: there is one lane now (LANES=1, 1548; spawn always sets lane 0), so reuse the lane slot. In 3633 send `17*((u.star||1)-1)` in place of `17*(u.lane??2)`. In 3685 read `u.star=(tv/17|0)+1;u.lane=0;`. Largest value is 16+34=50, which fits the one character. Both players need the same version, so bump the online version check if there is one.

### 3. [medium] The Bombardier Beetle is drawn as one of the smallest knights
What a player sees: a 6-food, 150-health armoured beetle shorter than a 2-food Monarch, and a head shorter than the other beetles.
Evidence: marching height 43.4 px, against Monarch 52.3 (45 health), Worker 51.7 (36), Dung 58.1, Stag 63.9. Painted area 494 px2, less than one Worker (671). It ranks 8th smallest of 40; its cost is 2nd highest (shared with the Worker trio). Visible in a013-species.png, 5th figure. Its SP.size is 1.15, but ANIM_PNG.bombardier.h (2002) is 92, the highest in the table, and a higher h draws smaller.
Fix: ANIM_PNG.bombardier h 92 to 80, and WALK_STEP.bombardier (2005) 66.8 to 76.8 so its feet do not slide. It then marches at about 50 px, its intended size. This corrects one knight, it does not raise the roster. Do not change SP.size: it also feeds reach (1121, 1125).

### 4. [medium] Some light knights look heavier than tanks
What a player sees: Bumblebee is as tall as the Emperor and fills more screen than any other knight; Carpenter Bee and Honeybee look as big as a Rhino.
Evidence: Bumblebee (4 food, 110 health) 65.1 px and 1543 px2, against Emperor (8 food, 240 health) 64.6 px and 1109 px2. Carpenter Bee (2 food, 70 health) 948 px2 and Honeybee (2 food, 30 health) 835 px2, against Rhino (5 food, 210 health) 849 px2. Wings and capes are part of this.
Fix: shrink only the light ones by raising h in ANIM_PNG and lowering WALK_STEP by the same share: bumble h 71 to 79 (step 86.5 to 77.7), carpenter 78 to 85 (78.8 to 72.3), honeybee 71 to 78 (87.9 to 80.0). Bumblebee becomes about 58.5 px, Carpenter 49, Honeybee 45.6. Drawing only.

### 5. [medium] Every health bar is the same width, so toughness is invisible
What a player sees: a Fruit Fly with 13 health and an Emperor with 240 carry the same bar. The body differs by under 2x in height, so nothing on the field shows an 18x gap.
Evidence: line 2552, `bw=32` for all units (20 px on this phone). Same bars in a013-bugs.png.
Fix: `const H=u.sp.hp*(1+KC.merge*((u.star||1)-1)),bw=Math.round(Math.max(22,Math.min(48,14+2.2*Math.sqrt(H))));` gives Fruit Fly 22, Worker 27, Bombardier 41, Emperor 48. Declare it before the bar and in 2553 replace the fixed 23 with `bw/2+7`. Use u.sp.hp, not maxHp, because the online guest's maxHp is always 63.

### 6. [low] Feet, ring and spacing ignore merge and veteran size
What a player sees: a merged or veteran knight's boots slide a little as it marches, its ring looks too small, and it overlaps its neighbour more.
Evidence: stride length (2114) uses species size only, while the body is drawn up to 1.53x, so each step covers up to 53% more ground on screen than the knight moves. The ring (2546) uses plain sp.size while the shadow and body use size^.6 with star and vet. The file gap (3845) also ignores star and vet. In a013-ladder.png the five Workers have identical rings under very different bodies.
Fix: with grow(u) from problem 1, multiply `step` in 2114 and `gap` in 3845 by grow(u). In 2546 set rx to `31*Math.pow(u.sp.size||1,.6)*grow(u)*hk`. Drawing only.

## Working well
- Free insects (7 to 14 px tall, no ring) are clearly lesser than knights (33 to 65 px). Keep that gap.
- Fruit Fly and Pseudoscorpion are the two smallest knights and also among the weakest; Emperor, Deathstalker, Stag and Major read as heavies.
- Gold stars and chevrons say "upgraded" without needing extra size, which is why the growth can safely be cut.

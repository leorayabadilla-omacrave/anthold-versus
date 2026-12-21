# Audit 088: Flight (take-off, hover, cruise, wing beat, dive, landing) for butterflies, bees and flies

## What I looked at
- Filmstrips: monarch-walk, honeybee-walk, forager-walk, honeybee-attack, swallowtail-attack, housefly-attack, honeybee-death.
- code.html: spawn 1013-1022, AIR 1037, isAir/posY 1038-1060, strike 1145, stepUnits 1192-1240, poseBig 2050-2100, fightSprite 2100-2107, gait 2109-2117, fallSprite 2119-2126, BEAT 2129, draw 2527-2553.
- Two of my own runs (KIT\tmp\audit-088.js, audit-088b.js). The first logged height frame by frame and filmed take-off and landing (KIT\tmp\088-*-takeoff.jpg, 088-*-landing.jpg) before it hit the 200 s limit on a busy PC. The second logged height at every blow for 12 flyers, each against a ground dummy that does no damage, for 30 s.

## Problems, worst first

### 1. [high] The dive ends before the blow lands, so flyers stab the air above their prey
What a player sees: a bee drops to the enemy, starts its thrust, floats back up, and the hit registers while it is high overhead. It then drops again, over and over.
Evidence: line 1227 sets `u.dive=.5`. Line 1201 keeps counting it down and climbs back to cruise height while the swing plays. Swings started at height 9 to 22 against a foe at height 0. Heights when the blow landed (cruise height in brackets): honeybee 73, 88, 73, 88 (90); housefly 59, 59, 59 (59); botfly 77, 77 (77); robber fly 64, 68, 68 (68); swallowtail 78, 72, 78, 95 (96). Its first two blows landed at 14, so the pose works when the timing fits.
Fix: in stepUnits, just before the flyer block (line 1198), add `if(u.atk&&!u.atk.hit&&u.dive>0&&u.sp.range<40)u.dive=Math.max(u.dive,DT*2);`. The dive then lasts until impact and the climb starts after it. **This touches combat**: flyers stay under height 25, within everyone's reach, for longer. Rerun the balance test.

### 2. [medium] Landing swaps the drawing at touchdown, then the knight stands like a statue
What a player sees: the flyer comes down facing us, flips to the side-on marching picture as the feet touch, then stands mid-stride without moving. There is no knee bend.
Evidence: 088-honeybee-landing.jpg: front view at height 4, side view at height 0 four ticks later, then six near-identical frames. Descent is a constant 2.5 px a tick (line 1200) that stops dead, with no slowing. gait() line 2113 drops the front view as soon as `alt<=4`. The rest lasts 1 s (flies), 1.5 s (bees) or 2.5 s (butterflies).
Fix: (a) line 2113: add `u.restT>0||` to the condition that gives 1, so a resting flyer stays squared up, where the breathing already works. (b) line 1200: `u.alt=Math.max(0,u.alt-Math.max(.5,Math.min(2.5,u.alt*.12)))`, which brakes over the last 20 px. (c) in gait(), set `u.landT=n` when alt goes from above 4 to 4 or less; in fightSprite add `.12*Math.exp(-(lastT-u.landT)/120)` to `dy` when landT is set (positive dy is down). (b) shifts when a flyer can be reached by about 0.2 s, so include it in the retest.

### 3. [medium] Take-off is a launch at full speed from the first frame
What a player sees: the knight pops off the ground with no crouch or push, then drifts to a stop.
Evidence: line 1201 moves 8% of the remaining gap each tick, so the first tick is the fastest. Monarch: 7.8, 7.2, 6.6 px, over half height by tick 7 (0.12 s), 90% by about tick 27. In 088-monarch-takeoff.jpg it is already 22 up in the first frame it is drawn, still in the walking picture, and 38 up in the next.
Fix: limit upward acceleration in line 1201: `const g=((u.dive>0?u.diveAlt:u.baseAlt)-u.alt)*.08;u.va=g>0?Math.min(g,(u.va||0)+.35):0;u.alt+=g>0?u.va:g;`. Reset `u.va=0` in the rest branch. Add 4 dust puffs (R.puffs, as line 1211 does) when alt first passes 0. Height 25 arrives roughly 0.15 s later: small combat effect, same retest.

### 4. [medium] Hover, cruise, climb and dive all use one pose and one wing speed
What a player sees: a flyer waiting in a queue leans and trails its legs exactly like one travelling. A dive looks like the same picture sliding down.
Evidence: fightSprite line 2106 adds a fixed `.3*air` lean (17 degrees) and `beat:clock*BEAT`, neither of which knows about speed. Only `u.pitch` (line 2529) reacts to height, and by my calculation it peaks near 14 degrees in a dive from 90. honeybee-walk.jpg: 16 frames, one body pose.
Fix (drawing only): in gait() keep `u.fv` (0 to 1, smoothed forward speed: `go/dt/90`, rate 6), `u.vz` (smoothed change of alt) and a running phase `u.beat+=dt*(BEAT[cls]||6)*k`, with k 1.4 climbing, .4 diving, 1 otherwise. In fightSprite use lean `(.08+.26*u.fv+(u.dive>0?.25:0))*air` and `beat:u.beat+u.id*.37`. A running phase is needed: scaling `clock` would make the wings jump.

### 5. [low] The body jumps a few pixels each time it crosses height 25
What a player sees: a small hitch near the ground on most take-offs, dives and landings.
Evidence: posY line 1060 switches a 4 px sway on at `alt>25` with no fade. Logged: monarch landing moved 5.1 px in one frame between steps of 1.2; housefly take-off 5.0 px between steps of 1.6 and 1.2; honeybee take-off went 2.5 px down in mid-climb.
Fix: replace the switch with `Math.sin(R.t*3+u.bob)*4*Math.max(0,Math.min(1,(u.alt-4)/40))`. It moves a shot's start point by at most 4 px; damage is unchanged.

### 6. [low] Butterfly wings barely beat
What a player sees: big wings that rock rather than flap.
Evidence: rig angles for monarch, morpho, atlas and swallowtail run from -13 to +17 degrees: 30 in all, against 40 for bees and flies, whose wings are smaller. The take-off strip shows the wings always open.
Fix: in poseBig's wing line, for the butterflies class only, use `b0-(b1-b0)*.6` in place of `b0`. The upstroke then reaches -31 degrees (48 in all). Check hawkmoth separately (its rig runs +57 to +23). Keep 2.25 beats a second.

### 7. [low] The forager bee never flies
What a player sees: the card group is bees and it is marked as a flyer, but it stands or slides at the hive with still wings.
Evidence: line 1198 excludes `forage`, so its height stays 0; forager-walk.jpg shows feet down and the same wing position in all 16 frames.
Fix: in the isWorker branch (line 1208), first add `if(u.sp.fly){u.baseAlt=18;u.alt+=(18-u.alt)*.08;}`. The front view and wing beat then switch on by themselves. 18 is under both the 25 flyer line and the 22 default reach, so who can hit it should not change.

## Working well
- Shot-down flyers go limp, fall in 0.42 s, topple and bounce once (honeybee-death.jpg). Keep this.
- Butterfly body bob is locked to the wing beat (both 2.25 a second), and bees and flies beat faster at 6, so the classes read differently.
- The shadow and team ring shrink as a flyer climbs, which makes height easy to judge. Legs trail and come forward smoothly before touchdown.

# Audit 084: Sword, axe and polearm attacks: wind-up, contact, follow-through, recovery, reach

## What I looked at
- Filmstrips: attack for worker, fire, bullet, leafcutter, army, stag, field, katydid, tworker; special for stag. Also battle-30s.png.
- code.html: KC (784), hurt (1062-1073), pickTarget/BODY (1108-1120), strike and land (1122-1183), stepUnits swing (1217-1231), WEAPON (1562), bigArm/poseBig (2045-2094), fightSprite (2102), draw (2527-2562), drawOver (2689-2715).
- Two headless runs: the weapon tip measured through the real poseBig for 18 knights at rest, wind-up, contact and special; three simulated rounds of 118 to 150 s (ants v crickets, beetles v termites, ants v scorpions); one 700-tick burn test. All distances are world units. A size-1 knight is drawn about 146 tall.

## Problems, worst first

### 1. [high] A burning or poisoned foe is a solid pale statue, so no blow on it can be read
- Seen: against Fire Ants the target turns white and stays white. Hits, flinch and armour colours vanish (fire-attack.jpg: the rhino is white in all 16 frames).
- Evidence: hurt() (1070) sets t.flash=6 for every kind of damage, and burn/poison call it every tick with kind "dot". Measured: 658 of 699 ticks white (94%). animPose (2127) also keeps restarting the flinch, so it never plays.
- Fix: in hurt(), replace `t.flash=6;` with `if(kind!=="dot")t.flash=6;`. The flame and poison icons already show the effect. Drawing only.

### 2. [high] The hit mark bursts at the ankles while the blade is at the chest
- Seen: an axe crosses the foe's chest and the spark pops on its boots (stag, field, army, leafcutter, worker strips).
- Evidence: land() (1165) puts the mark at posY(t)-8; measured 17 above the ground for a rhino. Weapon tips at contact are 53 to 137 above the feet. The special's gold flash has the same fault (stag-special.jpg).
- Fix: in land()'s R.hits.push, for walkers struck by range<=40 use `y:posY(t)-70*Math.pow(t.sp.size||1,.6)` and `x:t.x-u.dir*14` (the near side of the body). Keep -8 for shots. drawOver needs no change. Drawing only.

### 3. [high] Long weapons finish far behind the foe; polearms are already through it at rest
- Seen: the spearhead or blade sticks out of the foe's back, and the bodies overlap. It looks like a miss, not a stab.
- Evidence: two size-1 knights stop 68 apart (BODY=34, line 1108); the median real contact distance was 64 to 86.

| Knight | Stands at | Tip at rest | Tip at contact | Past foe's centre |
|---|---|---|---|---|
| worker | 68 | 116 | 149 | 81 |
| fire | 68 | 135 | 172 | 104 |
| bullet | 77 | 146 | 187 | 110 |
| stag | 78 | 109 | 170 | 92 |
| katydid | 68 | 154 | 172 | 104 |
| major | 80 | 150 | 180 | 100 |
| camel, army (short blades, fine) | 68, 71 | 75, 43 | 91, 72 | 23, 1 |

- Fix, two small steps: (a) drawing only: in fightSprite's dx, lower the forward slide from `.26*thr` to `.08*thr` when w.kind is "thrust" or the id is stag, katydid or major (about 10 units less overlap, 15 on specials). (b) Raise BODY 34 to 44, so size-1 pairs stand 88 apart. (b) TOUCHES COMBAT (melee starts sooner): retest balance. It roughly halves the body overlap; it does not remove all the overshoot.

### 4. [medium] The striking weapon is hidden behind the foe it strikes
- Seen: the Worker Ant's trident head and the Worker Termite's mattock vanish behind the rhino at the moment of the blow (worker-attack 2-6, tworker-attack 7-11).
- Evidence: draw() (2527) sorts by dep(), which is only laneY (1552), a fixed value per knight. Whoever has the lower one is behind for the whole fight.
- Fix: in that sort use `const zk=u=>dep(u)+(u.atk&&u.atk.p>.3&&u.atk.p<.75?30:0)` in place of dep(). The attacker is on top only for the strike and early follow-through. Drawing only.

### 5. [medium] Damage lands before the blade comes down
- Seen: the foe flinches while a sword is still at head height, then the cut passes through.
- Evidence: the shoulder ends its swing at p=.5 (the hit), but bigArm (2045) delays the elbow by .03 and the wrist by .05. Tip height at .50 against .55: field 124 to 51, leafcutter 90 to 40, stag 121 to 62, major 56 to 9. That is about 3 frames late on a 1.0 s swing.
- Fix: in bigArm replace `p-=lag;` with `p+=(.05-lag)*Math.min(1,Math.max(0,p)/.1);`. The wrist then arrives on the hit frame and the shoulder leads it. Leave KC.impact alone; no combat change.

### 6. [medium] Thrusts have almost no wind-up and no trail
- Seen: worker, fire and bullet look as if they just hold the pole out. Only a slight rock tells you they attacked.
- Evidence: from rest the tip draws back only 29 (worker), 31 (fire) and 39 (bullet). Swings draw back 71 (stag) to 176 (major). The trail in poseBig (2089) is drawn only when w.kind==="swing".
- Fix: in fightSprite, multiply the back term in dx by 1.8 for w.kind==="thrust" (-.14 to -.25). In poseBig, for a thrust with p .36 to .62, stroke one line in #f4ead2 at alpha .45, width 5, from arm(.36).tip to o.tip. Same timing.

### 7. [low] Special shouts are bug bites, not weapon blows
- Seen: a swordsman or spearman lands a special and the game shouts "CHOMP!".
- Evidence: WEAPON (1562) still maps by insect body plan: worker, leafcutter, field, camel, katydid and tworker give "bite", CHOMP!; swallowtail's lance gives BOOM!.
- Fix: in land(), look up a small map by u.sp.id before SPWORD: worker/swallowtail "PIERCE!"; leafcutter/field/camel/katydid/army "SLASH!"; stag/tworker/major "CLEAVE!".

## Working well
- Big swings have real wind-ups (major 176 units back, leafcutter 140, field 119), and the cream trail follows the true tip path.
- Heavy blows rarely cut a wind-up short: 52 of 1,226 swings (4%) in three rounds. KC.stagger .15 is fine.
- A held contact pose (p .5 to .62), then an eased return, gives a readable recovery without freezing the game. Keep it.

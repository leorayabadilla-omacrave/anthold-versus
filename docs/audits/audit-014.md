# Audit 014: Weapon and attack match

## What I looked at
- code.html lines 611-653 (species), 1121-1170 (pickTarget, strike, land, SPWORD), 1247-1254 (stepShots), 1561-1568 (WEAPON), 2561-2563 (dung ball, shots), 2697-2726 (hit effects), 3565 and 3636-3637 (online play), 3760-3772 (hit sounds). Also the weapon animation kind of every knight rig, docs/UNIT-ROLES.md and knights/species-weapons.md.
- Filmstrips, attack: monarch, morpho, hawkmoth, atlas, bombardier, nasute, vinegaroon, swallowtail, rhino, dung, worker, wingedant, alate, killer, emperor. Special: swallowtail, rhino, weta, field, vinegaroon, morpho, nasute, mole, ladybug, carpenter.
- One headless run listing, for all 40 fighting knights: animation, WEAPON kind, hit effect, special word, and the real distance at which each starts attacking a rhino. Distances below are world units; a normal knight is 100 tall.

## Problems, worst first

1. **[high] Shots leave from the boots and every blow bursts on the ankles.** Bows, crossbows, the glue nozzle and the acid siphon are held at chest or head height, but the shot appears at the shooter's feet, and slashes to the chest spark at the enemy's boots.
   - Evidence: line 1147 starts the shot at `posY(u)-6` and line 1165 puts the hit at `posY(t)-8`; posY is the feet. In nasute-attack and vinegaroon-attack the ball starts beside the front boot, about 100 units below the nozzle. In monarch-attack it starts under her feet.
   - Fix (drawing only, no combat change): add `const lift=e=>!e.sp||e.sp.guard?0:isTroop(e.sp)?60*Math.pow(e.sp.size||1,.6):10;`. In strike() give the shot `h:lift(u)+10`; in stepShots() add `s.h=(s.h||0)+(lift(t)-(s.h||0))*.2`; at line 2563 draw at `s.y-(s.h||0)`, and send that same y at line 3636. In land() (line 1165) use `y:posY(t)-Math.max(8,lift(t))` and `ay:posY(u)-Math.max(8,lift(u))`. Leave s.y alone so flight times do not change.

2. **[high] Knights with blades, spears and maces shout CHOMP! and leave bite marks.** WEAPON still describes the old insects (jaws, horns, wings), not the armoured knights.
   - Evidence: 18 of 40 fighters are "bite" (CHOMP!), including the spear, naginata, machete, cleavers, mace, drill lance and mattock (see field-special, ladybug-special). The Swallowtail's lance is "clap" (BOOM!, no drawing of its own). The Rhino's overhead hammer is "toss": LAUNCH! with an upward hook, though the hammer comes down. Line 1161 also turns every shooter over range 40 into VOLLEY!, so glue and acid sprayers never say BLAST! (nasute-special).
   - Fix (drawing, word and sound only): add a table by species and `const HITOF=sp=>sp.bug?WEAPON(sp):KHIT[sp.id]||WEAPON(sp)`, and use HITOF in land(). Leave WEAPON for the insect art.
     - "cut" (word SLASH!): leafcutter, army, horsefly, botfly, field, katydid, camel, mole, stag, bark.
     - "sting" (PIERCE!, already a stab streak): worker, wingedant, alate, swallowtail, housefly, fruitfly, robberfly, carpenter.
     - "kick" (SLAM!, already dust and a thud): rhino, dung, ladybug, kamikaze, tworker, major, bumble.
     - Draw "cut" as one 22 px crescent, add a short hiss for it, and append "cut" to the END of HITK. Pick the word with `kind==="spray"?"BLAST!"`, leaving VOLLEY! for the archers. Keep the toss hop if wanted by testing `u.sp.horn`.

3. **[medium] Six very different ranged weapons fire the same small ball.** Crossbow dart, longbow arrow, hurled dart, prism flash, glue and acid are all one 3.2-radius dot; only the colour changes.
   - Evidence: line 2563; compare the monarch, hawkmoth, atlas and morpho strips.
   - Fix: at line 2563, if the shot is not glue, acid or a nest guard, draw an 18 px shaft with a 5 px point along its direction (s.x-s.px, s.y-s.py). For `s.sp.dazzle` draw a 4-point star, radius 6. For glue and acid draw three droplets (radius 4, 3, 2) trailing 7 px apart. Then drop the "spray" droplets at line 2700 for shooters over range 40: today a second stream leaves the sprayer AFTER the shot has hit (nasute-special). The bombardier keeps them.

4. **[medium] Flying lancers fight from inside their target, so the weapon tip lands behind it.**
   - Evidence: pickTarget line 1125 replaces the body gap with 0 when either side is airborne. Measured start distance against a rhino: flying melee 32-48, walking melee 71-95. In swallowtail, alate, wingedant, killer and carpenter strips the lance, javelin or drill sticks out behind the beetle's back.
   - Fix: for a flying melee attacker use `BODY*.7*((u.sp.size||1)+(e.sp.size||1))` instead of 0 (about 56 against a rhino). COMBAT CHANGE: flyers strike sooner; rerun the balance sim.

5. **[medium] The Bombardier's blunderbuss has no real range.** Marked ranged, it stands toe to toe and is hit by the hammer while spraying.
   - Evidence: it starts attacking at 85, while the Rhino's hammer starts at 91 (bombardier-attack). UNIT-ROLES.md asks for range 55, but the 34 body gap hides that: 55 + 23 + 8 = 86, only 1 unit more.
   - Fix: set range to 80 (starts at about 111, like the nasute's 108). COMBAT CHANGE: above 40 it fires real shots and unitValue raises its price by 1.3; retest, tune with `adj`.

6. **[medium] Three javelin throwers never throw.** Flying Ant, Killer Bee and Alate carry javelins (the Killer Bee has a full quiver) but poke at range 12.
   - Evidence: lines 611-653 and their strips. UNIT-ROLES.md, which says it wins over the game, lists them as ranged 60, 55 and 60.
   - Fix: either set those ranges and `role:"r"`, with the dart from problem 3 (COMBAT AND PRICE CHANGE, full retest), or, with no balance risk, edit UNIT-ROLES.md to call them stabbing javelins. The second is the under-an-hour choice; fix problem 4 first.

7. **[low] The Dung Beetle has two balls, and its "shove" hit does not exist.** He swings a big chained ball while a small striped insect-era ball spins at his feet.
   - Evidence: dung-attack; line 2561 draws BALL for `u.sp.ball`. "shove" has no drawing or sound of its own, and is missing from HITK (line 3565), so online the guest sees a bite (index -1 becomes 0).
   - Fix: line 2561, only draw it when `!hasAnim(u.sp)`. Problem 2's table ("kick") fixes the hit.

## Working well
- Swing, thrust and shoot animations fit the weapon in the hand for almost every knight, and the swing trail follows the real weapon tip.
- Emperor claws with CRUSH! and the stinger pike, honeybee spear and katars with PIERCE! already match.
- Damage lands on the visible strike frame (KC.impact .5), so timing needs no change.

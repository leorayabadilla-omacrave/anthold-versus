# Audit 085: Attack, shooters and sprayers (draw, release, recoil, projectile look and origin)

## What I looked at
- Film: attack strips for hawkmoth, nasute, vinegaroon, monarch, morpho, bombardier; special strips for vinegaroon and hawkmoth.
- code.html 629-655 (stats), 1132-1165 (strike, land), 1247-1254 (stepShots), 1562 (WEAPON), 2051 (bigArm), 2052-2098 (poseBig), 2102-2107 (fightSprite), 2563 (shots), 2697-2716 (hits), 3636, 3867.
- Three headless runs: weapon-tip position through the swing, then before/after strips with trial fixes against a Major Soldier (KIT/tmp/audit-085b.js, audit-085c.js, 085-*.jpg, 085c-*.jpg). Units below are world px; 1 is about 0.63 CSS px on the 844x390 phone.
- Audits 003, 012 and 014 also report shots from the feet. Fix 1 adds the piece I found by testing: a muzzle point per knight.

## Problems, worst first

1. **[high] Every shot comes out of the boots, not the weapon.**
   - Player sees: the gun or bow aims at the chest, then a dot appears at the feet and runs to the enemy's ankles. The knight does not seem to have fired it.
   - Evidence: line 1147 starts the shot at `posY(u)-6` and 1248 aims at `posY(t)-6`; posY is the feet. Read off my strips, the real muzzles are higher: Vinegaroon siphon about 130, Nasute nozzle about 108, Hawk Moth hand about 135, Monarch bow about 78. The puff (1147) is at the feet too. Shots also draw before `flush(main)` (3867), so knights cover them: in my first trial, shots raised to the bow or sceptre vanished behind the wings.
   - Fix (drawing only, no combat change): add `MUZ={monarch:[45,78],morpho:[70,45],hawkmoth:[50,135],nasute:[38,108],vinegaroon:[57,130],bombardier:[52,78]}` and
     `shotXY=s=>{const m=s.src&&MUZ[s.sp.id];if(!m)return[s.x,s.y];s.D0??=Math.max(1,Math.abs(s.t.x-s.x));const q=Math.min(1,Math.abs(s.t.x-s.x)/s.D0);return[s.x+s.src.dir*(m[0]-8)*q,s.y-(s.t.sp?44:0)*(1-q)-(m[1]-6)*q];}`.
     Move the 2563 loop into `drawOver()` before the hits, and draw at `shotXY(s)`. Send the same position at 3636 for online guests. Start the puff at the muzzle. I tried this path with the Monarch and Hawk Moth (085c, lower rows): the shot leaves the weapon and lands on the body.

2. **[high] Every projectile is the same small dot.**
   - Player sees: bolt, atlatl dart, sceptre light, glue and acid all look like one ball bearing.
   - Evidence: line 2563 draws `arc(...,3.2)` for all, about 4 CSS px across; only the colour changes. The three butterflies share an INK dot, and the approved weapons are a crossbow, an atlatl and a prism sceptre.
   - Fix, in the moved loop, turned along the flight path. Monarch and Hawk Moth: shaft 26 long (34 for the Hawk Moth), 6 px BONE under 3 px INK, with an 11 px TEAMC tip; this read clearly in 085c. Morpho: a 4-point star, radius 8, light blue with a BONE core. Nasute: BONE blob, radius 6, plus two drops of 4 and 3 trailing 8 px apart. Vinegaroon: five drops, radius 5 down to 2, 7 px apart.

3. **[high] The Hawk Moth throws at the ground, not at the enemy.**
   - Player sees: a big overarm swing whose dart points straight down at release, then folds back over its helmet.
   - Evidence: hawkmoth-attack frames 9-13; 085-hawkmoth top row, frame 4. The tip drops from height 156 (p .34) to 32 (p .5, the release). Its release pose is shoulder 2.39 rad (137 degrees), elbow -0.73, wrist -1.24.
   - Fix (drawing only): in WALK_RIG (versus.html), `hawkmoth.m.f` becomes `[1.15,-.35,-.35,0]`. Tested: the tip is at height 80 at release and the dart points forward and down at the target (085c-hawkmoth, lower row). Make the same change to `hawkmoth.m.f` in tools/rig/big.json, or the next export undoes it.

4. **[medium] Gunners do not visibly aim, and recoil starts before the shot.**
   - Player sees: Nasute, Vinegaroon and Monarch stand still for half the attack, then twitch slightly early.
   - Evidence: in nasute-attack, frames 1-8 look identical. From p 0 to .34 the Nasute's weapon tip moves 2 px and the Monarch's 3 by 8. `bigArm` then moves to the recoil pose from p .34 to .5, but the shot leaves at .5: the Nasute's tip has already slid back 6 of its 15 px. `fightSprite` sets `back=0` for shooters.
   - Fix (drawing only): in poseBig, call `arm(w.kind==="shot"&&f.p<.5?f.p*.68:f.p,true)`; in fightSprite use `back=shot?.5*back0:back0`. Tested: the Nasute holds aim at 29 until .5, then kicks to 14 in one step. The lean stays small, so this mainly fixes timing.

5. **[medium] The Bombardier's gun never visibly fires.**
   - Player sees: the barrel twitches while a thin string of white dots hops between two pairs of boots. The card says "Sprays boiling acid".
   - Evidence: range 34 is below the `>40` test (1147), so there is no shot. `land()` sets the spray start at `u.x+dir*14, posY-8` (1165), but the muzzle is about 52 forward and 78 up. The drops are radius 1.6 to 2.8 (2701). See bombardier-attack, lower frames 2-4.
   - Fix (drawing only): at 1165, for `u.sp.id==="bombardier"`, use `ax:u.x+u.dir*52, ay:posY(u)-78`. For spray hits by troops, set `y:posY(t)-44`. In the 2700 spray branch, draw drops of radius `3+i*.4` in a cone (y offset `(i%3-1)*10*s`) and add a 10 px BONE flash at the muzzle for the first 4 ticks. For Nasute and Vinegaroon skip these arcs: their shot has already arrived, so it is a second spray from the feet. Raising its range instead would be a combat change needing a retest.

6. **[low] Acid is painted in the enemy's team colour.**
   - Player sees: a blue-ringed Vinegaroon fires a red dot, and red otherwise means "them".
   - Evidence: 2563 uses EMBER (#cf3d26) for `shred` and `splash`; 1546 sets the enemy team to the same EMBER. Visible in vinegaroon-attack, lower frames 2-3.
   - Fix: use acid yellow-green `#b7cf3a` with an INK edge for both teams.

7. **[low] Gunners hop for their special, but fire after landing.**
   - Player sees: the Vinegaroon floats up, comes down, and only then shoots. The jump has nothing to do with the shot.
   - Evidence: vinegaroon-special frames 4-8 are airborne and the shot shows in frame 10. In 2107 `up` peaks at p .33 and is 0 by .5.
   - Fix (drawing only): in 2107 change `k>1&&!air` to `k>1&&!air&&!shot`. The gold charge-up and the stronger lean remain.

## Working well
- Release timing is right: the shot spawns on the impact tick (p .5), and damage waits until it arrives.
- The Monarch's crossbow stays level and pointed at the foe, with both hands on it.
- The Morpho's sceptre swing has a clear wind-up and strike. It only needs light coming from its head.

# Audit 006: do the Scorpion knights in game live up to scorpions-knight.jpg?

Short answer: standing and fighting, yes in costume and colour. On the march, no: a second, rougher set of upper bodies is used there, with different weapons, colours and holes. The tail also points the wrong way in fights.

## What I looked at
- knights/final/scorpions-knight.jpg; film strips deathstalker/bark/emperor/vinegaroon attack and pseudo walk; arena6-scorpions-v-bees.png.
- code.html 2004-2137 (WALK_SIDE, poseBig, fightSprite), tools/rig/export_side.py, side.json, big.json.
- Three headless runs: all five knights close up in six poses, all five in a row on the field at 3x density (march and fight), and a trial of the tail fix. Pixel measurements were made on the art embedded in versus.html.

## Problems, worst first

1. [high] **The Emperor's and Deathstalker's tails point away from the enemy, and every sting whips backwards.**
   - Seen: on the march the stinger hangs forward over the head, as on the sheet. When they square up it flips to hang behind them. On the blow it swings further back.
   - Evidence: emperor-attack.jpg frame 1 against frame 2; deathstalker-attack.jpg, all frames. Their fight tail roots are at x = +19.9 and +23.9 (front side), the Bark's at -18.7. In poseBig the tail angle is `+.3*back-.42*thr`; negative turns it away from the foe, so the Bark's strike is backwards too.
   - Fix: in poseBig, for scorpions other than the Vinegaroon, use `-.3*back+.35*thr`. Where `w.tail[0]>0`, draw the tail with `sx=-1` from a root at `[-w.tail[0], w.tail[1]]`. I tried this: both tails arc over the head and sting forward. The Deathstalker's root then shows a small gap beside the hood, so start its x at about -14, not -23.9. Drawing only, no combat numbers.

2. [high] **The Deathstalker marches with a spear and fights with wrist blades.**
   - Seen: a long spear in the front hand, about half the picture's width, vanishes the moment it fights. A stray dark spike also floats behind the rear shoulder.
   - Evidence: march and fight poses side by side; WALK_SIDE.deathstalker is 385 px wide against 250 for the Emperor. docs/UNIT-ROLES.md says "Venom katars". The spear is in the source walk picture; side.json `arm` lists it as `[1,100,168,222,146]`.
   - Fix: in side.json (256 px coordinates) add `drop` outlines round the shaft past the hand (about x 143-224, y 140-172) and round the spike (about x 50-62, y 99-128). Add an `ink` line `[140,165,165,177,5]` as the short blade, and change the held item to `[1,140,165,165,177]`. Rerun export_side.py for deathstalker, check the preview.

3. [high] **Bark and Pseudoscorpion change colour between marching and fighting.**
   - Seen: near-black maroon chest, head and claws on bright rust legs while marching; the whole knight turns bright rust when it fights.
   - Evidence: middle brightness of the painted armour, march against fight: Bark 0.25 / 0.59, Pseudo 0.29 / 0.55. The others nearly match (Vinegaroon 0.47 / 0.51, Deathstalker 0.44 / 0.50, Emperor 0.49 / 0.50).
   - Likely cause: their source art is very dark purple, and recolor() ignores paint below brightness .16 and only ramps in from .08.
   - Fix: for these two only, lower the gate in `n` from .16 to .06 and the ramp from `(v-.08)/.1` to `(v-.03)/.05`. Rerun, and aim for a middle brightness within .08 of the fight art.

4. [medium] **The marching Pseudoscorpion has see-through holes in both claws and a yellow rope.**
   - Seen: the ground shows through a ragged patch in the middle of each claw, the knight's main feature. The rope is mustard on the march, rust in the fight.
   - Evidence: pseudo-walk.jpg, all 16 frames. Two fully transparent holes in WALK_SIDE.pseudo: 383 px (24x22) and 368 px (28x17).
   - Fix: in load(), for pseudo, set alpha to 255 and paint the median claw colour inside two outlines (about x 33-57, y 133-157 and x 208-231, y 144-159). In recolor(), limit the hue carry-over: `.35*np.clip(dh,-30,30)`; the rope's large hue difference is what turns it yellow.

5. [medium] **The marching Emperor loses his skirt plates and open claws.**
   - Seen: the sheet has layered rust hip plates and wide open, toothed pincers. On the march the waist ends in a small black point above a round black pelvis, so the upper body looks set on top of the legs. The claws are shut lumps.
   - Evidence: emperor march against stand, close up; the lower edge of WALK_SIDE.emperor is two scooped arcs left by the leg cut. Bark and Deathstalker show the same scoops less strongly.
   - Fix: add a `keep` outline for emperor in side.json over the hip plates (about x 95-162, y 138-166) so the leg cut spares them. Leave the claw shape alone unless the fight claws can be reused later.

6. [low] **Ragged outlines on the march art.**
   - Seen: on a 3x phone the claws, tails and hose have stair-stepped edges; the fight art beside them is clean.
   - Evidence: the march bodies come from 256 px frames; the Emperor stands about 355 real px tall at 3x density. Clearest on the Pseudo's claws and the Bark's tail.
   - Fix: in export_side.py load(), widen the alpha blur from `U*.45` to `U*.8` for the five scorpions, and check thin parts (hose, venom drips) survive.

Problems 2 to 6 need one export_side.py run, then build-app.py so the phone app gets the same art. The outline numbers are read off the pictures; check them in the preview.

## Working well
- The fight art is faithful: rust and black plates, cream rims, ringed joints, grille faceguard, three eye studs. Its joints stay closed through wind-up and blow.
- Five clear silhouettes in one palette: big claws, sickles, sprayer and whip, hood and long tail, pincers with tall tail.
- Human legs and boots throughout, and the size order (Pseudo smallest, Emperor and Deathstalker tallest) reads at game size.

# Audit 007: Do the bee knights in game live up to bees-knight.jpg?

Verdict: mostly yes from the front. The helmet, crest, belt, gold and hatching carry over. What lets them down is broken cut-outs, borrowed boots and side paintings that do not match the front art.

## What I looked at
- knights/final/bees-knight.jpg; films for honeybee, killer, forager and carpenter (attack, walk, death where relevant); arena3-bees-v-termites.png.
- Two headless runs: all five bees in march, stance, blow and flight poses, close up and on the field. Pictures: KIT\tmp\audit-007-side / fight / blow / fly / closea / closeb / game8 / game150 / bumble-attack .png (KIT is the audit kit folder). There is no bumblebee film in the library, so I made my own.
- code.html 1010-1017, 1208, 2037-2129, 2524-2529; tools/rig/export_big.py, export_side.py, big.json, side.json.
- Drawn height at 844x390: honeybee 92 px, killer 86, forager 83, carpenter 100, bumblebee 108. No change asked for.

## Problems, worst first
1. **[high] The honeybee, the colony's signature knight, has torn wings.** The left wing has an open hole, a ragged lower half and a loose gold loop dangling beside the shield. The right lower wing ends in a jagged diagonal cut. The sheet has four clean, full wings.
   - Evidence: audit-007-closea.png (top left), visible at game size in audit-007-game8.png. In the atlas (closeb.png, top left) the loop is baked into the "body" piece. In big.json the honeybee is the only bee without `fillc` on its wings.
   - Fix: in big.json give honeybee wing 0 `"sheet":"forager"`, the forager's wing 0 `cut`, `"pa":[560,225]`, `"fillc":[250,238,200]`, keep `at` [402,150], start with `"k":0.6`; make wing 1 `{"from":0,"at":[285,180],"beat":[0.3,-0.4,-0.12]}`. Add a `drop` outline around the loop. Rerun export_big.py for the honeybee, then check fight and flight poses.

2. **[high] The carpenter bee has a flat black slab for a stomach when it strikes.** When the arms lift the drill, a plain black five-sided patch shows from belt to thighs, with half the belt cut away.
   - Evidence: audit-007-closea.png and blow.png (carpenter); carpenter-attack.jpg, frame 9. The patch is the `heal` polygon in big.json ([410,290] to [400,500]), filled with plain INK at export_big.py line 60.
   - Fix: after that line add `for p,col in c.get("over",[]): body=over(body,flat(poly(p),col))`. Give the carpenter two gold belt bands, about 12 px high, finishing the belt across the patch, and three thin gold skirt-plate edges below, colour [225,165,60].

3. **[medium] The dead carpenter's drill is sliced off in a straight line.** As it falls, the underside of the drill ends in a ruler-straight edge and stays like that until the body fades.
   - Evidence: carpenter-death.jpg, frames 4 to 16. fallSprite (about 2114) draws on a 194-high canvas with `pad:18`; the thick drill hangs below that. The drop maths in poseBig aims the weapon's centre line 4 units above ground and ignores thickness.
   - Fix: in poseBig's `f.drop` line change `(-s[1]-4)/n` to `(-s[1]-(w.of===2&&w.kind==="thrust"?22:4))/n`. If a sliver is still cut, use canvas height 214 and `pad:38`, and change the matching `16*WALK_R` at line 2524 to `36*WALK_R`. Tune the 22 by eye. Drawing only, no combat numbers.

4. **[medium] The bumblebee and forager carry different gear side-on than from the front.** The bumblebee's fur collar and cuffs turn into smooth bands, and its staff, chain and lantern become a ball stuck to one fist. The forager's big curved sickle becomes a short knife and its pollen bag vanishes. The forager works on the ground, so in battle you mostly see the wrong version.
   - Evidence: audit-007-side.png against fight.png. fightSprite sets `vw` to 0 for grounded, idle knights, which selects WALK_SIDE.
   - Fix: in fightSprite change `side:1` to `side:u.sp.id!=="bumble"&&u.sp.id!=="forager"`. Both then keep the live front art on the ground, as they already do in the air. Check their march for foot sliding and arm swing afterwards.

5. **[medium] All five bees wear chunky ant work boots.** The sheet shows slim, pointed armoured boots. In game each boot is a blocky black lump with a heel and treads, and a few dark red pixels at the cuff. In flight both hang in plain view.
   - Evidence: big.json `leg.boot` is `"sheet":"ants"` for all five bees; closeb.png shows the red cuff; closea.png the blocky shape.
   - Fix: cut the pointed boot from the bees sheet (the lower, right-hand leg is clearest), set `"sheet":"bees"` with new `cut`, `a` and `sole` for the five bees, scale `k` to today's boot height, rerun the export. If the bee boot will not sit flat, keep the ant boot, trim the heel and toe to a point and move the top of the cut 6 px down to lose the red.

6. **[medium] The forager disappears against its own hive.** It stands in front of the gold nest and banner, gold and black on gold and black, with no team ring.
   - Evidence: forager-walk.jpg, audit-007-game150.png. Line 1017 puts `home` 20 to 60 units from the nest centre, but the nest reaches about 122 (256 x 0.95 / 2). Line 2539's ring is for `isTroop`, which leaves foragers out.
   - Fix: draw the ring when `isTroop(u.sp)||u.sp.forage`, and set home to `dir*(130+Math.random()*30)`. The home change can expose foragers to attack sooner, so it needs a balance retest; the ring alone does not.

7. **[low] Small seams and scraps around the shoulders.** Background shows through a thin slit between chin and shoulder on the honeybee and carpenter. The killer bee has cream wing scraps beside its right antenna and a chewed-looking right shoulder plate.
   - Evidence: audit-007-closea.png at 2.4x; hard to see at 90 px.
   - Fix: in export_big.py change `c["neck"][1] - 14` to `- 40` for bees so the collar runs on behind the head. Pull the killer's `head` outline in around [588,140] to [619,140].

## Working well
- Helmet, amber visor, white grille and ball antennae match the sheet on every bee, from both views.
- Colour is faithful: game gold averages about (214,167,65) on the honeybee against (205,157,53) on the sheet. The small lift helps it read on the field.
- The five silhouettes are easy to tell apart at about 90 px: shield and stinger, quiver, sickle, drill, furry bulk. Keep these front designs.

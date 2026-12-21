# Audit 022: Crowd legibility, 6 to 12 knights bunched together

Short verdict: the file that spread() builds does its job for bodies. In real matches a knight in a crowd is typically about 80% visible. What turns to noise is the contact point, where both teams stand inside each other, and the health bars, which are painted under the knights.

## What I looked at
- Images: battle-crowd-133s, battle-overtime, tmp\a010-crowd; own before/after shots tmp\audit-022-*.png and tmp\audit-022b-*.png.
- code.html 1056-1060, 1519, 1546-1553, 2253-2255, 2527-2563, 2689-2725, 3701, 3836-3846, 3853-3870.
- Two headless runs of real auto-played matches at 844x390, double sharpness. A look every 4 game seconds, 335 looks: 253 had 6 or more knights within 260 field units; biggest clump 19. For up to 5 crowded moments per match I measured, pixel by pixel, how much of each knight other knights cover (216 and 229 knights), then redrew the same moment with the changes below. Percentages are for crowded moments only, and the two runs are different matches.

## Problems, worst first
1. **[high] Health bars, stars, chevrons and role marks are painted behind the knights.**
   - Seen: in a crowd many knights seem to have no health bar, or half of one, so you cannot see who is about to fall.
   - Evidence: draw() paints the bar straight away (2552-2555), but sprite2() (2254) only queues the knight; frame() (3867) paints the whole queue afterwards. So every knight covers every bar. 86 of 220 bars (39%) were at least half covered. In audit-022-ants9-now.png the big Major has no bar at all; in audit-022-ants9-fix.png it does.
   - Fix: in draw(), wrap lines 2552-2555 as `MARKS.push(()=>{...})` (new `let MARKS=[]` beside spriteQ), and at the start of drawOver() run `for(const f of MARKS)f();MARKS=[];`. Prototyped and it works. Bars can still touch each other.
2. **[high] The two front lines stand inside each other.**
   - Seen: at the point where the fight is decided, two or three knights from both teams make one tangle of limbs.
   - Evidence: spread() (3842-3845) files each team separately and never looks at the other. Example: Camel Cricket at 648 and Killer Bee at 683, 35 units apart, with file steps of 66 for one body; they were 52% and 49% visible.
   - Fix: in spread(), find both teams' front knights; if the fronts are under 80 units apart, shift each whole file back by half of the shortfall before filing. Tested with fix 3: worst tenth of knights 36% to 57% visible, knights under 30% visible 6% to 0%, hidden heads (under 25% visible) 8% to 3%. Drawing only, no combat numbers. Check that short weapons still appear to touch.
3. **[medium] Draw order is accidental and the ranks are switched off.**
   - Seen: a big knight can stand right in front of a small one, and all feet and rings sit on one line.
   - Evidence: the sort at 2527 uses dep(), equal for all walkers, because update() (1519) and 3701 always set u.ly and so skip the rank offset in laneY (1549). Audit 010 found this too. In real matches it matters less than in its staged pile: alone it takes knights under 30% visible from 4% to 2%.
   - Fix: change only the drawing helper, so shots and targeting stay put: line 1552 `dep=u=>laneY(u)+(u.sp&&!u.sp.fly&&!u.isWall?((u.id*7)%5-2)*5:0)`, and move the offset out of laneY. Sort at 2527: `(b.sp.size||1)-(a.sp.size||1)||dep(a)-dep(b)`. Offsets of 9 instead of 5 gained almost nothing more.
4. **[medium] Knights are drawn far from where they really are, and blows land in empty space or on somebody else.**
   - Seen: fighters at the back swing at nothing, while their hits and numbers appear at the front.
   - Evidence: 37% of crowded knights were drawn over 100 units (63 px) from their real spot; worst 345 (217 px). In one fight a Robber Fly at 1067 was drawn at 627. Damage and hit marks use the real spot (the note at 3843 admits "a body or two").
   - Fix: where a blow on a knight adds to R.pops and R.hits (1161 and 1165), use `t.x+(t.sx||0)` instead of `t.x`, so the mark lands on the knight you see. Drawing only. Not tested; it does not move the attacker. Do not fold the file into two rows: I tested it, the shift fell (37% to 10% over 100 units) but visibility fell from 80% to 59%.
5. **[medium] File spacing ignores merged and veteran size.**
   - Seen: a two-star veteran's shield or shoulders swallow the knight behind (the Major in audit-022b-ants5-now.png).
   - Evidence: the step is 66 x size^0.6 (3845), but draw() also scales by 1.18 for veterans and 1.15 for two stars, so up to 36% bigger on the same step.
   - Fix: in spread(), multiply gap by `(u.vet?VET.scale:1)*(u.star>1?1+.15*(u.star-1):1)`. Not tested alone. Widening every step to 90 raised typical visibility from 83% to 91%, but makes problem 4 worse, so widen only the big ones.
6. **[low] Role marks are too small to survive a crowd.**
   - Seen: tiny blue and red specks floating between antennae; in a pile you cannot tell whose they are.
   - Evidence: 12-unit type (2553) at the measured scale 0.63 is 7.6 px, at 85% strength, with no outline.
   - Fix: draw the mark only when `!u.atk&&R.t-(u.engT??-9)>.5` (marching, when choosing a counter matters), with a 3-unit INK outline at full strength. Fewer marks in the pile, clearer ones outside it.

## Working well
- Filing back in spread() is the right idea: keep one file and the 66 step.
- No dimming needed. Pale hit flashes affect only 3.5% of knights per frame (two or more at once in 4% of frames), with about one damage number on screen. Dimming the rear would hide team colours for little gain.
- Team rings plus team-coloured bars, with no halo round the knights, keep the art clean.

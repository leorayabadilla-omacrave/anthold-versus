# Audit 010: Telling species apart at a glance inside one colony (crickets, scorpions, bees, termites)

Short verdict: standing alone, nearly every species has a clear shape of its own. The trouble starts when they stand together, which is most of a fight, because small knights vanish behind big ones.

## What I looked at
- Colour sheets for the four colonies; arena2, arena3; film strips field-walk, major-walk, deathstalker-attack.
- code.html 600-700, 1056-1060, 1236, 1519, 1546-1552, 2005-2137, 2515-2565, 2762-2785, 3701, and the card CSS at 48, 287, 381, 390, 417.
- Headless runs at 844x390: all 20 species as colour and black shapes, marching and fighting; pairwise overlap of shapes (1.00 = identical); all their cards; and a staged crowd of one of each species (no foragers) against one enemy, measuring how much of each knight stays visible. The crowd is a worst case, not an average match.

## Problems, worst first
1. **[critical] In a mixed crowd the small knights disappear behind the big ones.**
   - Seen: one clump with one face on top. You cannot tell if a Bark Scorpion or a Worker Termite is in there.
   - Evidence: share of body visible: Bark 8%, Pseudoscorpion 9%, Worker Termite 8%, Honeybee 10%, Carpenter 12%, Nasute 17%; Emperor 88%, Weta 95%. The draw loop (draw(), "back ranks first") sorts only by dep(u), which is equal for everybody (see 2), so whoever hatched last covers the rest.
   - Fix: draw big knights first: `.sort((a,b)=>(b.sp.size||1)-(a.sp.size||1)||dep(a)-dep(b))`. Measured together with fix 2: Bark 8 to 65%, Pseudoscorpion 9 to 100%, Honeybee 10 to 35%, Carpenter 12 to 42%, Nasute 17 to 57%, Worker Termite 8 to 17%. The Emperor drops to 20%, but it is taller, so its head and tail still show. Drawing only.
2. **[high] The "crowds stand in ranks" stagger never runs.**
   - Seen: all walkers stand on one line, feet and rings on top of each other.
   - Evidence: laneY (1549) is `u.ly ?? (lane + rank offset)`. update() (1519) and the second unit loop (3701) always set u.ly to the plain lane, so the offset is skipped. In the crowd run every walker above ground had laneY -40, though their intended offsets ran from -10 to +10.
   - Fix: line 1549: `laneY=u=>(u.ly??LANE_DY[u.lane??2])+(u.sp&&!u.sp.fly&&!u.isWall?((u.id*7)%5-2)*5:0)`. Use it with fix 1: alone it barely helps (worst case 8 to 14% for scorpions, no gain for termites). Position on screen only; check that shots still start at the weapon.
3. **[medium] Merged and veteran knights grow into the size of another species.**
   - Seen: size stops meaning "heavy species".
   - Evidence: marching Camel Cricket is 103 px tall, Giant Weta 109. A merged Camel (x1.15) is about 118, and a merged veteran (x1.15 x1.18) about 140 (calculated).
   - Fix: VET.scale (1084) 1.18 to 1.05, and `.15*(star-1)` to `.05*(star-1)` in fallen() and both places in draw(). Stars and gold chevrons already mark them. Drawing only.
4. **[medium] Nasute Soldier and Kamikaze Termite are the closest pair, and one is ranged while the other explodes.**
   - Seen: two stocky tan knights of the same height with a lump on the back.
   - Evidence: shape overlap 0.62 marching and 0.67 fighting, the highest of all 40 pairs; 91 and 93 px tall. In the fighting stance the Nasute's gun lies across its chest, making it the narrowest knight (51 px).
   - Fix: turn the Nasute's resting arm so the gun points forward past the body: WALK_RIG.nasute.m.r[0], try steps of 0.15 rad until the shape is at least 75 px wide. Not tested; check the glue shot still leaves the barrel.
5. **[medium] The Major Soldier loses its best mark, the tower shield, while marching.**
   - Seen: a pale knight with a pick walks in; at the first blow it becomes a dark knight behind a huge black shield.
   - Evidence: 94 px wide marching, 150 px fighting; drawn area 4447 to 8276 px. The side-on painting has no shield (major-walk.jpg). The Field Cricket similarly shows only a sword hilt on the march (field-walk.jpg).
   - Fix: in poseBig, add `&&id!=="major"` to the `sd=` test so it marches with the jointed drawing, shield on. Not tested; compare its walk before keeping it.
6. **[medium] Cards make every species the same size and fade the ones you are saving for.**
   - Seen: the 2-food Pseudoscorpion looks as big as the 8-food Emperor. Unaffordable cards are pale grey ghosts, and "Next" is a tiny figure.
   - Evidence: on the field Emperor is 129 px and Pseudoscorpion 67 (1.9 times); on cards 0.78 and 0.66 of the picture height (1.2 times). Line 417 fades the art to 60% and line 287 cuts colour to 55%. The Next figure is about 22 px tall in a 40 px box.
   - Fix: in renderHand set `--sz` on the image to (size / biggest size in the colony)^0.6 and use `transform:scale(calc(1.2*var(--sz,1)))` at 381. Take `.cart` out of the 417 rule. For Next, use `object-fit:cover;object-position:50% 100%`.
7. **[low] The role mark over the head cannot separate colony mates.**
   - Evidence: all 5 crickets show the same square and 4 of 5 scorpions too. It is a 12-unit glyph at 0.63 scale, about 7.6 px, in blue at 85% opacity.
   - Fix: hide it unless it says something: draw it only for ranged knights, at 16 units and full opacity. Cards already name the role.

## Working well
- The shapes themselves. Apart from the pair in 4, no two species in these colonies overlap more than 0.61. Hunchback, mole claws, tail whip, hood, honey flail and drill tail all read at 100 px. No redraw needed.
- Scorpion sizes: 67 px to 129 px makes the cheap and the costly one obvious.
- Colour is almost the same inside a colony (average scorpion colours differ by 5 to 30 out of 441). That is right: colour says the colony, shape says the species. Do not recolour.

# Audit 011: Friend or foe in a mirror-like fight

## What I looked at
- Shots: battle-60s, battle-merge-hand, arena7-flies-v-ants. Code: 898-900, 1147-1165, 1519, 1546-1552, 1570-1577, 2137-2141, 2321, 2394-2567, 2690-2720, 3611, 3701, 3843-3847.
- Three headless runs at 844x390, 2x: true mirrors (ants, flies, butterflies) and beetles v ants; 45 one-second samples each of an ants mirror and a butterflies mirror; a picture of all 8 wave insects in both team versions.
- One run of a scratch copy with fixes 2, 3 and 4 in it (repo untouched). Marks and rings read clearly better; ring contact between sides did not drop.
- How often: a bot never picks your class (0 of 400 `newMatch` calls). A true mirror only happens against a friend (`netMatch` has no same-class block). The colour clash in problem 1 happens in every Ants or Butterflies match.

## Problems, worst first
1. **[high] Your own free insects wear the enemy's colour.** Red means "enemy", but your wave insects are black and red, and your butterflies are mostly red.
   Evidence: `setTeam` (1576) and `bugSprite` (2141) swap ink and ember, with no blue at all. Share of red pixels, yours v theirs: butterflies 58% v 32% (backwards), termites 41% v 50%, flies 38% v 55%. They also get no foot ring, because `isTroop` (1547) leaves out `sp.bug`.
   Fix: in `setTeam`, team 0 gets `EMB="#2f78d6", EMBD="#1f4f96"`; in the `SPECIES_MODEL` line of `bugSprite`, pass `team?INKC:TEAMC[0]` to `offRegister`. In the ring line (2546) use `if(isTroop(u.sp)||u.sp.bug)`. Drawing only.
2. **[high] The mark over each head is too small to tell sides apart.** A healthy knight shows no bar, only a tiny coloured square, triangle or dot.
   Evidence: line 2553 draws it at 12px x scale 0.63 = 7.6 screen px, 85% opaque, no outline, 16 units off to one side. 393 of 651 knight samples (60%) were at full health, so had no bar. In the butterflies mirror the marks vanish into wings and night sky.
   Fix: font 700 20px (12.6 screen px), `globalAlpha=1`, a 4-wide BONE outline (`strokeText`) under the team colour, centred over the helmet at full health (offset 25 beside a bar). Tried in the scratch copy: marks readable at once. For wave insects keep 12px, or their marks run together.
3. **[high] Foot rings barely show against the ground, and Ants and Butterflies cancel them out.** Ant armour red (#cf3d26, 2742) is exactly the enemy red; butterfly blue (#2a62c9, 2744) is almost your blue. An Ants player sees red knights that are friends.
   Evidence: ring contrast against floor is 1.5 to 1.9:1 (blue 1.57, red 1.73 on sand; 1.66 and 1.51 on the deck), against a usual 3:1 target. Blue v red differ only 1.1:1 in brightness. The line is 2.5 units = 1.6 screen px.
   Fix: line 2546, stroke INK at `lineWidth=6` first, then TEAMC at 3.5; fill alpha .3 to .45. Add shape as well as colour: a small filled TEAMC triangle with INK edge on the ring's front rim at `u.x+u.dir*rx`, pointing `u.dir`, 9 units long. Do not recolour the knights.
4. **[medium] All rings sit on one line, so opposing rings merge in a clash.** The depth step meant to separate walkers never runs.
   Evidence: `laneY` (1549) has a per-walker offset, but 1519 sets `u.ly` to `LANE_DY` first; every unit in every sample was at depth -40. In the ants mirror 40 of 283 knight samples (14%) had a ring touching an enemy ring; butterflies 15 of 368 (4%).
   Fix: in 1519 and the guest copy 3701 use `const L=LANE_DY[u.lane??2]+(u.team?-7:7)`. Your side stands 14 units (9 screen px) nearer, one full ring height, and is drawn in front. `posY` also uses it, so do a quick balance retest; damage formulas are not touched.
5. **[medium] When bodies turn to fight, facing stops helping.** Marching knights face their way, but fighters square up to a near front view, so two armies become one mass.
   Evidence: `u.vw` goes to 1 when fighting (2113). In the flies mirror at 0:42 seven enemy fighters read as one black mass at your nest. `spread()` (3843) files each side but ignores the other.
   Fix: keep the poses. The triangle in problem 3 gives a facing cue that survives the turn. In 2552 also draw the bar for full-health troops when `R.t-(u.engT??-9)<.15`, so each fighter has a full blue or red bar.
6. **[medium] Shots and hit bursts use other colour codes.** Your side is blue on bars and rings but black in hit bursts, shockwaves and death splats; shots are coloured by type, not side.
   Evidence: 2521 (splat) and 2698 (burst) use `team?EMBER:INK`. The shot loop (2563) uses EMBER for any `splash` or `shred` shot, so your own Bombardier fires "enemy red".
   Fix: `TEAMC[f.team||0]` in 2521, `TEAMC[k.team?1:0]` for `col` in 2698, `TEAMC[w.team?1:0]` in the waves loop (2720). For shots keep the fill and stroke the trail and rim in `TEAMC[s.team]`. Online, `netApply` (3688) must also set `team`; the snapshot does not carry it, so guess from `vx<0?1:0`.
7. **[low] In a true mirror both nests, banners and shields are identical.** Only the small captions, both the same ink, tell them apart.
   Evidence: flies and ants mirror shots; captions use `fillStyle=INK` for both in `bake()` (2409, 2481).
   Fix: fill the two captions with TEAMC[i] over the PAPER outline, and tint the top 10 units of each sigil pole (150 tall, in `draw()`) with a TEAMC[i] pennant.

## Working well
- Blue is always you and always on the left, top bars included, and online guests get the mirrored view too.
- Marching knights really do face their way, and no friend was found past an enemy in 12 crowd samples.
- `spread()` keeps opposing rings apart most of the time (86% ants, 96% butterflies). Keep it. Also keep the "no halo round the knight" choice: it protects the art.

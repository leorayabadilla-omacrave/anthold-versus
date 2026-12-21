# Audit 060: Colour-blind play (team colours, bars, poor and ready states, role glyphs)

## What I looked at
- code.html 9-34, 280-290, 400-480 (CSS); 942 (role glyphs); 1546 (TEAMC); 2511-2564 draw(); 2690-2729 drawOver(); 2834-2847 hud(); 2872-2876 menu.
- battle-30s, battle-crowd-133s, battle-merge-hand, battle-placing, menu-picked, and the eight arena shots.
- One run: ants v ants (possible online; the bot never picks your colony), plus the dock at 0, 6 and 10 food.
- I passed the shots and hex values through the Machado 2009 full-strength matrices for protan, deutan (red-green) and tritan (blue-yellow). "CR" is contrast ratio, "dE" is CIE76 colour distance; under about 15 is hard to tell at a glance. This is simulation, not a test with colour-blind players.

## Problems, worst first
1. **[high] The enemy ring melts into the ground for red-green players.** Blue rings stay clear; red ones turn the same olive as the path.
   - Evidence: `#cf3d26` against the median ground, arena5 shot (termites v crickets): CR 1.23 in normal sight, 1.00 and dE 6 for protan. Across the eight shots enemy-red dE is 17-38 elsewhere for protan, against 73-103 for blue. In the ants mirror run the deutan red ring is nearly gone on the wooden deck.
   - Fix: in draw(), the ring line (2546), stroke INK at `lineWidth=5` first, then TEAMC at 2.5. Drawing only.

2. **[high] Team is told by hue alone, at equal brightness.** Ring, unit bar and role mark have the same shape on both sides. Facing helps, but not in a tangle, and in an online mirror match the knights are identical too.
   - Evidence: TEAMC blue v red is CR 1.10 (1.16 deutan, 1.23 tritan). The hues do stay apart in all three types (dE 88 or more), so this bites hardest in greyscale, glare and total colour blindness.
   - Fix: give the enemy a second cue. Line 2546: `ctx.setLineDash(u.team?[7,5]:[])` for the coloured stroke only, then reset with `[]`. The ink under-stroke from problem 1 stays solid. Line 2552: drain enemy bars toward the right, like the top bar already does: fill x = `u.x+bw/2-w` when `u.team`, with `w=bw*Math.max(0,u.hp/u.maxHp)`.

3. **[medium] Role marks are shaped well but too faint to use.** The square, triangle and circle are a colour-free code, yet in play they are specks beside the bar.
   - Evidence: line 2553 draws a 12-unit glyph at .85 alpha with no outline; at scale 0.63 that is 7.6 px type, the square about 3 px. In the mirror shot, enemy marks on red armour cannot be read in any simulation.
   - Fix: line 2553: font 18px, `globalAlpha=1`, `lineJoin="round"`, and `strokeText` in INK at `lineWidth=4` before `fillText`; fill BONE instead of TEAMC, since ring and bar already carry the team. Move the x offset from 23 to 27 when the bar shows.

4. **[medium] Blows and deaths use another colour code.** You are blue on rings and bars, but your hits, splats and shockwaves are black; theirs are red.
   - Evidence: lines 2521, 2698 and 2720 use `team?EMBER:INK`. For protans red on ink is only CR 2.86. The hit's second colour (`alt`, 2698) is the reverse pair, so both sides show red and black together.
   - Fix: use `TEAMC[...]` in those three places and set `alt=INK`. For the splat use `TEAMC[f.team||0]`.

5. **[medium] "Army full" has no mark on the card.** A card you can afford but cannot play looks ready to everyone.
   - Evidence: read in code, not staged. hud() (2845) sets `.full` and disables the card, but line 289 has `.hc.full::after{content:none}` and line 287 keeps disabled cards at `opacity:1`. Dimming and the black gem belong to `.poor` only. The only sign is the small pill above the dock.
   - Fix: `#dock #units .hc.full:not(.poor)::after{content:"Army full";top:6px;bottom:auto;color:#f0c24d;font-size:10px}` and `#dock #units .hc.full .cart{opacity:.6}`. A word, not a colour.

6. **[low] The chosen bot level is only a red button among black ones.**
   - Evidence: menu-picked: EASY (`button.on`, line 22) differs from NORMAL and HARD by fill colour; red v ink is CR 2.86 for protans. Nothing says "chosen".
   - Fix: `#diffs button.on::before{content:"✓ "}`.

## Working well
- Blue v red is the right pair: dE 88 to 115 in all three types. Keep the hues.
- Poor v ready does not rely on colour: a dark gem, a faded picture, a seconds countdown, a filling line and a paler name strip all change. It read clearly in the deutan dock shots at 0, 6 and 10 food.
- Cards print the role word beside its shape, food and nest health are numbers, the top bars sit on fixed sides, the nests are captioned, and menu strengths and weaknesses carry + and − signs.

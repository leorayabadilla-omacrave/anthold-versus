# Audit 017: Status effects on characters (burn, stun, poison, root, slow, cocoon, pupa, heal, shield, dazzle)

## What I looked at
- code.html: spawn 1016-1019, hurt 1057 on, die (cocoon), auraBuffs 1106-1115, land 1150-1175, stepUnits 1183-1197, stepShots 1250, flinch 2104 and 2127, sprite queue 2253-2255, pod 2265, draw 2531-2559, hand card CSS 280-504, frame loop 3858 on.
- Run 1 and 2 (844x390, dpr 2): line-ups of the same knight holding one status each; a pixel count of each marker (frame with it against frame without it, 10 frames, 6 species); three real bot battles run tick by tick.
- Pictures: `KIT\tmp\a017-now-.png` (left to right: plain, burn, poison, stun, root, slow, lethal, pupa, cocoon; the cocoon sits on the enemy nest) and `KIT\tmp\a017-noflash-.png` (same, with fix 1 tried; its lethal knight stays pale only because the test gave it 100,000 health).

Marker visible on screen, average CSS pixels squared (the knight is roughly 90 px tall):

| Status | Stag | Army ant | Bark | Termite major | Bumblebee |
|---|---|---|---|---|---|
| Burn | 7 | 15 | 17 | 7 | 0 |
| Poison | 0 | 4 | 4 | 0 | 0 |
| Stun | 0 | 13 | 7 | 1 | 0 |
| Root | 57 | 58 | 51 | 49 | 53 |
| Slow, lethal venom | 0 | 0 | 0 | 0 | 0 |

## Problems, worst first
1. **[critical] Burned, poisoned and venomed knights turn into pale ghosts.** The whole knight goes bone white and twitches for 3 to 4 seconds, so its colours and design vanish and burn, poison and lethal venom all look the same. Cause: hurt() sets `t.flash=6` on every damage tick, 60 times a second, and draw() paints the pale silhouette while flash is above 3. The same line keeps restarting the flinch (2127). In the scorpions v ants and butterflies v beetles battles, 100% of the knight-frames with damage over time were pale; the longest unbroken white spell was 6.9 s. Hail, fire, sunbeam and tornado also damage in per-tick slices through hurt().
   Fix: in hurt(), change `t.flash=6` to `if(a>=1)t.flash=6`. Real blows still flash; ticks are well under 1. Tried in run 2: burn and poison keep full colour. No combat number changes.
2. **[high] Stun and poison markers are drawn behind the knight.** You see a knight stop for no reason. draw() paints the triangles and dot straight away, but knights are queued by sprite2() and painted later by flush(), so they cover the markers. They also sit at chest height (`yy-18`, `yy-14`), not the head, and are only about 3 px and 2 px wide. See the table: 0 for stag and bumblebee.
   Fix: save `u.topY=ty` where ty is computed in draw(). Move the four marker lines (2556-2559) into drawOver(), which runs after flush(). Draw them above the health bar at `u.topY-20`, 14 world units wide (9 px), with a 2-unit INK outline: orange flame, green drop, gold stars for stun. Keep root at the feet. Skip pupa, cocoon and underground units, and lift the row 10 more for veteran or merged marks.
3. **[high] Slow and lethal venom have no marker at all.** Bark Scorpion halves walking speed for 2 s and Deathstalker takes 4% of full health a second for 3 s, but draw() never reads `st.slow` or `st.lethal`. After fix 1 even the accidental white would be gone, so ship these together.
   Fix: in the same drawOver() row add a purple drop (`#8a4fc9`) for lethal and a blue double chevron pointing down (`#6db1ff`) for slow. Show at most 3, in this order: stun, lethal, burn, poison, slow.
4. **[high] A dropped butterfly or heavy beetle becomes a tiny egg with no owner.** You pay for a knight, and for 2.5 s (butterflies) or 3.5 s (beetles costing 30+ or flying) you see a 10x16 px pod: no team ring, health bar, hit flash or timer, though it can be attacked. It was 8.7% of knight-frames in butterflies v beetles. The Atlas Moth's cocoon is almost the same egg, so a second life looks like a new hatch.
   Fix: in the two pod() branches (2531-2532) draw the TEAMC ring and health bar first, use radii 16x26, and draw a TEAMC arc that fills as time runs out (`1-u.pupa/DEPLOY[u.sp.cls].pupa`, `1-u.cocoon/4`). Tint the cocoon gold (`#e2b33c`) so it reads as a comeback. Drawing only; keep the timings.
5. **[medium] Heal, dazzle and cricket song are invisible.** Bumblebee heals 4 a second within 70, Morpho cuts enemy attack speed 35% within 70, chirpers add 25% within 80. auraBuffs() changes numbers only; nothing is drawn, so support knights look as if they do nothing.
   Fix: set `b.healT`, `b.dazT`, `b.songT` to R.t in auraBuffs() (heal only when b.hp is below maxHp). In drawOver() show, while set within 0.1 s, one mark each in the row from problem 2: green plus, pale blue sparkle, gold note.
6. **[medium] Leafcutter's leaf blocks shots in silence.** In stepShots() a blocked shot does `t.shield--;s.done=true` and simply disappears: no spark, sound, word or count of the 3 blocks left. It looks like a miss or a bug.
   Fix: there, push to R.pops `{x:t.x,y:posY(t)-64,n:"BLOCK",t:R.t,team:t.team}` when R.pops.length<24, and draw one small green pip per remaining shield beside the health bar in drawOver().
7. **[low] On a phone, battle cards never say what a knight inflicts.** The hand hides its description (`.cdesc{display:none}` at 390 and 504; the hover title needs a mouse), so new symbols would go unexplained.
   Fix: in land(), the first time each status lands in a match, call toast() once with its name and effect, e.g. "Venom: half speed for 2 s". Guard with a `M.seenSt` set, for either side's knights.

## Working well
- Root is the one clear marker: a bar at the feet, about 50 px squared on every species, never covered. Use it as the model.
- The pale flash is good feedback for a single blow. Keep it for real hits.
- Statuses do not stack endlessly: each hit refreshes a short timer, so a row of at most 3 marks is enough.

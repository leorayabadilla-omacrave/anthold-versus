# Audit 092: spawning (nest or drop entry, pupa and chrysalis pods, dust, impact, sound)

## What I looked at
- code.html: 673-676 (DEPLOY), 838-847 (playCard), 1011-1025 (spawn), 1068 (birth shield), 1197 and 1209-1212 (pupa, tunnel), 2254-2268 (sprite2, pod), 2525-2564 (unit and puff drawing), 2722 (shield ring), 3677-3687 (online guest), 3756-3773 (sfx).
- Two headless runs at 844x390, dpr 2: frame by frame strips of Rhino Beetle (drop and nest), Fire Ant (drop and nest), Monarch (drop) and Mole Cricket (drop), a pod under attack by 3 Fire Ants, a log of every sound call, and a direct test of the birth shield.
  Fire Ants and the Mole Cricket were forced into a Beetles match, so the nest in those strips is the beetle one; the entry code is shared by every class.
- No entry animation exists anywhere in the code; the only spawn effects are 12 dust puffs, a 4-tick shake, a ring and one sound.

## Problems, worst first
1. **[high] Knights pop into existence, already marching.** On tick 1 after the card is played a Fire Ant is at full size, full opacity and mid-stride. A dropped knight does not fall or land. A nest knight appears in front of the shut nest door, 36-52 world px from the nest centre, instead of coming out of it.
   Evidence: strips, ticks 1, 3 and 6; spawn() sets x and draw() has no entry term.
   Fix (drawing only): in draw(), after the pupa and cocoon lines (2531-2532), set `u.inT` to R.t if it is unset, then `e=calm?1:ease3((R.t-u.inT)/.22)`. After `q=sprite2(...)` at 2548: for a drop, `q.y-=60*(1-e)`; if the knight first appeared within 70 px of its nest, `q.x+=(nestX-u.x)*(1-e)` and `q.alpha=e`. In the landing frame squash q.h by 8% for 5 ticks. Rules and position are untouched, so no balance change.
2. **[high] A pod gives no sign that it is being killed.** Three Fire Ants took a Rhino pod from 220 to 107 health in 2.7 s. The pod has no health bar, no hit flash, no team ring and no shadow, because line 2531 draws it and skips the rest.
   Player effect: a 5-food knight hatches half dead, or never hatches, with no visible reason; the owner of the pod is not shown either.
   Fix: in the pupa branch, before `continue`, draw the team ellipse (reuse the code at 2546), draw the health bar when `u.hp<u.maxHp`, and fill the pod pale while `u.flash>3`.
3. **[high] Pods are tiny, identical and silent about time.** The drawn pod is 11x17 CSS px; the Rhino that comes out is about 116 px tall, so the pod is about 15% of its height. Beetle pupae and butterfly chrysalises are the same striped egg, and it is completely still for 3.5 s or 2.5 s: ticks 60 and 208 look the same. After paying for a Rhino the player seems to have got an egg.
   Fix: call `pod(u.x,y-26,18,28)` (about 23x35 CSS px), pass a fill colour (`u.sp.col[1]`, so beetle brown differs from a butterfly's colour), add a thin arc round it showing `1-u.pupa/DEPLOY[cls].pupa`, and rock it about 0.08 rad in the last 0.6 s unless calm. Online guests only receive pupa as 0 or 1, so skip the arc for them. Pod time and health stay the same.
4. **[medium] Hatching from the pod has no moment.** Between ticks 208 and 211 the egg becomes a full-size Rhino: no crack, shell, dust or sound. The sound log shows one "hatch" at the card tap and nothing at the end of the pod.
   Fix: at line 1197, when `u.pupa` reaches 0, push 10 puffs at posY(u)-8 and call `sfx("hatch",u)`. Problem 1's entry then plays by itself, because u.inT is only set once the pod is gone.
5. **[medium] The drop dust is almost invisible, so landing has no weight.** Puff colour 196,170,126 at .55 alpha on the sand arena measured at most 1.07:1 contrast. The Mole Cricket drop shows it best: nothing but dust is on screen, and it is barely there. The 4-tick shake is the only impact cue left.
   Fix: in playCard line 844 add a flag `d:1` to those 12 puffs; at 2564 draw flagged puffs in a light bone (255,241,215) at .85 alpha over a dark ground ellipse that fades in 12 ticks. Give half of them vx of +/-3 so the dust rolls outward along the floor. Fire it when problem 1's fall ends.
6. **[medium] The white "shield" ring lies.** It is drawn for 1 s on every new walker, but the shield only works within 160 px of the knight's own nest (line 1068). Test: a 10-damage hit at x=200 did 0; the same hit at x=460 did the full 10, ring showing. It also sits round the boots and looks like a stray bubble; two ants give two overlapping bubbles.
   Fix: at 2722 add `&&Math.abs(u.x-R.bases[u.team].x)<160`, and draw it as a flat ellipse at the feet (30x8) instead of a circle of radius 16.
7. **[medium] One sound for everything, and burrowers leave dust on the wrong floor.** Every entry, from a worker ant to an Emperor, plays the same 0.1 s 320-to-720 Hz chirp (3771), which the hand re-roll also uses (818). The tunnel dust (2530) and surfacing burst (1211) use groundY, 40 world px (about 25 CSS px) below the lane, so the Mole's trail shows on the cliff edge (strip, tick 59); surfacing is silent.
   Fix: in case "hatch", when `o.heavy` (cost 40 or more, or merged) add the "nest" thud at half volume: `tone(95,.22,{type:"sine",to:42,vol:.2*far,pan})`; pass heavy from playCard. Use `groundY(u.x)+laneY(u)-2` in both puff lines and call `sfx("hatch",u)` at 1211.

## Working well
- The butterfly take-off: once out of the pod the Monarch opens its wings and climbs smoothly to cruise height in about 25 ticks. Keep it and give the walkers something as good.
- Response is instant: dust, shake and sound all start on the same tick as the tap. Keep the 0.22 s entry visual only, so no input delay is added.
- The placing ghost shows the real knight where it will land.

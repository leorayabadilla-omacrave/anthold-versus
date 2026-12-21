# Audit 100: Secondary motion and life (capes, antennae, wings, tails, arena motion, dust)

## What I looked at
- code.html 1052, 1498-1502 (dust), 2014-2137 (rig, gait), 2254-2255 (sprite queue), 2394-2567 (bake, draw), 2640-2660 (weather particles).
- Films: rhino-, monarch-, honeybee-, army-, fire-, bullet-walk; stag-, fire-attack. Shot battle-30s.
- Three headless runs at 844x390, dpr 2: every arena compared over 6 s with no knights; dust drawn against not drawn; a 148 s ants v scorpions fight sampled 10 times a second. Close-ups: KIT\tmp\100-dust.png.

## Problems, worst first
1. **[high] The arena is a still picture.** In all six arenas, 12 moments across 6 s with no knights on the field differ only inside the two flag boxes. No water, leaf, grass, light or mote moves. Cause: `bake()` (2394) paints back, ground and front once and `draw()` (2496) stamps them.
   Fix: in `draw()` after the flags, before the walls, add about 14 motes placed purely from the clock (no array, no rules touched):
   `if(!calm)for(let i=0;i<14;i++){const x=(i*173+clock*(9+i%4*4))%1500-50,y=230+(i*97)%290+Math.sin(clock*.7+i*2)*16;...}`
   Draw each as a 1.5-2.5 px dot, alpha .25-.5, with one kind per `R.map.art`: pale seeds (meadow), small leaves (garden, log), white glints (creek), sand grains moving at 3x speed (sand), soft yellow fireflies whose alpha pulses (porch). Skip when `calm`.
2. **[medium] Footstep dust exists but almost nobody can see it.** Two causes. (a) Puffs are painted at 2564 straight onto the canvas, but knights are queued (`sprite2`) and painted later by `flush()`, so dust is always behind the body; it is born at `u.x-u.dir*8` (2117), under the hips, not at a boot. (b) One tan (196,170,126) for every arena, the same as the dirt. Measured for a marching rhino, a puff changes on average 11 px2 (Meadow), 26 (Sandpit), 93 (Porch), 118 (Creek), against roughly 230 px2 for a full puff. No step dust can be made out in the rhino, army or fire walk films.
   Fix: in `gait()` push at `u.x-u.dir*24` with `vx:-u.dir*.6, vy:-.3, life:24`, so it trails clear of the rear heel. Give it a colour per arena (`MAPS[].dust`): "226,205,165" meadow, garden and log, "255,236,190" sand, "190,215,225" creek, keep the tan on the porch. Leave it behind the knights.
3. **[medium] Capes and scarves are stiff on the march.** On the march the knight is one side-on painting cut into six slices (2074-2076). The only bend is a small up-and-down shift timed to the step, so the cape and the weapon behind it move as one board. In bullet-walk and fire-walk the scarf keeps practically the same outline in all 16 frames. The rig's own cape swing (`flow`, 2061-2063) is skipped by `!sd`.
   Fix: inside `dip(x)` add, only for `w.cape` or id "bullet", a ripple that grows toward the tail and travels backwards: `+nk*.05*Math.min(1.5,Math.max(0,-r-.5))*Math.sin(f.br*3+r*3)`, and raise `n` from 6 to 10 for those knights (fire, worker, katydid, bullet). Check the weapon does not visibly wave; if it does, drop .05 to .03.
4. **[medium] Antennae never lag or twitch.** The rig has 16 part names and no antenna; they are part of the head picture. Standing, the head turns only `B*.4` (2089), under half a degree of breath. Ants, bees, termites, crickets and butterflies lose the cheapest sign of life they have.
   Fix: for those classes draw the head as 3 stacked strips in `poseBig`, the bottom one unchanged and the upper two sheared sideways, meeting edge to edge as the walk slices do: shear about `.05*Math.sin(f.br*2.3)-.18*f.hit+.1*back-.14*thr`. Do not do it for beetle horns. Also add `+.025*Math.sin(f.br*.8)*S` to the head angle for everyone.
5. **[low] A special leaps and lands with no dust at its own feet.** `fightSprite` lifts the knight .75 of a leg and it lands at p=.5, yet in stag-attack and fire-attack the ground under the attacker stays clean; the effects are at the target. Fix: in `strike`/`land`, when `u.special&&!u.sp.fly`, push 4 puffs at `u.x+-(10,26)`, `y:posY(u)-2`, `vx:+-.9`, `vy:-.25`, `life:26`. Drawing only.
6. **[low] The colony flags look nailed on.** `sway` is 1.5 and is then multiplied by .01 rad (2505-2507): under 1 degree, about half a screen px at the hem. Fix: `ctx.rotate(sway*.03)` (2.6 degrees) plus `ctx.transform(1,0,sway*.04,1,0,0)` so the hem trails.
7. **[low] A knight waiting side-on barely breathes.** Every slice bend is multiplied by W, which is 0 when standing, so only the whole-body breath is left: its outline changes 1-11% over 2.5 s, against 11-32% for the same fire ant squared up. This was 6% of all knight samples in the test fight. Fix: add `+(1-W)*nk*.02*Math.min(4,r*r)*Math.sin(f.br*1.7)` inside `dip(x)`.

None of these touch combat numbers. All should stay off under `calm` (reduced motion).

## Working well
- Wings in the air: real beats at a speed per class, legs trailing, a slow bob and nose tilt. Keep.
- In the fight stance, tails and capes swing back with the wind-up and whip through with the blow (2061-2063).
- Nest smoke below 40% health, death dust on landing and the disaster weather bring the field alive when they play.

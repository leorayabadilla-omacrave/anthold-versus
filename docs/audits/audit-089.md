# Audit 089: Hit feedback on the target

## What I looked at
- code.html: hurt 1062-1074, strike 1147, land 1151-1179, stepShots 1246-1256, cosmetics 1519-1520, flashSprite 1571, fightSprite 2102-2107, animPose 2125, draw 2530-2560, drawOver 2689-2717.
- shots/film/rhino-attack.jpg, shots/battle-60s.png.
- One completed run at 844x390, dpr 2: a rhino taking one plain blow, one special and 3 s of poison (kit/tmp/089-sheet.jpg), plus counts. An earlier run gave the four 99-second auto battles (783 hits on knights).
- Scale at 844x390 is 0.63 screen px per game unit. Knights stand 101 to 206 units tall.

## Problems, worst first
1. **[critical] Hits burst on the ankles, not the body.** Every hit on a knight is placed at `posY(t)-8` (line 1165), and posY is the soles of the feet. Measured on the rhino: spark at y 512, feet 520, helmet 363, so it lands 5% of the way up. The film strip shows hammers meeting at chest height while the sparks pop inside the foot rings. Specials put their gold flash and rays there too.
   Fix: beside `posY` (1060), add `const chest=o=>posY(o)-80*Math.pow(o.sp.size||1,.6);` and in `land` use `y:chest(t)` and `ay:chest(u)`. Use the same height for shots: start in `strike` (1147, now `posY(u)-6`) and aim in `stepShots` (1248, now `posY(t)-6`). Drawing only, except the shot path: start and aim rise together, so flight time should barely change; recheck ranged knights.
2. **[critical] Poisoned, burning or venomed knights turn into solid pale statues.** Damage over time calls `hurt` 60 times a second and each call sets `flash=6` (line 1070). The pale layer shows whenever flash is above 3. Measured: pale for 181 of 181 ticks of poison, and 558 of 600 ticks against a Bark Scorpion. It hides the art, and it keeps restarting the flinch, so real blows do not read. Affects Bark Scorpion, Fire Ant, Deathstalker, anything that bites a Monarch, and the poison boosts.
   Fix: in `hurt`, change `t.flash=6;` to `if(a>=.5)t.flash=6;`. Damage-over-time ticks are far below 0.5; real blows and the kamikaze burst are above it. The green bubble and flame already mark the status.
3. **[high] Most blows get no flinch.** `fightSprite` (2104) sets `hit` to 0 whenever the target is in its own attack. In the four battles 530 of 783 hits (68%) landed on a knight in mid-attack.
   Fix: `hit=u.hitT==null?0:(at?.6:1)*Math.sin(...)`. It only adds lean to the pose; attack timing is untouched. Do it after problem 2, or poison will make attackers shiver.
4. **[high] A charge teleports its target.** The first rhino hit does `t.x+=u.dir*40` in one tick (line 1144). Measured: 40 units, about 25 screen px, in 1/60 s. Kicks (18) and shoves (12) at line 1174 do the same.
   Fix: keep the rule position. Next to each jump add `t.kbv=(t.kbv||0)-u.dir*40` (or 18, 12), so the body is drawn at the old spot and slides over about 10 ticks as kbv decays by .78. Draw the shadow and foot ring (2543-2546) at `u.x+(u.kbv||0)` so they slide too. No combat numbers change.
5. **[medium] Plain hit marks are small and dark on dark.** The burst radius is 13 units, about 8 screen px, and your team's burst is INK on near-black armour. Once moved to the chest (row 2 of the sheet), only the few pale dots remain visible.
   Fix: in `drawOver` (2699), raise 13 to 18 and leave the big size at 20 to 24. Just before the star's `ctx.fill()`, add `ctx.strokeStyle=BONE;ctx.lineWidth=2.5;ctx.stroke();`.
6. **[medium] Dodged and shielded blows look like full hits.** `hurt` returns early for a Camel Cricket dodge or a fresh-spawn shield, but `land` still draws the burst, number and shove. Measured: 101 of 101 dodges showed the full burst and a damage number for zero damage.
   Fix: in `land`, take `const h0=t.hp` before `hurt`. If `t.hp===h0`, push one pop `{x:t.x,y:posY(t)-92,n:"MISS",t:R.t,team:u.team}` in place of the number, and skip the R.hits push and the kbv shove. Leave the stun and other status lines alone, or balance changes.
7. **[low] Ground effects sit below the feet.** The special's shockwave and the kick's dust use `groundY(k.x)` (2709, 2705), but knights walk 40 units higher. Measured: feet 520, ring 560, about 25 screen px too low.
   Fix: use `groundY(k.x)+LANE_DY[1]` in both places.

## Working well
- The flinch pose (lean back, head and arm recoil, 0.35 s) is good when it plays.
- The plain flash is short (2 drawn frames, about 33 ms), so it does not strobe, and it is off under reduced motion.
- The shove on plain blows (median about 2.8 units) settles in under 0.2 s without freezing anything. Special callouts and numbers read clearly.

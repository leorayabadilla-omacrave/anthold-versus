# Animation specs (audits 082-101)

Line numbers are for code.html and match versus.html. All changes go in versus.html unless a tools/ file is named; rebuild the phone app with build-app.py afterwards.
Ranked by player impact per hour. "Drawing only" means the rules never read the change. **[RETEST]** marks a step that touches combat and needs the balance run; it can be left out without breaking the rest of its spec.
Order: AN-01 before AN-08; AN-02 before AN-04 (it defines `chest()`); AN-12 before AN-13.
Nothing here was run as a finished patch. "Tested" means an auditor tried it; everything else comes from reading the code.

### AN-01 Burning, poisoned or rained-on knights must not turn into pale statues
Problem: 084, 089, 096, 099. hurt() sets flash=6 on every damage tick, so any damage over time keeps the target solid pale (measured 94-100% of ticks) and restarts its flinch every 3 ticks.
Change: hurt() line 1070: `t.flash=6;` -> `if(kind==="hit"||a>=2)t.flash=6;`. Damage-over-time ticks are all under 1; quake (10), boulder (45) and the kamikaze burst (28) still flash. The flame and poison marks (2556, 2558) stay as the sign of harm. Drawing only.
Where: hurt(), 1070.
Check: set u.st.poison=3 on a rhino: u.flash stays 0 between blows. Cast Downpour: the army keeps its colours. A normal blow still flashes for about 3 ticks.
Impact: high
Effort: S

### AN-02 Blows, numbers and the special's glow belong on the chest, not the ankles
Problem: 084, 086, 089, 099 (also 085, 098). land() puts the hit at posY(t)-8 and posY is the feet; knights stand 101-206 units tall. The charge glow sits at y-24, the shins. The special's shockwave and kick dust are drawn 40 units below the feet.
Change (drawing only):
- After posY (1060): `const chest=o=>posY(o)-(hasAnim(o.sp)?80*Math.pow(o.sp.size||1,.6):14);`
- land() 1165: `y:posY(t)-8` -> `y:chest(t)`; `x:t.x` -> `x:t.x-(u.sp.range<=40?u.dir*14:0)`; `ay:posY(u)-8` -> `ay:u.x!=null?chest(u):null` (a nest guard's src has no x, dir or full sp).
- land() 1161: number `posY(t)-64` -> `posY(t)-110`; word `posY(t)-92` -> `posY(t)-138`.
- drawOver() 2692: `cy=y-24*z` -> `cy=y-70*z`.
- drawOver() 2705 and 2709: `groundY(k.x)` -> `groundY(k.x)+LANE_DY[0]`.
- Hit mark, 2699: `(k.big?20:13)` -> `(k.big?24:18)`; in 2707 after closePath() add `ctx.strokeStyle=BONE;ctx.lineWidth=2.5;ctx.stroke();`.
Where: 1060, 1161, 1165, 2692, 2699, 2705-2709.
Check: rhino and stag attack strips: burst on the breastplate, shockwave on the foot ring. Free-wave bugs: burst on the bug, not above it. Let a nest guard hit a knight: no console error.
Impact: high
Effort: S

### AN-03 The winning blow must play out instead of freezing the field
Problem: 093, 094, 095, 097. endRound() sets state "rend" and frame() (3862) steps only in "play". Shake, nest flash, numbers and swings stop where they are, so the ruin trembles and stays pale for good; puffs added by draw() (2511) pile up; hud() (2834) returns early, so the ruin still shows health. Rematch overlaps hand card 1 by 142x43 px and is live at once.
Change (drawing and sound only):
- New function beside cosmetics() (1498):
```js
function endStep(){cosmetics();if(R.shakeT>0)R.shakeT--;for(const b of R.bases)if(b.flash>0)b.flash--;
 for(const p of R.pops)p.t-=DT; // R.t stands still here, so the numbers are aged by hand
 for(const u of R.units){if(u.flash>0)u.flash--;if(u.hop>0)u.hop--;if(u.toss>0)u.toss--;if(u.kbv)u.kbv*=.78;
  if(u.atk){u.atk.p+=DT/u.atk.dur;if(u.atk.p>=.5)u.atk.hit=true;if(u.atk.p>=1)u.atk=null;continue;}
  if(R.winner<0||calm||u.sp.fly||u.under||u.pupa>0||u.cocoon>0)continue;
  if(u.team===R.winner){if(!u.hop&&Math.random()<.04){u.hop=20;u.hopH=16;}} // winners cheer
  else{u.st={};u.dir=u.team?1:-1;u.x=Math.max(20,Math.min(WW-20,u.x+u.dir*1.6));}}} // losers walk home
```
- frame(), after the `if(state==="play"){...}` line: `else if(state==="rend"&&R){let n=0;while(acc>=DT&&n++<4){endStep();acc-=DT;}}`. This covers the online guest too.
- endRound() after 1528: `R.shots=[];R.effects=[];if(R.dis)R.dis.active=null;` then for each base with hp<=0: `R.shakeT=24;R.waves.push({x:b.x,team:1-i,t:0});sfx("rally",{x:b.x});` and 24 puffs `{x:b.x+(Math.random()-.5)*150,y:groundY(b.x)-Math.random()*150,vx:(Math.random()-.5)*2.4,vy:-Math.random()*1.2,life:40+Math.random()*20}`. The dust covers the swap to rubble.
- drawDisasters0 2587: `live=state==="play"&&!R.over` -> `live=state==="play"&&!R.over||state==="rend"`, so leftover particles finish.
- hud() 2834: `if(!R||state!=="play"&&state!=="draft"&&state!=="rend")return;`
- drawOver(): copy the "Fight!" text block (2733-2735) for `state==="rend"&&$("rend").hidden`, showing `R.winner===0?"Victory!":R.winner===1?"Defeat":"Draw"` at 120px.
- endRound() 1540: 1200 -> 1800 ms; after `show("rend")` add `$("rend").inert=true;setTimeout(()=>{$("rend").inert=false;},500);`.
- Sound: 1527 `sfx(w===0?"win":"lose")` -> `if(w>=0)sfx(w===0?"win":"lose")`; sfx "win" (3787) 349.2 -> 370, vol .14 -> .2; music() 3812: mode "off" also while `state==="rend"&&$("rend").hidden`.
Where: 1498, 1526-1541, 2587, 2732-2736, 2834, 3787, 3812, 3862.
Check: set `R.bases[1].hp=1` and let a knight strike. Within 1 s shakeT and both flash values are 0 and the health strip reads 0; losers walk home on moving legs. After 10 s on the card R.puffs has not grown. Rematch starts clean. Repeat for a draw.
Impact: high
Effort: M

### AN-04 Shots leave the weapon, stay visible and land on the body
Problem: 085, 086, 098, 099. Shots start and aim at posY-6 (1147, 1248), are dots of radius 3.2, and are painted under the knights (2563 paints at once; sprites wait for flush). They start up to 160 units ahead of a queued shooter, acid wears enemy red, glue and acid play a second droplet arc after landing, and a special's `spc` is never drawn.
Change (drawing only; s.x, s.y, speed 7 and stepShots stay as they are):
- strike() 1147, shot object: add `D0:Math.max(1,Math.hypot(t.x-u.x,t.sp?posY(t)-posY(u):0)),X0:u.sx||0`. Launch puff: `const z=MUZ[u.sp.id]||[12,6];` then `x:u.x+(u.sx||0)+u.dir*z[0],y:posY(u)-z[1]`.
- stepBases() 1263, shot object: add `D0:Math.max(1,Math.abs(best.x-b.x)),X0:0`; after the push add one puff at (b.x, groundY(b.x)-50) with vx `i?-.8:.8`, vy -.3, life 16, c:i, and `sfx("shot",{x:b.x,team:i})`.
```js
const MUZ={monarch:[45,78],morpho:[70,45],hawkmoth:[50,80],atlas:[45,80],nasute:[38,108],vinegaroon:[57,130]}; // forward and up from the feet, measured by 085; atlas is a guess, read it off its strip
const shotXY=s=>{if(!s.src)return[s.x,s.y];const m=MUZ[s.sp.id]||[8,6],q=Math.max(0,1-7*(90-s.life)/s.D0), // q: share of the flight left
  A=s.sp.glue||s.sp.shred||s.sp.splash?22:s.sp.guard?0:10;
 return[s.x+(s.src.dir||0)*(m[0]-8)*q+s.X0*q+(s.t.sx||0)*(1-q),
  s.y-(m[1]-6)*q-(s.t.sp?posY(s.t)-6-chest(s.t):0)*(1-q)-A*Math.sin(Math.PI*q)];};
```
- Delete the R.shots loop at 2563. Add `drawShots()`, called in drawOver() right after `if(!R)return` (2690). For each shot: head=shotXY(s); when s.px!=null, tail=shotXY({...s,x:s.x-3*(s.x-s.px),y:s.y-3*(s.y-s.py),life:s.life+3}). Three round-capped strokes tail to head: INK 9 wide, BONE 6, core 3.5; then circles INK r 7.5, BONE r 6, core r 3.8. core = TEAMC[s.team], or "#ffd257" when s.spc. Acid (shred or splash): the BONE layer becomes "#b7cf3a". Glue: radii 9, 7.5, 3.8. spc: radii x1.3 plus `softDot(ctx,x,y,18,"255,205,90")`. INK plus BONE was tested on all six arenas.
- land() 1165: `ax:u.x+u.dir*14` -> `ax:u.sp.range>40?null:u.x+u.dir*14` (2701 and 3637 already skip null).
- Online: netSnap 3636 sends shotXY(t) in place of t.x, t.y, and adds `3*t.team+(t.spc?6:0)` to the type character; netApply 3688 with that character k reads `team:1-((k%6)/3|0),spc:k>5,sp:{glue:k%3===1,shred:k%3===2}`.
Where: 1147, 1165, 1263, 2563, 2690, 3636, 3688.
Check: monarch, nasute and vinegaroon strips: the shot leaves the bow or nozzle, passes in front of knights and ends on the chest, with one arc only. Log ticks from strike to land before and after: identical.
Impact: high
Effort: M

### AN-05 No more skating: feet move when the knight moves
Problem: 082, 083, 090, 091. gait() 2112 keeps the feet planted until goT>.8 after a fight (44-99 units of slide). 2113 keeps marching knights chest-on for 2.5 s. A stopping knight holds a boot in the air for .3 s. Merged and veteran knights skate 4-8 units a step because `step` ignores their scale. spread() (3845) drags swinging knights sideways.
Change (drawing only):
- 2112: `u.idleT>.3` -> `u.idleT>.1`; `u.goT>.8` -> `u.goT>.15`.
- 2113: `n-u.foughtT<2500` -> `n-u.foughtT<(u.sqr?2500:500)`.
- 2114: append `*(u.vet?VET.scale:1)*(u.star>1?1+.15*(u.star-1):1)` to `step` (the factor the sprite uses at 2529).
- 3845: `u.sx=(u.sx||0)+...;u.x+=u.sx;` -> `if(!u.atk)u.sx=(u.sx||0)+...;u.x+=u.sx||0;`.
Where: gait() 2112-2114, spread() 3845.
Check: a rhino kills a foe and marches on: slide with stA near 1 is under 15 units, side-on within about .6 s. Planted-foot drift of a x3 worker is near the x1 value (.5). If stances flicker in a stop-start queue, use .15 for idleT.
Impact: high
Effort: S

### AN-06 Specials on nests get their burst, and the shouted word fits the weapon
Problem: 084, 086. Half of landed specials (158 of 318) hit a nest, where land() 1156 returns before the burst, number and word. 18 of 40 species shout CHOMP! because WEAPON (1562) follows the old insect mouthparts. Words overlap in 16% of callout ticks.
Change (drawing only):
- 1150: `bite:"CHOMP!"` -> `bite:"SLASH!"`. Add `const SPCALL={worker:"SKEWER!",wingedant:"SKEWER!",alate:"SKEWER!",swallowtail:"SKEWER!",housefly:"STAB!",fruitfly:"STAB!",robberfly:"LUNGE!",ladybug:"BONK!",kamikaze:"BONK!",bumble:"BONK!",dung:"BONK!",carpenter:"DRILL!",tworker:"SMASH!",stag:"CLEAVE!",major:"CLEAVE!",horsefly:"CLEAVE!",rhino:"HAMMER!",nasute:"SPLAT!",vinegaroon:"ACID!",morpho:"DAZZLE!"};`. Compare each word with the weapon on the knights/final sheets before shipping.
- One helper for all three branches of land(): `const shout=(u,x,y)=>{if(R.pops.length<24&&!R.pops.some(p=>p.word&&R.t-p.t<.45&&Math.abs(p.x-x)<70))R.pops.push({x,y,n:SPCALL[u.sp.id]||SPWORD[u.sp.range>40?"shot":WEAPON(u.sp)]||"SMASH!",t:R.t,team:u.team,big:true,word:true});};`. It replaces the word push in 1161.
- 1156 nest branch: hits.push gets `sp:!!u.special`; when u.special call `shout(u,t.x-u.dir*34,groundY(t.x)-110)` and run the shake test of 1162. Call it before hurtBase, which may end the round. 1157 wall branch: `sp:!!u.special` and shout, no shake.
Where: 1150-1162.
Check: set `u.swings=3` on a knight at the nest: gold burst, word, shake. Two specials side by side at once show one word and two numbers.
Impact: high
Effort: S

### AN-07 Shake that fits the event, fades out and is rarer
Problem: 095 (also 093). draw() 2495 uses one strength for everything and stops dead. It is random per drawn frame, so it buzzes harder at 120 Hz. Card drops shake the screen 18-107 times a round, specials 32-146. It keeps shaking behind the pause card. The quake's 46 is cut to 36 on the same tick (1421). Reduced motion is read once and the disaster drawing ignores it.
Change (drawing only):
- 2494: `sh=R.shakeT>0&&!calm&&state!=="pause"`. 2495: `const k=sh?Math.min(1,R.shakeT/24):0,sx=Math.sin(R.shakeT*1.3)*5*k*scale,sy=Math.cos(R.shakeT*1.7)*3*k*scale;shake=[sx/scale,sy/scale];`
- Add `&&state!=="pause"` to the nest shudder test (2497) and the pale nest wash test (2504).
- 844: delete `R.shakeT=Math.max(R.shakeT||0,4);` (the dust stays). 1162: gap `>.7` -> `>2.5`.
- 1421: delete `if(e.type==="quake")R.shakeT=36;`. 1522: `R.shakeT=30` -> `R.shakeT=Math.max(R.shakeT,30)`.
- 2252: make `calm` a `let`, true when the media query matches or localStorage "anthold-shake" is "off" (read in a try); refresh it on the query's change event. Add a "Shake on/off" button beside #sndPause (575) that sets it. 2731: `drawDisasters(calm?0:clock)`. 2709 block: use t=.3 when calm.
Where: 575, 844, 1162, 1421, 1522, 2252, 2494-2504, 2709, 2731.
Check: log sx over a quake: full strength, then fading to 0 over the last 24 ticks. Pause in mid-shake: the field is still. Switch it off: no shake, and the choice survives a reload.
Impact: high
Effort: S

### AN-08 Every blow gets a flinch, a slide or a MISS
Problem: 089, 091, 099. fightSprite() 2104 gives no flinch to a target that is itself attacking (68% of hits). A charge (40), kick (18), shove (12) and the Katydid's vault (90) move a knight in one tick. Dodged or shielded blows still show the full burst and a number, and numbers ignore armour.
Change:
- 2104 (drawing): `hit=at||u.hitT==null?0:Math.sin(...)` -> `hit=u.hitT==null?0:(at?.6:1)*Math.sin(...)`. Needs AN-01.
- Slide (drawing): 1144, beside `t.x+=u.dir*40` add `t.kbv=(t.kbv||0)-u.dir*40;`. 1174: the same with `(u.sp.kick?18:12)`. 1226, beside `u.x+=u.dir*90` add `u.kbv=-u.dir*90;`. kbv already fades by .78 a tick (1520) and is added to the sprite at 2547. Shadow and ring (2544-2546): `u.x` -> `u.x+(u.kbv||0)`.
- land() 1160 (display): `const h0=t.hp;hurt(t,d,u,"hit");const real=h0-Math.max(0,t.hp),miss=t.hp===h0;`. In 1161 print Math.round(real) instead of Math.round(d) and require !miss; keep the d>=18 test. On a miss push one pop `{n:"MISS",x:t.x,y:posY(t)-110,t:R.t,team:u.team}` and skip the hits push, toss and kbv in 1165. Leave every status line as it is, so balance holds.
- **[RETEST]** The leap's u.hop counts down only in walking branches (1232, 1234, 1240), so it sticks while fighting: the figure stays stretched and immune to quake and boulder. Put one `if(u.hop>0)u.hop--;` before the stun check (1206) and delete those three. Retest crickets.
Where: 1144, 1160-1165, 1174, 1206-1240, 2104, 2543-2546.
Check: rhino charge: the victim slides over about 10 ticks. 100 blows on a Camel Cricket: about 33 say MISS, with no burst. Hits on beetles show the health really lost.
Impact: high
Effort: S

### AN-09 The online guest sees swings and specials
Problem: 086. u.atk is set only in stepUnits (1228), which the guest never runs, and netSnap (3633) does not send it. For the player who joins, no knight swings at all. Read from code; not run with two devices.
Change:
- netSnap 3633: append `+enc(u.atk?1+Math.round(Math.min(1,u.atk.p)*30)+(u.atk.sp?32:0):0,1)` (at most 63, which fits one character). 3634: chunk limit 975 -> 980 (70 records of 14).
- netApply 3680: both 13s -> 14. At the end of 3685: `const av=dec(s,i+13,1),p=((av&31)-1)/30;if(!av||p>.95)u.atk=null;else if(!u.atk||Math.abs(u.atk.p-p)>.2)u.atk={p,dur:Math.max(.45,Math.min(1.1,1/(sp.rate||1))),sp:av>32,hit:p>=.5};`
- netGuestStep 3701: `if(u.atk){u.atk.p+=DT/u.atk.dur;if(u.atk.p>=.5)u.atk.hit=true;if(u.atk.p>=1)u.atk=null;}`
- netApply 3690: when k.sp, push SPWORD[k.kind]||"SMASH!" to L.pops, with AN-06's 70-unit guard and the 24 cap.
- Both players need the new build, since an old one misreads the longer records: ship and test host and guest together.
Where: 3633-3634, 3680-3690, 3701.
Check: enc/dec round trip for p 0, .5 and 1, with and without sp. Then two windows in one room: the guest sees wind-up, blow and gold charge; the snapshot JSON stays under 3700.
Impact: high (online only)
Effort: M

### AN-10 A knight ordered during "Get ready" goes in on Fight
Problem: 101. playCard() 839 returns false without a word while R.count>0, though the card can be armed and the drop zone shows. The coach says "Get ready…" instead of asking for a card. Nothing on the field answers "Fight!", and "GET READY" measured 1.6:1 on the creek.
Change:
- playCard(), before line 839: `if(team===0&&R&&R.count>0&&!R.over&&NET.role!=="g"&&!M.pl[0].auto&&M.pl[0].hand&&M.pl[0].hand[i]){R.first=[i,merge,x,lane];place=null;renderHand();toast("Ready! Goes in on Fight");return false;}`
- update() 1504, after `sfx("go")`: `R.shakeT=12;if(!calm)R.bases.forEach((b,i)=>R.waves.push({x:b.x,team:i,t:0}));if(R.first){const f=R.first;R.first=null;playCard(0,...f);}` (R.count is already <=0 there).
- coach() 2858: `R.count>0?"Get ready…":"Tap a knight card"` -> `"Tap a knight card"`.
- drawOver() 2734-2736: `ctx.lineJoin="round";ctx.strokeStyle=BONE;` then strokeText before each fill: lineWidth 10 for the number and "Fight!", 6 for "GET READY".
Where: 839, 1504, 2732-2736, 2858.
Check: arm and drop with 2 s left: the toast shows, the knight is on the field within .2 s of Fight and food is charged once. A disaster queued the same way casts. A second order replaces the first.
Impact: high
Effort: S

### AN-11 Flyers come down to what they hit, and take off without a jolt
Problem: 088, 091. The rule's dive ends before the blow (1227, .5 s), so blows on ground prey land from height 59-95. strike() 1145 adds 30 height in one tick (162 jumps in 67 s). Take-off is fastest on its first frame. posY() 1060 switches a 4 unit sway on at height 25.
Change (drawing only): in tween(), after the U.push loop (3838) and before `spread();gait();`:
```js
const ft=Math.min(4,(lastT-(tween.t??lastT))/16.7);tween.t=lastT;
for(const u of R.units){if(!u.sp.fly||u.alt==null)continue;const foe=u.atk&&!u.atk.hit&&u.sp.range<40&&u.atk.t,
  want=foe?Math.min(u.alt,foe.sp?altOf(foe)+6:40):u.alt; // 40: a nest or wall
 u.da=u.da==null?u.alt:u.da+Math.max(-7*ft,Math.min(4*ft,want-u.da));u.alt=u.da;}
```
untween() already puts the real u.alt back. posY(): `(u.alt>25?Math.sin(R.t*3+u.bob)*4:0)` -> `Math.sin(R.t*3+u.bob)*4*Math.max(0,Math.min(1,(u.alt-4)/40))` (a shot's start moves by at most 4 units; damage is unchanged).
Where: 1060, 3836-3839.
Check: honeybee against a rhino: drawn height at p=.5 is within 15 of the target's; the largest drawn climb is 4 units a tick. The rules' u.alt is the same before and after a frame.
Impact: high
Effort: S

### AN-12 Knights arrive instead of appearing
Problem: 092. spawn() puts down a full-size, mid-stride knight in one tick, from drop or nest. The landing dust is about 1.07:1 on sand. The white shield ring also shows on knights dropped far from the nest, which are not shielded.
Change (drawing only):
- draw(), after the cocoon line (2532): `u.inT??=R.t;const e0=calm||u.sp.burrow?1:ease3((R.t-u.inT)/.22),home=Math.abs(u.x-R.bases[u.team].x)<160;`
- After `q=sprite2(...)` (2548): `if(e0<1){if(home){q.x+=(R.bases[u.team].x-u.x)*(1-e0);q.alpha*=e0;}else q.y-=60*(1-e0);}else if(!home&&!calm&&R.t-u.inT<.3){q.y+=q.h*.04;q.h*=.92;}` The pale flash copy (2550) follows q.
- playCard() 844: the 12 puffs get `d:1`, and half of them vx of +/-3. 2564: flagged puffs use "255,241,215" at .85.
- 2722: add `&&Math.abs(u.x-R.bases[u.team].x)<160` (hurt() 1068 shields only there) and draw a flat ellipse(u.x,posY(u),30,8) instead of the 16-radius circle.
Where: 844, 2532, 2548, 2564, 2722.
Check: a midfield drop falls 60 units in .22 s with a small squash and no white ring. A nest knight fades out of the door. A surfacing Mole Cricket does not fall from the sky.
Impact: high
Effort: S

### AN-13 Pods: visible, hurt when hit, and hatching is a moment
Problem: 092. Beetle and butterfly pods are 11x17 CSS px and all alike. draw() 2531 skips ring, health bar and flash: Fire Ants took one from 220 to 107 health with no sign on screen. Hatching is a silent one-tick swap.
Change (drawing and sound only; 3.5 s and health unchanged):
- pod() 2265: optional fifth argument, the fill colour (default BONE).
- 2531, before `continue`: the ring ellipse of 2546; `pod(u.x+rock,y-26,18,28,u.flash>3?BONE:u.sp.col[1])` with rock = Math.sin(clock*30)*2 while u.pupa<.6 and !calm; the health bar of 2552 at y-66 when u.hp<u.maxHp; when NET.role!=="g", a BONE arc (width 3, radius 34) at (u.x,y-26) covering `1-u.pupa/DEPLOY[u.sp.cls].pupa` of a turn (the guest only receives 0 or 1).
- stepUnits() 1197: `u.pupa-=DT;continue;` -> `if((u.pupa-=DT)<=0){for(let i=0;i<10;i++)R.puffs.push({x:u.x,y:posY(u)-20,vx:Math.cos(i*.63)*1.6,vy:Math.sin(i*.63)-.4,life:26});sfx("hatch",u);}continue;`
Where: 1197, 2265, 2531.
Check: play a Rhino and attack its pod: flash, falling bar, an arc that fills in 3.5 s, rocking at the end, a puff and chirp, then AN-12's entry.
Impact: high
Effort: S

### AN-14 Crumbling nests pulse instead of turning into ghosts; struck nests answer the size of the blow
Problem: 093, 095. From 4:00 update() 1523 calls hurtBase every tick, which resets flash to 8: both nests are pale and shuddering on 120 of 120 frames, with a thud every .12 s. A 7.5 hit and a 57 hit give the same jitter. Falling to damaged (70%) or critical (30%) passes without a sign.
Change (drawing and sound only):
- hurtBase() 1076, replace `b.flash=8;sfx("nest",{x:b.x});` with: `if(kind!=="ot"){b.jolt=Math.min(1.6,.5+a/30);if(R.t-(b.paleT??-9)>.4){b.paleT=R.t;b.flash=8;}else b.flash=Math.max(b.flash,5);sfx("nest",{x:b.x});}else if(!(R.t-(b.otF??-9)<1)){b.otF=R.t;b.jolt=.6;b.flash=5;sfx("nest",{x:b.x});R.puffs.push({x:b.x+(Math.random()-.5)*90,y:groundY(b.x)-120,vx:0,vy:1.4,life:40});}`. The pale wash (2504) needs flash>5, so 5 only shudders.
- 2497: multiply both offsets by `(b.jolt||1)`.
- stepBases(): `const s=b.hp/b.max<.3?2:b.hp/b.max<.7?1:0;if(s>(b.vs||0)&&b.hp>0){/* 12 puffs along the walls */R.shakeT=Math.max(R.shakeT,14);sfx("rally",{x:b.x});if(s===2)say(i,"Your nest is breaking!");}b.vs=s;`
- nestFrame() 2000, last: shift each state's picture to stop the nest sliding as it breaks: ants [0,6,15,19] px, termites [0,4,12,12], butterflies [0,2,4,11]. Confirm the direction by eye.
Where: 1074-1079, 1257-1265, 2000, 2497.
Check: set R.t=241: one shudder a second and no pale wash. Take a nest across 70%: one burst of dust and one sound.
Impact: high
Effort: S

### AN-15 Disasters strike where the knights stand, and the wind really pushes back
Problem: 096. Effects are drawn at groundY (560) but feet stand at groundY+LANE_DY (520): boulder, beam, twister, flood and flames sit 40 units too low. Stun is three 2.5-unit red triangles at the waist. On phones the storm clouds and the beam's lens are above the visible top (world y 162). The boulder vanishes at the nest. Gale pushes 72 units a second against knights walking about 120, so they advance, though its card says every enemy is blown back.
Change (drawing only unless marked):
- drawDisasters() 2579: put `ctx.save();ctx.translate(0,LANE_DY[0]);` and `ctx.restore();` round drawDisasters0. 2581: `ground:x=>groundY(x)+LANE_DY[0]`. The warning strip (2585) already allows for the lane; leave it. 2513: `groundY(fx)-8` -> `groundY(fx)+laneY(u)-8`.
- `const skyTop=()=>(48*DPR()-oy)/scale;`. Pass `top:skyTop()` to the weather call and at 1359 use `y=world.top+10+(i%3)*18`. 2601: `y=10+(i%4)*16` -> `y=skyTop()-LANE_DY[0]+(i%4)*12`. 2624: `ly=70` -> `ly=skyTop()+55-LANE_DY[0]`. Cloud alpha at 1360: .42 -> .75.
- 2557 stun: centre `ty-26` (clear of the health bar), orbit 16 by 5, and for each star tri2 size 8 in INK, then size 6 in "#ffd257".
- disEngine() event (1420): `if(kind==="end"&&e.type==="boulder"&&e.arrived){...}`: R.shakeT to at least 18, 24 rock and 8 dust particles into R.vfx at e.x (shapes of 2575-2576), `sfx("nest",{x:e.x})`. Damage callback (1418): when n>=45 also set u.toss=16 and pop "45".
- **[RETEST]** DisasterEngine.speed() 1297, first: `if(this.active&&this.active.phase==="active"&&this.active.type==="gale"&&u.team!==this.active.c)return .4;`. Light walkers then drift back about 24 units a second. A full stop was tested and threw them back about 200 units: too strong for 3 food.
Where: 1297, 1358-1360, 1418-1421, 2513, 2557, 2578-2581, 2601, 2624.
Check: cast each type at 844x390 and again on The Creek (different LANE_DY): contact at the foot rings, clouds in view. Gale: log enemy x; light walkers end further back than they began.
Impact: high
Effort: M

### AN-16 Deaths fall with weight, on the floor, with a sound
Problem: 087. Free-wave bugs (79 of 197 deaths) spin down through the floor, because cosmetics() 1499 has none. The ink splat is drawn at the height of death (f.sy) and hidden under the body. All sizes land alike and silently. Bodies cover living knights' rings, because every sprite waits for the final flush. The Kamikaze bursts yet leaves a whole corpse.
Change (drawing and sound only):
- 1499, after `f.rot+=.2`: `if(f.l0===50&&f.y>=f.gy){f.y=f.gy;f.vy=0;f.vx=0;f.rot=Math.PI;}`.
- 2521-2523: f.sy -> f.gy; `grow=Math.max(0,Math.min(1,((f.l0-f.life)/60-(f.air?FALL_AIR:.3))*5))`; core radii 7,4 -> 34,8; dots `6+rr()*16` -> `24+rr()*40`; colour TEAMC[f.team||0].
- 1499, landing tick: `const z=f.sp.size||1,n=z>1.1?4:z<.85?1:2`, loop -n to n, spacing 13*z, life 24*z, plus sfx("fall",f). fallSprite() 2123: `.07*L*hop` -> `.07*L*hop/z`. sfx: gap `fall:.08` (3757) and `case"fall":tone(110,.14,{type:"sine",to:48,vol:.16*far,pan});hiss(.07,{f:380,type:"lowpass",vol:.12*far,pan});break;`.
- draw(): before the R.fx loop `const q0=spriteQ;spriteQ=[];`, after it `flush(ctx);spriteQ=q0;`. draw()'s transform already equals the one frame() sets for flush.
- poseBig() 2089: head angle `B*.4` -> `B*(.4+.6*(f.drop||0))` (087 tested it on 40 species).
- die() 1104: `if(!u.sp.boom)R.fx.push(fallen(u));`, and the same test at netApply 3687. 1102: 10 puffs -> 24, speeds doubled, life 45.
Where: 1102-1104, 1499, 2089, 2123, 2520-2526, 3687, 3757, 3772.
Check: death strips for worker, rhino, vinegaroon, monarch and kamikaze. Bodies lie under living knights' rings. No bug is drawn below its ring line.
Impact: high
Effort: M

### AN-17 Blade and damage arrive together, weapon in front, swings never freeze or vanish
Problem: 084, 091, 099. bigArm() 2048 delays the elbow by .03 and the wrist by .05, so the blade comes down about 3 frames after the hit at p=.5. Striking weapons are hidden behind the foe (2527 sorts by a fixed lane). Thrusts have little wind-up and no trail. A stun freezes a swing in mid-air, and a stagger (1163) wipes it in one tick.
Change (drawing only):
- bigArm(): `p-=lag` -> `p+=(.05-lag)*Math.min(1,Math.max(0,p)/.1)`. KC.impact stays.
- 2527: `const zk=u=>dep(u)+(u.atk&&u.atk.p>.3&&u.atk.p<.75?30:0);` and sort by zk.
- fightSprite() 2106, dx: back `.14*back` -> `(w.kind==="thrust"?.25:.14)*back`; forward `.26*thr` -> `(w.kind==="thrust"||["stag","katydid","major"].includes(id)?.08:.26)*thr` (tips now end 81-104 units past the foe's centre).
- poseBig(), after 2092: for `w.kind==="thrust"&&f.p>.36&&f.p<.62&&!f.drop` stroke from arm(.36).tip to o.tip in the same (Q,0,0,Q,X0,Y0) transform, "#f4ead2", alpha .45, width 5; put alpha back to 1.
- gait(), after 2111, a shown progress: `const a=u.atk,tg=a&&!(u.st.stun>0&&!a.hit)?a.p:0,d0=u.dp||0;u.dp=!a&&d0>=.5||a&&a.p<.2&&d0>=.5?0:tg>=d0?Math.min(tg,d0+6*dt):Math.max(tg,d0-5*dt);`. fightSprite() 2103: `p=u.dp??(at?at.p:0)`. The rules' u.atk is untouched.
Where: 2048, 2091-2093, 2102-2107, 2111, 2527.
Check: weapon-tip height at p=.5 for field, leafcutter and major is within 10% of its lowest. Stun a leaping knight: it comes down in about .1 s and resumes. No finished swing plays backwards.
Impact: medium
Effort: M

### AN-18 Gunners aim, throw forward and visibly fire
Problem: 085. Nasute, Vinegaroon and Monarch stand still for half the attack and recoil before the shot. The Hawk Moth's release pose points its dart at the ground (shoulder 2.389 rad). The Bombardier (range 34, no projectile) sprays from its boots.
Change (drawing only):
- poseBig() 2084: `o=arm(f.p,true)` -> `o=arm(w.kind==="shot"&&f.p<.5?f.p*.68:f.p,true)`. fightSprite() 2105: `back=shot?0:back0` -> `back=shot?.5*back0:back0`.
- WALK_RIG hawkmoth.m.f (data line 2003) and tools/rig/big.json: `[2.389,-0.735,-1.241,0]` -> `[1.15,-0.35,-0.35,0]`. Tested by 085: tip height 80 at release, which is MUZ in AN-04.
- land() 1165, for id "bombardier": `ax:u.x+u.dir*52, ay:posY(u)-78`. drawOver() 2700-2701: drop radius `1.6+i*.15` -> `3+i*.4`, y offset `+(i%3-1)*10*s`, and a BONE circle of radius 10 at (k.ax,k.ay) while k.life>10.
Where: 1165, 2003, 2084, 2105, 2700.
Check: nasute, hawkmoth and bombardier strips: the weapon holds its aim to p=.5, then kicks once; the dart points at the foe; the spray leaves the muzzle in a cone.
Impact: medium
Effort: S

### AN-19 Specials differ by weapon and are heard
Problem: 085, 086, 099, 100. fightSprite() 2107 gives every walker the same .75-leg hop. Gunners hop, land, then fire. Airborne fighters do nothing special. The charge-up is silent, and the special uses the ordinary hit sound, 28% of which are dropped in crowds. The leap raises no dust.
Change (drawing and sound only; p and dur stay):
- fightSprite(): `const wk=WEAPON(u.sp),ran=u.sp.range>40||wk==="spray",U0={bite:.75,sting:.15,pinch:.3,toss:.5,kick:1}[wk]??.75,DX={sting:.45,pinch:.3}[wk]||0;`. up: `k>1&&!air?.75*...` -> `k>1&&!air&&!ran?U0*...`. dx: add `(k>1?DX*thr:0)`. Airborne close fighters with k>1: dy adds `-.35*back+.25*thr` (positive dy is down, 2055: they rise, then stoop). Use u.sp.range, not w.kind: hawkmoth is "throw" and morpho "swing".
- land(): when u.special, !u.sp.fly and !ran, push 4 puffs at u.x +/-10 and +/-26, y posY(u)-2, vx +/-.9, vy -.25, life 26.
- cosmetics() 1501: `sfx("hit",k)` -> `sfx(k.sp?"special":"hit",k)`. Gaps (3757): special .12, charge .2. `case"special":tone(130*r,.28,{type:"sine",to:45,vol:.4*far,pan});hiss(.12,{f:900,type:"lowpass",vol:.25*far,pan});break;case"charge":tone(330,.3,{type:"triangle",to:660,vol:.1*far,pan});break;`. stepUnits() 1228: sfx("charge",u) when the new atk has sp. netSfx() 3621: add "special" to the skip list (the guest makes it from its own hits).
Where: 1165, 1228, 1501, 2102-2107, 3621, 3757-3768.
Check: special strips for worker, bullet, stag, weta, vinegaroon and housefly look different; the Vinegaroon's boots stay down. In a crowd specials can be heard.
Impact: medium
Effort: S

### AN-20 Cards, toasts and result cards move; a merge gets its moment
Problem: 097. #rend and #pause snap in. Toasts appear without motion, and a repeated message shows nothing. The finished deal animation (fill mode "both") blocks the hover and press shift. Refresh swaps all cards at once. A slot refilled with the same knight does not deal in. A merge looks like a single card.
Change:
- CSS near 252: `#pause .page{animation:pop .16s cubic-bezier(.2,.8,.2,1)}#rend .page{animation:pop .3s cubic-bezier(.2,.8,.2,1)}@keyframes toastIn{from{opacity:0;transform:translate(-50%,-8px)}}#toast{animation:toastIn .16s cubic-bezier(.2,.8,.2,1)}`. Add `#pause .page,#rend .page,#toast` to the reduced-motion rule at 253, and place that rule after these.
- 427: `both` -> `backwards`. Add `#dock #units .hc.deal:nth-child(2){animation-delay:.05s}#dock #units .hc.deal:nth-child(3){animation-delay:.1s}`.
- toast() 2763: before clearTimeout `el.style.animation="none";void el.offsetWidth;el.style.animation="";` (as disIntro does).
- playCard() 846, inside the `dealt` block: `if(team===0&&renderHand.prev)for(const j of dealt)renderHand.prev[j]=null;`. refreshHand() 818: `renderHand.prev=[];` before renderHand().
- playCard() 845, when n>1, for each spawned u: `R.waves.push({x:u.x,team,t:0});R.pops.push({n:"Merged!",word:true,big:true,x:u.x,y:posY(u)-170,t:R.t,team});sfx("vet",{x:u.x,team});`.
Where: 252-253, 427, 818, 845-846, 2763.
Check: a dealt card moves -3 px on hover and +1 px on press. Send the same knight twice: the slot deals in both times. The same toast twice within 2.6 s replays.
Impact: medium
Effort: S

### AN-21 Heavy knights land heavy, light ones stop pattering
Problem: 082, 083, 100. wt (2055) comes from health only, so the Bullet Ant ("a slow giant") walks light. Body drop per step is about 6% for heavies against 7.3% for a worker. Every footfall makes one puff, hidden under the hips and tan on tan. Camel Cricket and Pseudoscorpion reach the step-length cap (1.15) and patter at about 200 steps a minute.
Change (drawing only; march speed untouched):
- 2055: `wt=sd?Math.max(id==="tworker"?.45:0,Math.min(1,Math.max((SP[id].hp-40)/140,((SP[id].size||1)-1)/.3))):0`. In sink: `(.012+.012*Math.sin(...))` -> `(.022+.028*Math.sin(...))`, and add `+W*.045*Math.max(0,q0-1.15)/.15`.
- 2115: cap `Math.min(1.15,` -> `Math.min(1.3,`.
- 2117: puff x `u.x-u.dir*24`, vx `-u.dir*.6`, vy -.3, life 24; when u.sp.hp>=140 push 3 (extra x offsets -10 and +10). Give MAPS (770-777) a `dust` colour: meadow, garden, log "226,205,165"; sand "255,236,190"; creek "190,215,225"; porch "196,170,126". Use it at 2564 for plain puffs.
Where: 770-777, 2055, 2115, 2117, 2564.
Check: rhino body travel is about 10 units a step (was 7), worker unchanged. Camel about 180 steps a minute; planted-foot drift under 1 unit; legs never pull straight.
Impact: medium
Effort: S

### AN-22 Knight picture data fixes: stray dung ball, Pseudoscorpion claws, stiff arms
Problem: 082, 083. draw() 2561 spins a stray ball over the Dung Beetle's front boot, though he already carries the chained one. The Pseudoscorpion's marching painting has enclosed clear patches in both claws (383 and 368 px), so the arena shows through. The Fire Ant's arms swing 5 degrees and its spear follows the wrong arm. The Dung Beetle's chained ball swings only 6 degrees.
Change (drawing only):
- 2561: `if(u.sp.ball)` -> `if(u.sp.ball&&!sheet)`. Keep `ball:1` in SP (WEAPON reads it). Do this one first: it is one word.
- tools/rig/export_side.py one(), before recolor(), for "pseudo" only: fill the enclosed clear areas inside the two claws with the median colour of their edge; re-export pseudo only and replace its WALK_SIDE entry. Match the solid rust claws on the scorpion sheet in knights/final.
- WALK_SIDE.fire.a (2004): held `[1,-188,-28,68,-5]` -> `[0,-188,-28,-34,-20]`, swing `[5,5]` -> `[6,14]`. WALK_SIDE.dung.a: swing `[6,9]` -> `[12,9]`. Same change in tools/rig/side.json "arm", in its own picture coordinates (fire held `[1,20,132,183,147]` -> `[0,20,132,118,137]`).
Where: 2004, 2561, tools/rig/export_side.py, tools/rig/side.json.
Check: dung, pseudo and fire walk strips on two arenas. The spear shaft and the chain stay straight; if the shaft bends, keep the old fire values.
Impact: medium
Effort: M

### AN-23 Flyers land with bent knees, lean with speed and really beat their wings
Problem: 082, 088, 091. A landing flyer swaps to side-on within 5 frames and stands stiff, with no dust. Climb, cruise, hover and dive share one lean and one wing speed (2106-2107). Butterfly wings cover 30 degrees against 40 for bees. Legs hang still in the air.
Change (drawing only):
- gait() 2111, for flyers: `if(u.alt>4)u.up=1;else if(u.up){u.up=0;u.landT=n;/* 3 puffs at posY(u)-1 */}`. 2112: `if(u.atk||` -> `if(u.atk||u.sp.fly&&u.restT>0||`; the same condition in 2113's target, so a resting flyer stays squared up and breathing.
- fightSprite(), dy: add `.16*Math.sin(Math.PI*Math.max(0,Math.min(1,(lastT-(u.landT??-1e9))/260)))` (positive dy lowers the hips; gait's n is lastT, so use lastT, not clock).
- gait(): `u.fv=(u.fv||0)+(Math.min(1,Math.abs(dx)/dt/150)-(u.fv||0))*(1-Math.exp(-dt*5)); const up=u.alt-(u.gA??u.alt);u.gA=u.alt;u.beat=(u.beat||0)+dt*(BEAT[u.sp.cls]||6)*(up>.3?1.4:u.dive>0?.4:1);`. fightSprite(): `.3*air` -> `(.08+.26*(u.fv||0)+(u.dive>0?.25:0))*air`; `beat:clock*(...)+u.id*.37` -> `beat:(u.beat||0)+u.id*.37`.
- poseBig() 2060: for monarch, morpho, atlas and swallowtail use `b0-(b1-b0)*.6` in place of b0 inside MIXF(b0,b1,d). 2068: `.05*Math.sin(f.beat*P2*.25+far)` -> `.12*Math.sin(f.beat*P2*.25+far*2.2)`.
Where: 2060, 2068, 2106-2107, 2111-2113.
Check: the knee bend shows once per landing. Monarch strip: wings travel about 48 degrees, no gap at the shoulder. Wings do not jump when a dive starts.
Impact: medium
Effort: M

### AN-24 A living arena
Problem: 100. bake() paints the arena once: over 6 s only the two flags change, and they sway less than 1 degree.
Change (drawing only): in draw(), after the flags (2507), when !calm draw 14 motes from index and clock alone (no stored state): x=(i*97+clock*v)%WW, y between 180 and 520 with a sine drift, radius 1.5-2.5, alpha .25-.5. By R.map.art: garden and log small leaves (PAL.leaf[0]); creek glints; sand fast grains; porch pulsing fireflies; any other pale seeds. Flags 2507: `ctx.rotate(sway*.01)` -> `ctx.rotate(sway*.03);ctx.transform(1,0,sway*.04,1,0,0);`.
Where: 2505-2507.
Check: two shots a second apart with no knights differ on every arena, and do not with reduced motion. Motes never read as projectiles. Frame time rises by less than .3 ms.
Impact: medium
Effort: S

### AN-25 Capes, scarves and breath
Problem: 083, 090, 100. The side-on march is one painting in six slices, so scarves and capes look like boards. Waiting knights barely breathe (.3 screen px at the worker's helmet).
Change (drawing only):
- poseBig() 2073-2074: for `w.cape||id==="bullet"` slices n 6 -> 10, and add to dip(x): `nk*W*(id==="bullet"?.1:.05)*Math.min(2,Math.max(0,-r-.5))*Math.sin(f.br*3+r*3)`. For everyone add `(1-W)*nk*.02*Math.min(4,r*r)*Math.sin(f.br*1.7)`. If a weapon visibly waves, lower .05 to .03. (Only worker, fire and katydid have w.cape in the rig.)
- 2075: vertical scale `1+W*(...)` -> `1+S*.012*Math.sin(f.br)+W*(...)`.
- fightSprite() 2106: while !at, lean `.018*br` -> `.035*br` and dy `.018*br` -> `.03*br`.
- animPose() 2128: `return calm&&!u.atk?spr:fightSprite(u,clock);` -> `return fightSprite(u,calm?u.id:clock);`, so reduced motion keeps real steps and the side-on view. The flinch (hitT) is on the real clock, so force hit to 0 when calm.
Where: 2073-2075, 2106, 2128.
Check: bullet-walk strip: the scarf's outline changes between frames, with no seams between slices. Idle helmet travel is 1.5-2 px on the phone.
Impact: low
Effort: M

## Dropped
1. 084 raise BODY 34 -> 44: changes who can hit whom to fix a picture. AN-17 pulls the weapons back instead.
2. 101 KC.wave.first 6 -> 1: moves the whole wave schedule; a balance decision, not animation.
3. 101 botT 0 -> 1.2: opening balance; AN-10 solves the player's half.
4. 088 hold the rule's dive until impact, slow the real take-off, brake the descent: all change how long flyers can be hit. AN-11 and AN-23 give the look without touching combat.
5. 088 the Forager never flies: no player can field one (deckPool, 803, leaves it out; hatch() has no caller; hired workers are only a count, 799).
6. 099 give back a staggered special (t.swings--): more specials land, which breaks the "no harder hits" rule.
7. 099 dossier damage bar and 096 Sunbeam card text: both look right, but they are dossier and card wording. Pass them to the UI and text specs.
8. 090 slack in the queue rule (u.qT): changes movement. Recount the twitches after AN-05's spread() fix first.
9. 095 shake assignments at 967 and 1082: resolveClash() and nestRally() have no caller, so they never run.
10. 091 whole-figure turn squash (width down to 40%): a paper-thin knight hides the approved art; AN-05 makes the turn rarer and quicker.
11. 092 a different entry sound for heavy cards, and mole dust height: smallest gain of the entry findings.
12. 087 wings folded on death, and fading the body's ring: untested on butterflies and slight. Look again after AN-16.
13. 082 per-species lean table (WALK_LEAN): .03-.05 rad is hard to see at phone size; AN-21 separates the walks by weight.
14. 093 clearing stray specks in nest pictures: do it when the nest art is next exported.
15. 100 antenna shear in three head strips: many joints for a few pixels at phone size.

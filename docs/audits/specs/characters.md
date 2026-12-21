# ANTHOLD Versus: character specs (audits 001-022)

Line numbers are those of code.html, identical in versus.html (commit 372831f). Edit versus.html, then run `python build-app.py`.
Ranked by player impact per hour. Drawing or text only unless a spec says COMBAT; only CH-25 is COMBAT.
"Tried" = an auditor ran it in a scratch copy. "Untried" = check by eye before keeping. The spec writer checked the code but applied nothing.
Art specs (CH-18 to CH-21) edit tools/rig and need OpenCV, which is not installed on this PC: `python -m pip install opencv-python-headless` (free). Back up versus.html first. Order: export_big.py, export_side.py, build-app.py. Always pass the knight ids, so other art is not re-encoded.
Suggested code order: CH-01, 03, 07, then CH-14 before CH-06 and CH-10 (they use `grow`), CH-05 before CH-08 (both edit land()).

### CH-01 Damage over time must not bleach knights
Problem: burn, poison, venom, Wildfire, Hailstorm, Sunbeam and Tornado call hurt() every tick; each call sets flash=6, so the whole knight is a pale silhouette for seconds and keeps flinching (017, 020: up to 6.9 s unbroken).
Change: line 1070, `t.flash=6;` -> `if(kind==="hit"||a>=1)t.flash=6;`. Per-tick damage is well under 1 (largest: sun, 24 a second = 0.4 a tick). Boulder 45, quake 10 and the kamikaze burst still flash.
Where: hurt(), 1070.
Check: Fire Ant v beetles, and Wildfire: knights keep full colour; a sword blow still flashes. Tried.
Impact: high
Effort: S

### CH-02 Bars, role badges, stars and chevrons above the knights, readable, in one row
Problem: draw() paints them at 2552-2555, but knights are queued by sprite2() and painted later by flush() (3867), so bodies cover them: 39% of bars at least half hidden, about 40% of role marks visible (012, 016, 022). The role mark is 7.6 px, chevrons print over stars, gold on sand is 1.3:1 (011, 012, 016, 022). Every bar is 32 wide whatever the health (013). Insects get knight-size bars that float above them (015).
Change:
1. Line 2551: `(sheet?sh*headroom(u.sp):0)` -> `(sheet?sh*headroom(u.sp):sh*.3)`; after it add `u.topY=ty;`. At the start of the loop body (before 2530) add `u.topY=null;`, so buried, pupa and cocoon units get no marks.
2. Delete 2552-2555. At the top of drawOver() (after 2690) call `drawMarks();`:
```js
function drawMarks(){const k=DPR()/scale; // k: one CSS px in world units (scale already includes DPR here)
  for(const u of R.units){if(u.dead||u.topY==null)continue;
    const troop=isTroop(u.sp),st=u.star||1,hurt=u.hp<u.maxHp||troop&&R.t-(u.engT??-9)<.15,H=u.sp.hp*(1+KC.merge*(st-1)),
      bw=troop?Math.round(Math.max(22,Math.min(48,14+2.2*Math.sqrt(H)))):18,y=Math.max(u.topY,(VIEW.top*DPR()-oy)/scale+30*k),col=TEAMC[u.team];
    if(hurt){const by=y-9;ctx.fillStyle=INK;ctx.fillRect(u.x-bw/2-1.5,by-1.5,bw+3,8);ctx.fillStyle=BONE;ctx.fillRect(u.x-bw/2,by,bw,5);ctx.fillStyle=col;ctx.fillRect(u.x-bw/2,by,bw*Math.max(0,u.hp/u.maxHp),5);}
    if(!troop)continue;
    const r=5.5*k,bx=hurt?u.x-bw/2-r-1:u.x,cy=y-(hurt?6.5:r+2),ro=roleOf(u.sp),s=r*.55; // an 11 px badge
    ctx.fillStyle=col;ctx.strokeStyle=INK;ctx.lineWidth=1.3*k;ctx.beginPath();ctx.arc(bx,cy,r,0,7);ctx.fill();ctx.stroke();
    ctx.fillStyle=BONE;ctx.beginPath();if(ro==="r")ctx.arc(bx,cy,s,0,7);else if(ro==="w")ctx.rect(bx-s,cy-s,2*s,2*s);else{ctx.moveTo(bx,cy-s*1.1);ctx.lineTo(bx+s*1.1,cy+s*.8);ctx.lineTo(bx-s*1.1,cy+s*.8);}ctx.fill();
    if(u.vet||st>1){ // rank row: chevrons left, stars right, on an ink pill
      const sw=st>1?st*11*k:0,vw=u.vet?13*k:0,W=sw+vw+6*k,ry=y-(hurt?12:2*r+4)-8*k,x0=u.x-W/2;ctx.fillStyle=INK;ctx.beginPath();ctx.roundRect(x0,ry-7*k,W,14*k,7*k);ctx.fill();ctx.fillStyle=ctx.strokeStyle="#e2b33c";
      if(u.vet){ctx.lineWidth=2*k;for(const o of[-3,1]){ctx.beginPath();ctx.moveTo(x0+4*k,ry+(o+3)*k);ctx.lineTo(x0+9*k,ry+o*k);ctx.lineTo(x0+14*k,ry+(o+3)*k);ctx.stroke();}}
      if(st>1){ctx.font=`700 ${12*k}px system-ui,sans-serif`;ctx.textAlign="center";ctx.fillText("★".repeat(st),x0+3*k+vw+sw/2,ry+4*k);ctx.textAlign="start";}}}}
```
Keep the bar width based on u.sp.hp: the online guest's maxHp is always 63.
Where: draw() 2527-2555, drawOver() 2689.
Check: a crowd of 12 at 844x390: every hurt knight shows a whole bar; badges readable; a merged veteran shows chevrons and stars side by side, not cut by the score bar. Drawing marks after flush: tried (022). This layout: untried; if packs look cluttered, skip the badge while `u.atk`.
Impact: high
Effort: M

### CH-03 Flyers and the Major stop swapping to mismatched side paintings
Problem: the marching art (WALK_SIDE) contradicts the approved art. Ladybug loses its wings and turns neon, Hawk Moth has no atlatl, Atlas's bow is cut, Bumblebee loses staff and lantern, Fruit Fly has no mouth grille, Alate is grey (002, 003, 004, 007, 008). The Major marches with no tower shield, then a huge one appears (008, 010, 019).
Change: remove these keys from the WALK_SIDE JSON on line 2004: ladybug, monarch, morpho, atlas, hawkmoth, swallowtail, fruitfly, housefly, horsefly, botfly, robberfly, honeybee, killer, forager, carpenter, bumble, wingedant, alate, major (19 keys). No code change: poseBig (2054) then sees `ready(undefined)`=false and uses the jointed sheet body. Do it with a short script: JSON-parse the line, delete, write back. In export_side.py make the default id list (`sys.argv[2:] or list(LM)`) skip the same ids.
Where: 2004; tools/rig/export_side.py, main.
Check: land each flyer and march the Major: wings, shield and weapons stay on, feet do not slide, nothing pops when a fight starts. Flyers only use side art when landed, so risk is low. The Major's walk is untried: if it looks stiff, restore his key and add before the leg loop (2064) `if(sd&&id==="major")part("off",...at([-6,-44]),B,.8,.8);`. Bonus, measured: about 338 KB off the file.
Impact: high
Effort: S

### CH-04 Card and deck portraits show the whole knight, in its field pose
Problem: the deck collection shows only head and chest in the corner of the circle (62 px image in a 40 px circle); merge cards are headless; hand portraits are 35 px knights in loose frames; flyers stand on the ground; cards you cannot afford yet are washed out (019; also 009, 010).
Change (all tried in audit 019):
- Line 2813: inline `width:62px;height:62px` -> `width:100%;height:100%`.
- Line 2764, replace icon():
```js
const ICONS={},icon=sp=>{if(!hasAnim(sp)||!WALK_RIG[sp.id])return bugSprite(sp,1).toDataURL();if(ICONS[sp.id])return ICONS[sp.id];
  const Q=WALK_RIG[sp.id].big||1,s=document.createElement("canvas");s.width=250*WALK_R*Q;s.height=178*WALK_R*Q;poseBig(s,sp.id,0,sp.fly?{pad:18,s:1,air:1,lean:.3,beat:.25}:{pad:18,s:1});
  const b=spriteBox(s),H=Math.max(b.h*1.04,Math.min(b.w,b.h*1.32)/1.1),c=document.createElement("canvas");c.width=Math.round(H*1.1);c.height=Math.round(H);c.getContext("2d").drawImage(s,(c.width-b.w)/2-b.x,(c.height-b.h)/2-b.y);return ICONS[sp.id]=c.toDataURL();};
```
  spriteBox is a const at 3463: fine at run time, but icon() must not run while the script is still loading.
- After line 479 add `#dock #units .hc .cart img.pix{object-fit:contain;object-position:50% 50%;transform:none}`.
- Line 417: delete `#dock #units .hc.poor .cart,`. Line 287: `saturate(.55)` -> `saturate(.8)`.
Where: 287, 417, 479, 2764, 2813.
Check: deck screen, a merge hand of beetles, food at 0; at 844x390 and 667x375. Heads, weapons and wings visible.
Impact: high
Effort: S

### CH-05 Shots leave the weapon, and blows land on the body of the knight you see
Problem: shots start at posY-6 (boots) and hits burst at posY-8 (ankles); nozzles and bows are 60 to 90 units higher (003, 008, 012, 014). Dart, arrow, glue and acid are all one 3.2-radius dot, painted under the knights. Hits and numbers ignore the file shift u.sx, so they land in empty space (022).
Change: leave s.x and s.y alone, so flight time and balance do not change.
```js
// after line 1547
const liftOf=e=>e&&e.sp&&e.sp.id?isTroop(e.sp)?60*Math.pow(e.sp.size||1,.6):10:0; // nests, walls and nest guards: 0
const shotK=s=>{const a=(90-s.life)*7;return a/(a+Math.abs(s.t.x-s.x)+1);}; // share of the flight done
const shotUp=s=>s.src?MIXF(liftOf(s.src),liftOf(s.t),shotK(s)):0,shotDX=s=>s.src?MIXF(s.src.sx||0,s.t.sx||0,shotK(s)):0; // the guest's shots have no src: the host already lifted them
```
- 1147: puff y `posY(u)-6` -> `posY(u)-6-liftOf(u)`, its x plus `(u.sx||0)`.
- 1165: `x:t.x` -> `x:t.x+(t.sx||0)`, `y:posY(t)-8` -> `y:posY(t)-Math.max(8,liftOf(t))`, ax plus `(u.sx||0)`, `ay:posY(u)-Math.max(8,liftOf(u))`. 1161: both pops `t.x` -> `t.x+(t.sx||0)`.
- Move the loop at 2563 into drawOver(), before the hits loop (2697). Per shot: `const x=s.x+shotDX(s),y=s.y-shotUp(s),a=Math.atan2(s.y-(s.py??s.y),s.x-(s.px??s.x-1));`. Glue or acid (`s.sp.glue||s.sp.shred`): three trailing droplets, r 5, 3.5, 2.5, 7 apart. `s.sp.dazzle`: 4-point star r 7. `s.sp.guard`: today's dot. Otherwise an 18-unit INK shaft, width 3, with a 6-unit point in TEAMC[s.team] and a BONE rim. Trail stroke TEAMC[s.team].
- 1165 add `far:u.sp.range>40`; 2700 add `&&!k.far`, so no second stream follows a shot that already landed.
- Online: 3636 `enc(t.y+300,2)` -> `enc(t.y-shotUp(t)+300,2)`; 3688 add `team:vx<0?1:0` to the pushed shot.
Where: strike, land, draw, drawOver, netSnap, netApply.
Check: Nasute, Vinegaroon, Monarch and Atlas strips: the shot leaves the nozzle or bow and strikes at chest height; nest arrows unchanged; `node versus-sim.js` shows no shift. Lifted drawing only; untried.
Impact: high
Effort: M

### CH-06 Small knights in front, front lines apart
Problem: the draw sort uses dep(), equal for all, because 1519 and 3701 always set u.ly and so skip laneY's rank offset (1549). In a staged mixed crowd Bark and Worker Termite were 8% visible (009, 010, 022). spread() files each team without looking at the other, so the two front knights overlap (022). File gap and stride ignore merged size (013, 022).
Change:
- 1549: `laneY=u=>u.ly??LANE_DY[u.lane??2]` (offset removed; posY, shots and auras stay as they are now). 1552: `dep=u=>laneY(u)+(u.sp&&!u.isWall?Math.max(-9,Math.min(9,(1.1-(u.sp.size||1))*24))+((u.id*7)%3-1)*2:0)` (big ones a step back, small ones and insects a step nearer).
- 2527 sort: `(b.sp.size||1)-(a.sp.size||1)||dep(a)-dep(b)`.
- spread() (3842), before the loops:
```js
const fr=t=>{const d=t?-1:1;let m=null;for(const u of R.units)if(u.team===t&&!u.dead&&isTroop(u.sp)&&(m==null||(u.x-m)*d>0))m=u.x;return m;},fa=fr(0),fb=fr(1),fg=fa==null||fb==null?1e3:fb-fa,push=fg>-80&&fg<80?Math.min(40,(80-fg)/2):0;
```
  In 3845 add `const x0=u.x-d*push;` and use x0 for u.x in `lim==null?u.x`, `Math.min(u.x,lim-gap)` and `Math.max(u.x,lim+gap)`. Multiply gap by `grow(u)` (CH-14).
- 2114: in step, `*depthK(u)` -> `*grow(u)`, so big boots do not slide.
Where: 1549, 1552, 2114, 2527, 3842-3845.
Check: 12 mixed scorpions v bees: every knight at least 30% visible, short weapons still seem to touch, gaps open smoothly. Size sort, dep offset and front gap: tried together (022: knights under 30% visible fell from 6% to 0%). The size-based offset: untried.
Impact: high
Effort: S

### CH-07 Remove the Dung Beetle's second ball
Problem: the bug-era BALL spins over his boot beside the real flail (002, 014).
Change: line 2561 `if(u.sp.ball)` -> `if(u.sp.ball&&!hasAnim(u.sp))`. Keep `ball:1` in SP.
Where: 2561.
Check: Dung walk and attack: one ball only.
Impact: medium
Effort: S

### CH-08 Hits and shouts match the weapon in hand
Problem: 18 playable knights with blades, spears and maces fall back to "bite": CHOMP! and bite marks (014, 021; list confirmed by running the code). Swallowtail's lance says BOOM!, the Rhino's downward hammer LAUNCH!, glue and acid VOLLEY!. "shove" is missing from HITK, so guests see a bite. Shouts are also spent on insects and maggots, 13 to 22% of blows (015).
Change: beside SPWORD (1150), leaving WEAPON() for the insect art:
```js
const KHIT={worker:["sting","SKEWER!"],wingedant:["sting"],swallowtail:["sting","LANCE!"],housefly:["sting","STAB!"],fruitfly:["sting"],robberfly:["sting"],carpenter:["sting","DRILL!"],alate:["sting"],
 leafcutter:["cut"],army:["cut"],horsefly:["cut","CLEAVE!"],botfly:["cut"],field:["cut"],katydid:["cut"],camel:["cut"],mole:["cut"],stag:["cut"],bark:["cut"],
 rhino:["kick"],dung:["kick"],ladybug:["kick","BONK!"],kamikaze:["kick"],tworker:["kick"],major:["kick"],bumble:["kick","BONG!"],nasute:["spray","STUCK!"],morpho:["dust","DAZZLE!"]};
const HITOF=sp=>{const k=!sp.bug&&KHIT[sp.id]?.[0]||WEAPON(sp);return sp.range>40&&k!=="spray"&&k!=="dust"?"shot":k;};
```
- SPWORD: add `cut:"SLASH!"`; `dust:"BLAST!"` -> `dust:"VOLLEY!"` (archers).
- 1165: `kind:HITOF(u.sp)`; keep the `WEAPON(u.sp)==="toss"` hop test. 1161: word -> `KHIT[u.sp.id]?.[1]||SPWORD[HITOF(u.sp)]||"SMASH!"`; condition -> `isTroop(u.sp)&&isTroop(t.sp)&&(u.special||d>=18)`.
- drawOver(), beside "sting" (2702): `if(kind==="cut"){ctx.strokeStyle=BONE;ctx.lineWidth=4;ctx.beginPath();ctx.arc(k.x-k.dir*10,k.y,22,k.dir>0?-1:Math.PI-1,k.dir>0?1:Math.PI+1);ctx.stroke();}`.
- sfx "hit" (3761): before the final else add `else if(k==="cut"){hiss(.09,{f:3400*r,q:1.2,vol:v,pan});}`.
- 3565 HITK: append `"cut"` at the END (the order is used online).
Where: 1150, 1161, 1165, 2702, 3565, 3761.
Check: special strips for Field, Ladybug, Nasute, Housefly; no CHOMP! from any knight; no callout over a maggot. Untried.
Impact: high
Effort: S

### CH-09 Free insects wear their owner's colour and are explained
Problem: wave insects and maggots are drawn in black and the enemy's red on both sides, with no ring: average colours are practically equal (011, 015, 020). Three spawn 16 units apart and overlap. Nothing in battle explains them (015).
Change:
- 2142: `B=team?EMBER:INKC,A=team?INKC:EMBER` -> `B=isTroop(sp)&&team?EMBER:INKC,A=isTroop(sp)?(team?INKC:EMBER):TEAMC[team]`. Black with blue marks is yours, red marks theirs. Tried. (bug_* and maggot use this path, not SPECIES_MODEL: confirmed.)
- spread(): after the existing loops, file each team's `!isTroop(u.sp)&&!u.sp.forage&&!u.dead` units with the same easing and gap 34. Untried.
- 1516, end of the block: `if(R.waveT===KC.wave.first+2*KC.wave.every)say(-1,"Small insects join both sides for free every 20 seconds");` (the second wave, when the coach is usually done).
- 583: end at "You can field 12 knights." and add `<p><b>Small insects.</b> Three join each side for free every 20 seconds. They are weak and do not count toward your 12 knights. Maggots hatch from a Botfly's victims.</p>`.
Where: 583, 1516, 2142, 3842.
Check: own and enemy insects told apart at 844x390 in every colony; the toast appears once, at 26 s.
Impact: high
Effort: S

### CH-10 Foot rings that read on any floor, and team-coloured bursts
Problem: ring contrast is 1.5 to 1.9:1 and the line 1.6 px; Ant armour equals enemy red (011). The ring ignores star and veteran size (013, 016). Splats, bursts and shockwaves use INK for your side, not blue (011).
Change:
- 2546: rx `31*Math.pow(u.sp.size||1,.6)*grow(u)*hk`, ry `7*grow(u)*hk`, fill alpha `.3*hk` -> `.45*hk`; stroke INK lineWidth 6, then TEAMC lineWidth 3.5. If `u.star>1`, stroke a second ellipse (rx+5, ry+2) in #e2b33c, width 2. Add a facing arrow: TEAMC triangle with INK edge, tip at `u.x+u.dir*(rx+9)`, base at `u.x+u.dir*rx`, half height 5.
- 2521 `f.team?EMBER:INK` -> `TEAMC[f.team||0]`; 2698 `col=k.team?EMBER:INK` -> `col=TEAMC[k.team?1:0]`; 2720 `w.team?EMBER:INK` -> `TEAMC[w.team?1:0]`.
Where: 2521, 2546, 2698, 2720.
Check: Ants v Ants on sand and Butterflies v Butterflies at night: sides told apart from the feet alone. Untried.
Impact: medium
Effort: S

### CH-11 Nests: show the owner, stop the grey crumble, sit in the ground
Problem: hurtBase sets flash=8 every crumble tick, so nests are pale and shaking from 4:00, and stay pale after the round because the countdown stops (018). Your Ant nest flies red; both captions are black (011, 018). Caption outlines have spikes (020). Damage from 70% to 30% hardly shows; the contact shadow is hidden; pixel edges are uneven (018, 020).
Change:
- 1076 `b.flash=8` -> `b.flash=kind==="ot"?Math.max(b.flash,3):8`. In the loop at 2500 add first `if(R.over&&b.flash>0)b.flash--;`.
- 2408 and 2480: add `x.lineJoin="round";`. 2409 and 2481: before fillText `x.fillStyle=TEAMC[i];`.
- 2506, after the pole: pennant `(x,g-150),(x+dir*46,g-139),(x,g-128)`, fill TEAMC[i], stroke INKC 2.5.
- 2502: `.32` -> `.45`, `ellipse(0,-2,w*.44,9` -> `ellipse(0,-1,w*.49,14`. 2503: `ctx.imageSmoothingEnabled=false` -> `ctx.imageSmoothingEnabled=true;ctx.imageSmoothingQuality="high"`.
- 2511: `if(k>.6&&Math.random()<.1)` -> `if(k>.3&&Math.random()<(k>.7?.16:.06))`.
- The Fly banner looks like a bee: in nestFrame (2000), for flies and st<3, fill (43,88,30,42) #3a3638 and draw sigilImg("flies") at (44,90,28,35); store in NEST_FR only once that image is ready.
Where: 1076, 2000, 2408-2409, 2480-2481, 2500-2511.
Check: overtime from 4:00 and the winning moment: full colour, small shudder. Mirror match: owner clear without the caption. Pennant, captions, shadow, smoothing and lineJoin: tried; the rest untried.
Impact: high
Effort: S

### CH-12 Scorpion tails strike forward; butterfly wings lift; look-alikes beat their own rhythm
Problem: in fights the Emperor's and Deathstalker's tails hang behind them, and every sting swings away from the foe (006). In flight the front butterfly wing hangs over the legs (003). Monarch and Morpho, and three of the flies, are near-identical shapes with one shared wing beat (009).
Change:
- 2062: `if(w.tail&&!sd){const sc=SP[id].cls==="scorpions"&&id!=="vinegaroon",mv=sc&&w.tail[0]>0;part("tail",...at(mv?[id==="deathstalker"?-14:-w.tail[0],w.tail[1]]:w.tail),B*.6+flow*.6+(sc?-.3*back+.35*thr:.3*back-.42*thr),mv?-1:1);}`. Tail roots confirmed in WALK_RIG: emperor +19.9, deathstalker +23.9, bark -18.7.
- 2060, in the wing angle: add `-(i===0&&SP[id].cls==="butterflies"&&id!=="hawkmoth"?.35*N:0)`.
- 2107: `BEAT[u.sp.cls]||6` -> `BEAT[u.sp.id]||BEAT[u.sp.cls]||6`. 2129: add monarch:2.6, morpho:1.3, swallowtail:3.4, hawkmoth:7, atlas:1, fruitfly:10, housefly:7, horsefly:3.5, botfly:5, robberfly:2.5.
Where: 2060, 2062, 2107, 2129.
Check: emperor, deathstalker and bark attack strips: the tail arcs over the head and stabs toward the foe, no gap at the root. Butterflies: both wings up. Tail: tried. Wing and beats: untried; lower the Hawk Moth and Fruit Fly beats if they flicker at 60 fps.
Impact: high
Effort: S

### CH-13 True colony and species text
Problem (021, confirmed by running the code): Ants "Cheapest army" have the dearest default deck (37 food; butterflies, flies, bees 20). Termites "slowest" average speed 0.81; beetles 0.66, scorpions 0.71. Scorpions have no hatch delay. DEPLOY.bees.cd is read only by the old hatch code (1034), not by playCard(). Dung says four times, siege is 2.5. Hawk Moth is pushed at half by a Gale and fully by a Tornado (1324, 1332). Carpenter does exactly 2x to walls. Bees advertise a Forager that deckPool() excludes.
Change (text only):
- 614 pro "Most bodies per card; crowds climb into ladders to reach flyers". 615 pro "Armor takes a bite out of every blow". 619 con "Expensive: only a few on the field at once". 621 con "Slow on foot, light on damage". 676 bees how "The hive: ready to fight the moment they are played".
- desc: 625 "Three spears for one card. Strength in numbers."; 626 "Its ember glaive sets enemies burning for 4 seconds."; 630 "Swings a great ball flail: two and a half times the damage against a nest, and it shoves walkers aside."; 638 "Tunnels under the fight, surfaces near the enemy nest and hits it 2.5x as hard."; 653 "Its antler poleaxe adds a tenth of the victim's full health to every blow."; 655 "A heavy night flyer: a Gale moves it only half as far."; 663 "Bores into wood: double damage or better against nests and walls."; 665 "Tower shield up, great mattock ready: it holds the line."
- dossier(): 2890 `c.species.map(` -> `c.species.filter(id=>!SP[id].forage).map(`; visible text -> `${s.desc}` only (keep the title attribute); append ` · ▲ ${airShort(s)}` to .meta. 2885 "Class" -> "Colony", "All classes" -> "All colonies".
- 580: add "Stars show how many were merged. Gold chevrons mark a veteran: a knight with 3 kills (2 for ants and bees), +15% health and damage." 1084: the comment says +30%, correct it to +15%.
Where: 580, 614-676, 1084, 2885-2890.
Check: dossier at 844x390: no entry cut after two lines; Bees show 4 knights. disChips() parses only disaster text, so nothing else depends on these strings.
Impact: high
Effort: S

### CH-14 Merged and veteran size stays inside the species ladder; the online guest sees stars
Problem: a veteran (+15%) is drawn 1.18x, bigger than a 2-star (+60%) at 1.15x; together up to 1.53x, taller than the Emperor (010, 013, 016). netSnap sends vet but not star, so the guest sees no stars at all (013, 016; confirmed at 3633 and 3685, not run online).
Change:
- After 1084: `const grow=u=>(u.vet?1.05:1)*(1+.08*((u.star||1)-1));` (maximum 1.22). Use it in place of the star and vet factors in 1550 (px), 2529 (px) and 2543 (sz); delete VET.scale.
- 3633: `17*(u.lane??2)` -> `17*((u.star||1)-1)`. 3685: `u.lane=tv/17|0;` -> `u.star=(tv/17|0)+1;u.lane=0;`. The largest value, 16+34=50, fits one character; LANES is 1.
- 845, when n>1, both teams: push promote()'s 10 gold puffs (1087) around each new knight. 1088, inside the 6-second check: `if(u.team===0)toast(u.sp.name+" is now a veteran: +15% health and damage");`.
Where: 845, 1084-1088, 1550, 2529, 2543, 3633, 3685.
Check: a line-up of plain, veteran, 2-star and 3-star veteran Workers beside an Emperor: none taller than him. Encode 17*2+16 and decode: star 3, toss 16. Both players need this version. Makes knights smaller, never bigger.
Impact: high
Effort: S

### CH-15 Status symbols you can see
Problem: stun and poison marks are painted under the knight (0 visible px on several species); slow and lethal venom have none; heal, dazzle and song never show; the leaf blocks shots in silence (017).
Change:
- Delete 2556-2558; move 2559 (root) into the drawMarks loop with y = `posY(u)+dep(u)-laneY(u)`.
- auraBuffs(): 1111, where a chirp applies, `b.songT=R.t`; 1112 `if(b.hp<b.maxHp)b.healT=R.t`; 1115 `b.dazT=R.t`.
- In drawMarks() (CH-02), per unit and before the `!troop` test, collect at most 3 in this order: stun, lethal, burn, poison, slow, then healT, dazT, songT within .1 s. Draw each 14 units wide, INK outline 2, in a row centred on u.x, 22 units above the bar (44 when there is a rank row): stun gold star #ffd257, lethal purple drop #8a4fc9, burn FLAME picture, poison green drop #6f8f3a, slow blue double down-chevron #6db1ff, heal green plus, dazzle pale blue 4-point star, song gold note.
- 1250, before `continue`: `if(R.pops.length<24)R.pops.push({x:t.x+(t.sx||0),y:posY(t)-64,n:"BLOCK",t:R.t,team:t.team});`. Beside the bar draw one green pip per remaining t.shield.
- Online only stun, burn, poison and root travel (3632). Slow, lethal and auras stay host-only; widen the flag field if online play needs them.
Where: 1111-1115, 1250, 2556-2559, drawMarks().
Check: Bark, Deathstalker, Fire Ant, Stag, Bumblebee and Leafcutter fights: the right symbol over the victim. Ship with CH-01 and CH-02. Untried.
Impact: high
Effort: M

### CH-16 Cocoons and pupae show whose they are and how long is left
Problem: pod() is a 10x16 px egg with no ring or bar, for 2.5 to 4 s; an Atlas cocoon looks like a pupa (017).
Change: replace 2531-2532 with `if(u.pupa>0||u.cocoon>0){const c=u.cocoon>0,k=c?1-u.cocoon/4:1-u.pupa/(DEPLOY[u.sp.cls].pupa||3); ... continue;}`: draw the ring as in 2546 (rx 26, ry 7), then `pod(u.x,y-24,16,26,c?"#e2b33c":BONE)` (new optional 5th argument, the fill, default BONE), then an arc in TEAMC[u.team], radius 31, centred on the pod, from -PI/2 through 2*PI*k, width 4. The online guest gets pupa and cocoon as 1, not seconds: draw no arc when `NET.role==="g"`.
Where: 2265, 2531-2532.
Check: Butterflies v Beetles: owner and remaining time readable; timings unchanged. Untried.
Impact: medium
Effort: S

### CH-17 Belt and hips no longer stretch in the walk
Problem: sideBend treats the torso as a thin line, so the arm swing drags the buckle into an egg: 30 px from the centre the arm has 29% of the pull on the Camel, 65% on the Field Cricket (005).
Change: line 2018, the `t=` term: `Math.min(...)+1` -> `Math.max(1,Math.min(...)-18)` (same three distances inside).
Where: sideBend(), 2018.
Check: walk strip of every knight still in WALK_SIDE after CH-03 (22): round buckle, arms still swing, no tear at the shoulder. If an arm goes stiff, use 12. Untried.
Impact: medium
Effort: S

### CH-18 Marching colours match fighting colours (export_side.py)
Problem: knights change colour when a fight starts. The Fire Ant's cape is 91% red fighting, 4% marching; the Worker's 97% and 40% (001). Bark and Pseudoscorpion march near-black maroon (006). Nasute marches grey (008). Stag, Dung, Rhino and Bombardier have purple dirt (002), crickets a purple fringe, and the Field Cricket's black breastplate goes green (005).
Change in tools/rig/export_side.py: `recolor(b, ra)` -> `recolor(b, ra, k)` (one caller, in one()).
- Dark source: `lo, a0, r0 = (.06, .03, .05) if k in ("bark", "pseudo") else (.16, .08, .1)`; use lo in n's `g[..., 2] > .16`, and a0, r0 in `(g[..., 2] - .08) / .1`. For pseudo `.35 * dh` -> `.35 * np.clip(dh, -30, 30)` (the rope stays rust).
- Just before the return, with H, S, V = the channels of g: stag, dung, rhino, bombardier: S *= .1 where H > 260 or H < 20; camel, field, katydid, weta, mole: S = 0 where 260 < H < 340 and V < .5; nasute: where S < .38 and .30 < V < .86 set H = 34, S = .45.
- side.json, new top-level keys (one() reads `C[n]`, so both must exist): `"cape":{"fire":[[[45,50],[130,50],[134,86],[118,92],[45,98]]],"worker":[[[60,22],[125,22],[172,82],[160,92],[120,85]]]}` and `"dark":{"field":[[[115,104],[142,106],[141,134],[117,134]]]}`; add the Camel's two chest panels by eye.
- In one() after recolor: inside area(sh, g("cape")) eroded by el(2*U+1), paint RGB (188,34,22) x min(1, .72 + .28*brightness/110), premultiplied by alpha. Inside area(sh, g("dark")), multiply green pixels (G > 1.1*R and G > 1.3*B) by .2.
Run: `python tools/rig/export_side.py preview.png fire worker bark pseudo nasute stag dung rhino bombardier camel field katydid weta mole`.
Where: recolor(), one(), side.json.
Check: the preview beside the fight art; Bark and Pseudo median brightness within .08 of it. Capes: tried; the rest untried.
Impact: high
Effort: M

### CH-19 Marching gear matches fighting gear (side.json, export_side.py)
Problem: the Field Cricket marches without its blade (005). The Deathstalker carries a spear but fights with wrist blades (006). The Rhino's hammer is another shape on the other side (002). The Leafcutter's leaf is half its size (001). The Pseudoscorpion has holes in both claws and the Emperor loses its hip plates (006). The Worker Termite's mattock is a stub (008).
Change:
- keep.field `[[[78,158],[92,164],[118,184],[140,193],[170,195],[170,201],[135,203],[108,194],[80,172]]]`; keep.emperor: an outline over the hip plates (about x 95-162, y 138-166).
- deathstalker: drop the shaft past the hand (x 143-224, y 140-172) and the spike (x 50-62, y 99-128); ink `[140,165,165,177,5]`; in arm, `[1,100,168,222,146]` -> `[1,140,165,165,177]`.
- leafcutter, in one() before recolor: cut the leaf `[[183,82],[199,108],[201,140],[190,168],[180,168],[168,140],[168,108]]`, enlarge it 1.5x about (183,155) (all times U) and lay it over the body.
- pseudo, in load(): alpha 255 and the median claw colour inside x 33-57, y 133-157 and x 208-231, y 144-159.
- rhino and tworker, after recolor: erase the painted tool head (rhino about x 18-62, y 100-185) and paste the head from the knight's own WALK_RIG "fore" piece, turned to the painted shaft, same length. If that takes over an hour, delete the knight from WALK_SIDE as in CH-03.
Run export_side.py for field, emperor, deathstalker, leafcutter, pseudo, rhino, tworker.
Where: tools/rig/side.json, export_side.py.
Check: march and fight side by side: same weapon in shape and size; no hole; no loose spike. Leaf: tried; the other outlines are starting values, tune them in the preview.
Impact: high
Effort: L

### CH-20 Repair the broken cuts in the fighting art (big.json, export_big.py)
Problem, visible in every fight: Leafcutter's stump arm, Army Ant's split arm, Flying Ant's torn wings and stepped staff, Bullet Ant's ghost bar (001); Housefly's torn wings and double kneecaps, Horsefly's spare stump, Botfly's loose sliver (004); Honeybee's torn wings, Carpenter's black slab and sliced drill (007).
Change, big.json:
- leafcutter: sh [625,362], el [618,466]; arm [[590,398],[576,440],[596,490],[630,480],[652,430],[642,398],[640,372],[610,365]]; fore [[620,440],[612,500],[672,548],[706,532],[712,480],[668,432],[640,425]]. Tried.
- army: arm [[640,304],[652,290],[690,256],[712,325],[745,322],[768,370],[745,388],[700,388],[688,345]]; off[1] = the same points with x -> 1024-x. Tried.
- wingedant: both wings' cut [[618,312],[645,308],[715,362],[805,455],[858,590],[838,594],[786,556],[852,640],[880,750],[868,752],[800,712],[720,652],[682,592],[632,440],[612,350]]; in wpn replace the points from [730,116] to [750,180] with [730,116],[752,138],[785,150],[930,186],[965,215],[900,219],[750,184]. Tried.
- housefly: wing 0 {"sheet":"botfly","cut":the horsefly wing cut,"pa":[410,320],"at":[432,255],"beat":[-1.75,-1.05,0],"flip":1,"k":0.76}; wing 1 the same without flip, at [280,262], beat [1.75,1.05,0]. Move the old wing 1 cut to a new "bx". leg.boot: botfly's cut, a and sole, "sheet":"botfly", "k":0.65. leg.thigh.cut [[405,350],[480,372],[496,400],[466,402],[452,425],[448,452],[393,425],[412,385]].
- horsefly: arm [[622,365],[655,452],[740,415],[722,338]], fore [[648,448],[745,418],[782,512],[716,545],[660,490]]; in bx[1], [740,397],[700,362] -> [735,410],[700,385]. botfly wing 0: [790,592],[700,522],[640,440] -> [850,625],[765,603],[700,552],[656,500],[618,425].
- honeybee: wing 0 "sheet":"forager", "cut": the forager's wing 0 cut, "pa":[560,225], "fillc":[250,238,200], "k":0.6, at [402,150], beat unchanged; wing 1 {"from":0,"at":[285,180],"beat":[0.3,-0.4,-0.12]}. Move both old wing cuts to "bx" so they leave the body; add the loose gold loop to "drop".
export_big.py, right after the "heal" fill: `for p, col in c.get("over", []): body = over(body, flat(poly(p), col))`. carpenter "over": two belt bands 12 px high and three thin skirt edges in [225,165,60]. bullet "over": [[548,330],[582,325],[584,428],[562,428]] in [200,28,22]; belt [95,22,18] at y 428-462, x 455-535 and x 600-650 (buckle clear).
code.html 2081, the Carpenter's death: `(-s[1]-4)/n` -> `(-s[1]-(w.of===2&&w.kind==="thrust"?22:4))/n`; look at the Fire and Bullet deaths too, since the same test (of 2, thrust) covers them.
Run: `python tools/rig/export_big.py preview.png leafcutter army wingedant bullet housefly horsefly botfly honeybee carpenter` (it also refreshes WALK_STEP), then export_side.py for leafcutter, army and bullet.
Where: tools/rig/big.json, export_big.py one(), 2081.
Check: rest, wind-up, blow, flight and death strips of the nine: no loose pieces or gaps. Items without "Tried" are read off the art, not rendered.
Impact: high
Effort: L

### CH-21 Lift the Flies out of black; fix wing blocks, windows and boot chips (export_big.py)
Problem: flies skip lift() because violet saturation (0.11 to 0.16) is under its .3 gate, so they read as black shapes (004). Butterfly wings have flat wrong-blue blocks and the Atlas's cream windows are holes (003). Boots borrowed from the ants carry red chips on bees, butterflies and crickets (003, 005, 007). Field, Katydid and Weta wear chunky ant boots (005).
Change:
- `def lift(a, gain, lo=.3, span=.25)`, using `(sat - lo) / span`. In src() pass lo=.04, span=.05 when sheet is flies, fruitfly, horsefly, botfly or robberfly; add "gain":1.45 to those four species in big.json.
- big.json wings[].fill: morpho (both) [13,102,225], monarch [2,83,213], atlas [0,80,192], swallowtail [23,77,164]. After the "fill" step draw 3 ink veins, width 3, from q["at"] across the patch, multiplied by m. Atlas wing 1: add "fillc":[246,238,211] (filled() closes gaps up to 25 px: check the outer notches).
- After `bi = bi * poly(b["cut"])`: `if b.get("sheet") == "ants" and me != "ants": red = (bi[..., 0] > 60) & (bi[..., 0] > 1.8 * bi[..., 1]) & (bi[..., 0] > 1.8 * bi[..., 2]); bi[red, :3] = INK * bi[red, 3:] / 255` (as a normal block).
- field, katydid, weta: leg.boot = {"sheet":"camel", "cut": the camel's boot cut, "a":[703,788], "sole":890}, no flip, k 0.690, 1.053, 1.116 (computed to keep today's boot height).
Run export_big.py for the five flies, five butterflies, five bees, field, katydid and weta, then export_side.py for field, katydid, weta.
Where: tools/rig/export_big.py, big.json.
Check: Flies on the night porch: plates separate from the ink (target about 5:1). Butterfly wings: no flat blocks. Compare with knights/final. Untried.
Impact: medium
Effort: M

### CH-22 Termite shield, wall and Wildfire look finished
Problem: the Major's shield is a blank black slab (008). The termite wall is a black tombstone with a red triangle even when it is yours, and Wildfire's flames burn about 20 px below the boots (020).
Change:
- After 2007, once: `if(WALK_IMG.major)WALK_IMG.major.onload=function(){this.onload=null;const c=document.createElement("canvas");c.width=this.naturalWidth;c.height=this.naturalHeight;const g=c.getContext("2d");g.drawImage(this,0,0);g.translate(228,114);g.rotate(.1);g.scale(1.3,1.3);const p=new Path2D(SIGIL.termites.d);g.fillStyle="#b98f5a";g.fill(p);g.strokeStyle="#f4ead2";g.lineWidth=2;g.stroke(p);this.src=c.toDataURL();};`. The "off" piece is at [155,0,162,232] in the atlas (confirmed). If a card was drawn in the instant before the swap, clear ICONS, AN_FR and spriteCache for major.
- 2517: fill `w.flash>0?BONE:"#c98a4a"`, INK stroke width 3, right third #8a5a2e (clip to the shape), three INK dots r 3; replace tri2 with a small flag in TEAMC[w.team] on top.
- 2513: `groundY(fx)-8,0,2.2` -> `groundY(fx)+dep(u)-14,0,4.5`.
Where: 2007, 2513, 2515-2517.
Check: the Major in stance and on his card; wall owner clear; flames at the boots. Untried.
Impact: medium
Effort: S

### CH-23 Light knights stop outweighing the tanks (shrink only)
Problem: Dung draws taller and wider than the Rhino (002). Bumblebee fills more screen than the Emperor; Carpenter and Honeybee match the Rhino (013).
Change: ANIM_PNG h (2002): dung 73 -> 80, bumble 71 -> 79, carpenter 78 -> 85, honeybee 71 -> 78 (a higher h draws smaller). WALK_STEP (2005): dung 76.9, bumble 77.7, carpenter 72.3, honeybee 80.0.
Where: 2002, 2005.
Check: line-up at 844x390; boots do not slide. SP.size is untouched, so reach and balance are too. export_big.py derives the same steps from h.
Impact: medium
Effort: S

### CH-24 Role and ability readable on a phone
Problem: a Monarch and a Nasute both say only "● Ranged"; a phone never shows a knight's ability in battle or in the deck builder; the role circle is taught only in the help text (012, 017, 021).
Change:
- 833: after the role name add `${sp.fly&&roleOf(sp)==="r"?" · flies":""}`.
- 2813: after the stats span add `<span class="tc-desc">${f.desc}</span>`. CSS after 481: `.tc-desc{font:500 11px/1.25 var(--body);color:var(--muted);display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden}`.
- 2858, coach step 2: "Knights march and fight whoever they meet" -> "■ beats ●, ● beats ▲, ▲ beats ■: watch the badges" (after CH-02).
- 1161: add `adv:roleMul(u.sp,t.sp)>1` to the number pop; at 2719 draw `p.n+(p.adv?" ▲":"")`.
Leave the battle card slim.
Where: 481, 833, 1161, 2719, 2813, 2858.
Check: "● Ranged · flies" fits one line at 667x375; deck rows not cut. Untried.
Impact: medium
Effort: S

### CH-25 COMBAT: thrown and sprayed weapons get their documented range
Problem: Killer Bee, Flying Ant and Alate carry javelins but stab at range 12; the Bombardier (range 34) never fires a shot. docs/UNIT-ROLES.md, which says it overrides the game, asks for 55, 60, 60 and 55 (012, 014). Ground shooters stand almost as close as melee, and flying lancers stand inside their target (012, 014).
Change:
- SP: killer range 55, role "r"; wingedant 60, role "r"; alate 60, role "r"; bombardier 55. Reword wingedant's "bites". Prices move by themselves (unitValue x1.3), and role "r" changes who beats them.
- pickTarget 1125: `reach+(e.sp.size||1)*6` -> `reach+(u.sp.range>40&&!u.sp.fly?BODY:0)+(e.sp.size||1)*6`; `(isAir(u)||isAir(e)?0:BODY*(...))` -> `(u.sp.fly&&u.sp.range<=40?.7:isAir(u)||isAir(e)?0:1)*BODY*(...)`.
Where: 629, 650, 662, 664, 1125.
Check: COMBAT numbers, full balance retest: `node versus-sim.js 6` before and after; if a colony moves more than about 5 points, tune that species' `adj`. Do it last, after CH-05 (visible shots), in its own commit so it can be reverted. Swing speed, damage and march speed are untouched.
Impact: medium
Effort: M

## Dropped
Breaks a hard rule
1. Bombardier drawn 15% larger, ANIM_PNG.h 92 -> 80 (013): knights must not get bigger.

Wrong or no longer needed
2. Forager ring, home position and boots (007): deckPool() and defaultDeck() exclude it, so nobody can play it; CH-13 stops advertising it.
3. Changing setTeam and the SPECIES_MODEL path to recolour wave insects (011): bug_* ids are not in SPECIES_MODEL (checked); the live path is 2142, fixed in CH-09.
4. Recolouring wave insects by colony (020): conflicts with "blue is you, red is them"; CH-09 uses team colours.
5. Rank or team offsets inside u.ly or laneY (009, 010, 011): laneY feeds posY, shots and the dazzle aura; CH-06 puts the offset in dep(), drawing only.
6. Brightness gains inside sideBend (019): CH-18 fixes that art at the source.

Superseded or not worth the time
7. Nest repaint pass with Pillow, 314 to 697 KB (020): try the one-line smoothing in CH-11 first; the pass is free and tried if that is not enough.
8. Species names over new knights (009): more clutter in the crowd that CH-02 and CH-06 clear up.
9. Card art sized by species, and 60 px art columns (009, 010): the trimmed portraits in CH-04 solve it; the wider column cut "Walker x3".
10. Role mark only for ranged knights, or only a halo round it (003, 010): replaced by the CH-02 badge.
11. Turning the Nasute's resting gun arm (010): an untested guess; the CH-05 glue shot now sets it apart.
12. New slim boots for the bees (007): no coordinates measured, small at phone size; CH-21 removes the red chips.
13. Cricket greens at gain 1.15 (005): undoes a deliberate readability lift.
14. Low-impact art polish: field shield crest flip (005), scorpion edge blur (006), stag paper chips and rhino forearm (002), termite worker leg edges and kamikaze hem (008), helmet slits (004, 007), fire ember puffs (009), maggot redraw (015). Take one along only when that knight is re-exported anyway.
15. The dead `b.fly?1.4:1.1` on 693 (015): no visible effect.
16. Nest edges cut by up to 8 px (018): moving the art away from BASE_X misaligns the hit spot for little gain.
17. Boulder, tornado and quake rock redraw (020): belongs to the disasters area; only the misplaced flames are kept (CH-22).

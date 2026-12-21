# UI specs (audits 042 to 065)

Line numbers are code.html (same as versus.html). Ranked by player impact per hour. Every claim was checked against the code.
Audits 048, 051, 053 and 054 quote some lines one or more off; the lines below are corrected.
"Phone block" = one new `@media (max-height:520px){...}` placed LAST, just before `</style>` (line 522), so it wins over all earlier phone rules.
[ran] = I ran it headless (touch) at 844x390 and 667x375, and where said 740x360. Everything else comes from reading the code or from the audit named.
No spec changes combat numbers, march speed, knight size or camera.

Build order that matters: UI-01 first (other specs need visible toasts). UI-02 before UI-05, UI-09, UI-10. UI-07 and UI-08 together. UI-13 before UI-14 (shared `twice` helper).

### UI-01 Toasts are invisible outside a match
Problem: `#toast` (541) is inside `#hud`; `show()` (2762) hides `#hud` when there is no round, so every deck and relic message is lost (0x0 px): "Your deck needs 8 cards", "You can bring 6 relics". To battle and a full deck look dead. Screen readers get nothing. Long texts vanish in 2.6 s. (051-1, 053-1, 054-4, 064-1, 064-7, 065-6)
Change:
- 541: delete `<div id="toast" hidden></div>`; insert before `<canvas id="game">` (588): `<div id="toast" role="status" aria-live="polite" hidden></div>`
- 120: add `z-index:60` to `#toast` (overlays are 50, line 319). Keep `pointer-events:none`.
- 2763: first `t=String(t);`, then `2600` -> `Math.max(2600,t.length*60)`.
Where: 120, 541, 588, 2763.
Check: deck screen, remove one card, tap To battle: message shows at the top centre. In a round toasts still show and never block a tap.
Impact: high
Effort: S

### UI-02 Phone hand cards: readable Merge, cost, role, health and one ability line
Problem: the Merge button is 82 px wide at 844, 47 at 740, 23 at 667 (reads "ERGE"); cause: fixed 58 px column (478). Cost digit 10 px, wait time 9 px. Role cut to "W..." on small phones. Knights look alike: health, damage and ability are hidden by 319. Disaster cards say only "DISASTER". Next has an 8 px label and no cost. The dock grows about 22 px when a pair is dealt, so the field jumps. (045-1 to 7, 047-1, 048-2, 049-5, 050-4, 053-4, 058-1, 058-2, 058-6, 063-6)
Change: [ran at 844, 844 with 47 px notch padding, 740 and 667: MERGE x2 is whole everywhere; at 667 a few long names still end in "..."; dock is 119 to 121 px in every state, so the field no longer jumps; field scale is still 0.630 / 0.552 / 0.498]
1. Line 833, role text: `${ROLE_GLYPH[roleOf(sp)]} <span class="rw">${role[0].toUpperCase()+role.slice(1)}</span>${sp.n>1?" ×"+sp.n:""}`. The deck screen strips tags (2813), so it is unaffected.
2. Line 829: `role:"Disaster"` -> `role:""`; `stats:"Disaster · hits the whole field"` -> `stats:HOOK[c]`; add `hook:HOOK[c]`. Line 831: add `hook:HOOK[c]||""`.
3. New table above cardInfo (828):
```js
const HOOK={worker:"Three per card",fire:"Burns 4 s",leafcutter:"Blocks 3 shots",army:"Grows per kill",wingedant:"Hits flyers",bullet:"Stuns 1.5 s",
 ladybug:"Heals itself",bombardier:"Hits a group",stag:"Cuts big knights",rhino:"Charge ×3",dung:"Nest ×2.5",
 monarch:"Poisons biters",swallowtail:"First hit ×2.5",morpho:"Slows attacks",hawkmoth:"Wind-proof",atlas:"Returns once",
 fruitfly:"Swarm of four",housefly:"Fast pair",horsefly:"×2 on big ones",botfly:"Hatches maggots",robberfly:"Hunts flyers",
 camel:"Dodges 1 in 3",field:"Speeds up allies",katydid:"Leaps the front",mole:"Digs, nest ×2.5",weta:"Kicks them back",
 pseudo:"Reaches low flyers",bark:"Slows, poisons",vinegaroon:"Eats armor",deathstalker:"Deadly venom",emperor:"Pins its prey",
 honeybee:"Pierces armor",killer:"Pierces armor",carpenter:"Nest ×2.2",bumble:"Heals allies",
 alate:"Cheap flyer",tworker:"Builds walls",nasute:"Roots target",kamikaze:"Bursts on death",major:"Heavy armor",
 "dis:hail":"Hits their half","dis:rain":"Slows walkers","dis:gale":"Blows them back","dis:boulder":"45 to walkers",
 "dis:quake":"Stuns walkers 2 s","dis:sun":"Burns a path","dis:tornado":"Drags and stuns","dis:fire":"Burns walkers"};
```
4. Line 2776: before `<i class="cfill">` add `<em class="chook">${f.hook}</em>` for every card (em, not span: line 164 hides spans).
5. Line 2776: `Send 1 · ${playCost(0,i,false)}` -> `Send 1` (the gem shows the cost).
6. Line 2781: `<small>Next</small>` -> `<small>Next ${SP[p.next]?ROLE_GLYPH[roleOf(SP[p.next])]+" ":""}${cardCost(0,p.next)}</small>`.
7. CSS, at the end:
```css
#dock #units .hc .chook{display:none;font-style:normal}
#dock #units .hc .crole .rw{display:none;font:inherit;color:inherit}
@container (min-width:128px){#dock #units .hc .crole .rw{display:inline}}
@media (min-height:521px){#dock #units .hc .crole .rw{display:inline}}
@media (max-height:520px){
#dock #units .hc{min-height:102px;grid-template-areas:"name name" "art role" "art chips" "hook hook";grid-template-rows:auto auto auto 1fr;gap:1px 6px}
#dock #units .hc:not(.merge) .crole{grid-row:auto;align-self:end;font-size:13px!important;letter-spacing:0}
#dock #units .hc:not(.merge):not(.dis) .cchips{display:flex!important;gap:7px;align-self:start}
#dock #units .hc .cchips i{font-size:12px;color:var(--ink)}#dock #units .hc .cchips i:nth-child(n+3){display:none}
#dock #units .hc:not(.merge) .chook{display:block;grid-area:hook;align-self:center;font:700 12px/1.1 var(--body);color:var(--ink);white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
#dock #units .hc.merge{grid-template-columns:minmax(0,1fr);grid-template-areas:"name" "merge" "send";grid-template-rows:auto 1fr auto;gap:3px}
#dock #units .hc.merge .cart,#dock #units .hc .cbonus{display:none!important}
#dock #units .hc .cmerge{min-height:36px;padding:2px 0}#dock #units .hc .cmerge em{font-size:15px}
#dock #units .hc.merge .csend{font-size:11px;padding:4px 0;margin:0}
#dock #units .hc .ccost{width:24px;height:24px;left:2px;top:1px}#dock #units .hc .ccost em{width:19px;height:19px;font-size:14px}
#dock #units .hc .ccost::after{top:26px;font-size:12px}#dock #units .hc b{padding-left:30px;letter-spacing:.02em}
#dock #units .card.next small,#dock #units .card.reroll small{font-size:11px;letter-spacing:0;white-space:nowrap}
#dock #units .card.next{opacity:1;padding:3px;border-style:dashed;box-shadow:none}
#dock .acts{grid-template-columns:1fr}#dock #autoBtn,#dock .acts button{font-size:12px}}
@container (max-width:112px){#dock #units .hc .cchips i:nth-child(2){display:none}}
@container (max-width:75px){#dock #units .hc:not(.merge):not(.dis) .cchips{display:none!important}}
```
The merge health line (`.cbonus`) leaves phones only; it stays in the tooltip and on desktop (UI-09).
Where: 828-833, 2776, 2781, CSS end.
Check: at 844x390, 740x360, 667x375 with a pair, Kamikaze Termite and a disaster in hand: "MERGE ×2" whole, dock height equal with and without a pair, no page error. Upright phones (block 496) and desktop unchanged.
Impact: high
Effort: M

### UI-03 Nest health bars: reach zero, warn, show damage, bigger
Problem: `hud()` returns at 2834 once state is "rend", so the losing bar stays lit after the nest breaks. Nothing warns at low health. A usual hit moves the bar under 1 px. The bar is 130 px in an 812 px strip with 118 px empty each side; the raw number has no maximum although relics raise it. (042-1, 2, 3, 5, 6)
Change:
- 2834: `if(!R)return;`, then the nest code below, then `if(state!=="play"&&state!=="draft")return;`. It replaces 2837-2838:
```js
for(const[i,h,n]of[[0,"pHp","pHpN"],[1,"eHp","eHpN"]]){const b=R.bases[i],k=Math.max(0,b.hp/b.max),bar=$(h).parentNode;
  setS($(h),"width",k*100+"%");setT($(n),Math.ceil(k*100)+"%");setS(bar,"--hp",Math.ceil(k*100)+"%");
  bar.classList.toggle("hit",b.flash>0);bar.parentNode.classList.toggle("low",k<=.3);}
```
- 1077, inside the loop's braces: ``if(th===.3){say(team,"Your nest is failing! Defend it",n=>`The ${n}' nest is failing!`);sfx("rally",{x:b.x});}``
- CSS after 432: `#top .bar{position:relative}#top .bar i{position:relative}#top .bar::before{content:"";position:absolute;inset:0 auto 0 0;width:var(--hp,100%);background:var(--ink);transition:width .4s .35s}#top .bar.red::before{inset:0 0 0 auto}#top .bar.hit{box-shadow:0 0 0 2px var(--ember)}@keyframes lowNest{to{outline-color:transparent}}`
- Phone block: `#top .bar{flex:0 1 19vw;width:auto;min-width:0;height:14px}#top .who{flex:none}.side b{font-size:17px;color:var(--ink)}` [ran: the strip stays 34 to 35 px]
- After the phone block: `#top .side.low b{color:var(--ember-d)}#top .side.low .bar{outline:2px solid var(--ember-d);animation:lowNest .8s ease-in-out infinite alternate}@media (prefers-reduced-motion:reduce){#top .side.low .bar{animation:none}#top .bar::before{transition:none}}`
- 2839: `" · overtime"` -> `" OT"`, `"The nests are crumbling"` -> `"Crumbling!"` (the UI-04 banner says it in full).
Where: hud 2832-2839, hurtBase 1077, CSS.
Check: `hurtBase(1,99999,"hit")`: enemy bar drains to 0% before the end card. Own nest to 25%: one toast, pulsing outline. Names not cut at 667.
Impact: high
Effort: S

### UI-04 Overtime, crumble and the last ten seconds are announced properly
Problem: overtime and crumble are one 15 px toast. 0:04 looks like 4:00. From 4:00 `hurtBase(..,"ot")` sets flash 8 and asks for the nest thud every tick, so both nests stay pale and shake. The clock is 16 px grained type. (042-4, 043-2, 3, 4, 058-5)
Change:
- 1522: replace `say(...)` with `for(const i of[0,1])clashBanner(i,"Overtime","Double food","foe");sfx("rally",{x:WW/2});`
- 1523: replace `say(-1,...)` with `for(const i of[0,1])clashBanner(i,"Nests crumble","The healthier nest wins","foe");sfx("rally",{x:WW/2});R.shakeT=30;`
- 1076: `b.hp-=a;b.flash=8;sfx("nest",{x:b.x});` -> `b.hp-=a;if(kind!=="ot"||R.t%1<DT){b.flash=8;sfx("nest",{x:b.x});}` (damage unchanged)
- 1506, after `R.t+=DT;`: `{const n=KC.round-R.t;if(n>0&&n<10&&Math.ceil(n)!==Math.ceil(n+DT))sfx("count");}`
- 2839: `$("rnd").classList.toggle("hot",!!R.ot);$("rnd").classList.toggle("last",left>0&&left<=10);`
- CSS: `#rnd.hot{color:var(--ember-d)}`; phone block `#rnd{font:700 20px/1 var(--body);font-variant-numeric:tabular-nums}#rnd.last{font-size:26px}`.
Where: 1076, 1506, 1522-1523, 2839, CSS.
Check: set R.t to 179, 229, 239: each banner once, one beep a second, nests pulse once a second after 4:00, strip height does not jump.
Impact: high
Effort: S

### UI-05 Blocked cards look blocked and say why
Problem: a card stopped by a full army looks ready (289 `content:none`, no other `.full` rule); 17% of card samples in one match. Tapping a poor or full knight picks it up with no reason. Drops in the 3-2-1 fail silently (839). The busy disaster label is 9 px over the name and its tap is silent. Being short of food never points at the food. (044-6, 046-1 to 5, 047-4, 060-5, 063-3, 065-4)
Change:
- New helpers beside armCard:
```js
function blockWhy(i,merge){const p=M.pl[0],c=p.hand[i],cost=playCost(0,i,merge);
  if(!disReady(0,c))return"Two disasters are already waiting";
  if(p.food<cost)return`Need ${cost} food: ready in ${Math.ceil((cost-p.food)/elixRate(0))} s`;
  return SP[c]&&capFull(0,c,merge?mergeN(p.hand,i):1)?"Army full: wait for a knight to fall":"";}
function foodNudge(){const f=document.querySelector("#dock .food");f.classList.remove("nudge");void f.offsetWidth;f.classList.add("nudge");setTimeout(()=>f.classList.remove("nudge"),400);}
```
- armCard 3530, after `place` is set: `const why=R.count>0?"":blockWhy(i,merge);if(why){toast(why);if(why.startsWith("Need"))foodNudge();}`, else the existing first-time tip. Players may still pick early.
- playCard 839: before the return, `if(c&&R&&R.count>0&&team===0&&!p.auto)toast("Wait for Fight!");`. 842: after `say(...)`, `if(team===0&&!p.auto)foodNudge();`. 843: when `cast` fails, `say("Two disasters are already waiting")`.
- hud 2844: `el.classList.toggle("busy",busy||full)`; when `busy||full` the label is `full?"No room":R.count>0?"Get ready":queue length>=2?"Wait":"Recharging"`.
- hud 2841-2842: show the pill and the text "Army full" also when `p.hand.some(c=>SP[c]&&capFull(0,c,1))`.
- hud 2845, before toggling poor: `if(!calm&&el.classList.contains("poor")&&p.food>=cost&&!full&&!busy)el.querySelector(".ccost").animate([{transform:"scale(1)"},{transform:"scale(1.35)"},{transform:"scale(1)"}],{duration:220,easing:"ease-out"});`
- CSS, all sizes: `#dock #units .hc:is(.poor,.busy) .cart{opacity:.45}#dock #units .hc.busy .ccost em{background:var(--ink)}#dock #units .hc.armed:is(.poor,.busy){outline:3px dashed var(--muted)}#dock .food.nudge{animation:nudge .25s;border-color:var(--ember)}@keyframes nudge{25%{transform:translateX(-3px)}75%{transform:translateX(3px)}}@media (prefers-reduced-motion:reduce){#dock .food.nudge{animation:none}}`
- Phone block [ran]: `#dock #units .hc.busy b{padding-right:8px}#dock #units .hc.busy:not(.merge) .chook{visibility:hidden}#dock #units .hc.busy:not(.merge)::after{content:attr(data-busy);top:auto;right:auto;left:8px;bottom:12px;font-size:12px;letter-spacing:0;color:var(--ember-d)}#dock #units .hc.busy.merge::after{content:none}`
Where: 838-843, 2841-2845, 3527-3530, CSS.
Check: food 0, tap a knight: "Need 5 food: ready in 9 s", dashed outline, gauge shakes. Set `KC.cap=1`: cards read "No room". A field tap in the countdown says "Wait for Fight!" and the card stays picked. The bot and Auto raise none of these toasts.
Impact: high
Effort: M

### UI-06 First-match lessons that fit what the player sees
Problem: 2857 ends the coach the moment a pair exists after 9 s, so the merge line showed in 8 of 48 simulated first matches. Food and roles are never taught; "break the nest" is said three times; during 3-2-1 it asks for a tap the game refuses; a disaster in the first hand (21 of 48) can be wasted. The line covers the knights' feet. (047-3, 057-1 to 5, 057-7, 064-2)
Change: replace 2855-2858 with:
```js
const s=coach.step,next=n=>{coach.step=n;coach.t=R.t;},pair=p.hand.some((c,i)=>mergeN(p.hand,i)>1);
if(s>=2&&!coach.mg&&pair&&!coach.mt)coach.mt=R.t;
if(coach.mt&&!coach.mg&&(!pair||R.t-coach.mt>8))coach.mg=1;
if(s===0&&place)next(1);else if(s===1&&!place)next(R.made[0]>0?2:0);else if(s===0&&R.made[0]>0)next(2);else if((s===2||s===3)&&R.t-coach.t>7)next(s+1);
else if(s===4&&(coach.mg&&R.t-coach.t>10||R.t-coach.t>120)){next(9);coach.done=1;try{localStorage.setItem("anthold-met","1");}catch(e){}toast("Full rules: press Pause");}
const t=coach.step<9&&coach.mt&&!coach.mg?"Two the same! Tap the gold MERGE button for one stronger knight":
 [R.count>0?"Get ready…":"Tap a knight card",R.count>0?"Good pick. Drop it when the count ends":"Now tap your side of the field to drop your knight",
  "Cards cost food. It refills on the left, so keep dropping knights","Break their nest before they break yours",R.t-coach.t<10?"■ beats ●, ● beats ▲, ▲ beats ■":""][coach.step]||"";
```
- 926: also `coach.mg=0;coach.mt=0;`, and show the arena toast only when the coach is not running (step 9).
- 2851 quickStart, after `startRound()`: `if(!coach.done){const p=M.pl[0],i=p.hand.findIndex(c=>!SP[c]),j=p.q.findIndex(c=>SP[c]);if(i>=0&&j>=0){[p.hand[i],p.q[j]]=[p.q[j],p.hand[i]];p.next=p.q[0];renderHand();}}`. In dkGo (2827) add `if(!coach.done)M.arena=0;` after newMatch and use the same swap (051-7).
- 488: `#coach` bottom `+ 40px` -> `+ 4px`.
Where: 488, 926, 2827, 2851, 2853-2859.
Check: clear "anthold-met"; try a pair dealt at 5 s, 15 s and never: the merge line shows up to 8 s when a pair exists; the coach ends within 120 s of step 4. The first hand has no disaster. The line sits below the feet at 844, 740 and 667.
Impact: high
Effort: S

### UI-07 Disaster cards: pick, aim, then cast
Problem: the first tap on a disaster spends 3 to 5 food at once (3528) while knights need two steps. Dragging one does nothing and says nothing (3534 sets drag=null). No preview of who it hits. (050-2, 050-3)
Change:
- 3528: delete the line. The second-tap rule (3529) and the field tap (3541) then cast it. Skip the knight tip (3530) for disasters.
- 3534: drop the `if(SP[...])` test and the `else drag=null`, so any card sets `place`.
- drawOver 2725: use the knight drop zone only when `SP[M.pl[0].hand[place.i]]`. Otherwise call `drawStrike(type,0,clock)` (UI-08) and write "Tap again or tap the field" at CAM.x, y groundY(CAM.x)-150, 700 26px 'Barlow Condensed', BONE fill, INK stroke 6.
Where: 2725, 3528-3534.
Check: tap Earthquake: food unchanged, strike area shown; a second tap or a field tap casts; dragging to the field casts; dragging back to the dock or Esc cancels; the digit key twice casts. Bot and Auto unaffected (they call playCard).
Impact: high
Effort: S

### UI-08 Disaster warning marks the right ground, then reports the result
Problem: the red warning covers half the field for rain, gale, quake and fire although the engine (1319-1337) hits enemies anywhere; only hail is half-field. Boulder, sun and tornado mark only the caster's nest. The warning is a small toast; the big banner comes at impact and hides the enemy bar. No result is told. A queued card vanishes silently. (042-7, 050-1, 5, 6, 7, 064-5)
Change:
- 2583-2585 -> `drawStrike(e.type,e.c,clock);`, and:
```js
function drawStrike(type,team,clock){const b=R.bases,path=["boulder","sun","tornado"].includes(type),half=type==="hail",
    lo=path?b[0].x:half&&team===0?WW/2:0,hi=path?b[1].x:half&&team===1?WW/2:WW,y0=LANE_DY[0]-18,y1=LANE_DY[2]+18;
  ctx.save();ctx.globalAlpha=calm?.3:.3+.12*Math.sin(clock*14);ctx.fillStyle=EMBER;ctx.beginPath();ctx.moveTo(lo,groundY(lo)+y0);
  for(let x=lo;x<=hi;x+=20)ctx.lineTo(x,groundY(x)+y0);for(let x=hi;x>=lo;x-=20)ctx.lineTo(x,groundY(x)+y1);ctx.fill();
  if(path){ctx.globalAlpha=.8;ctx.strokeStyle=BONE;ctx.lineWidth=5;const d=team?-1:1;for(let i=1;i<=5;i++){const x=lo+(hi-lo)*i/6,g=groundY(x)+LANE_DY[0];ctx.beginPath();ctx.moveTo(x-d*9,g-9);ctx.lineTo(x,g);ctx.lineTo(x-d*9,g+9);ctx.stroke();}}
  ctx.globalAlpha=1;ctx.strokeStyle=EMBER;ctx.lineWidth=3;
  for(const u of R.units){if(u.team===team||u.dead||u.under||["quake","fire","boulder"].includes(type)&&isAir(u)||half&&(team?u.x>WW/2:u.x<WW/2))continue;
    ctx.beginPath();ctx.ellipse(u.x,groundY(u.x)-1+dep(u),34,9,0,0,7);ctx.stroke();}
  ctx.restore();}
```
- 2574: rift `lo=0,hi=WW`.
- Split disIntro: 2571-2572 become `disTitle(e)`, called on "warning"; the rest stays on "impact". 1420 warning: `disTitle(e);sfx("cast");if(e.c)sfx("count");`, and delete the toast. Banner small line: "You cast" / "The Flies cast". Line 3693 (online, dormant) calls both.
- 319: `#disBanner{top:9%!important}` -> `22%`; phone block `#disBanner b{font-size:30px!important}`.
- 1418, count the result: `damage:(u,n)=>{const e=R.dis.active,was=u.dead;hurt(u,n,null,"dis");if(e&&!was&&u.dead&&isTroop(u.sp))e.felled=(e.felled||0)+1;}` and `damageBase:(t,n)=>{const e=R.dis.active,b=R.bases[t],h=b.hp;hurtBase(t,n/mods(M.pl[t]).hardy,"dis");const d=Math.round(h-b.hp);if(e)e.nest=(e.nest||0)+d;R.pops.push({x:b.x,y:groundY(b.x)-110,n:d,t:R.t,team:1-t,big:true});}`
- 1420, new `if(kind==="end"&&(e.felled||e.nest))` toast: "Your Earthquake: 3 felled, nest -114" (or "Their ...").
- 1425 cast(): when team is 0 and `eng.queue.length` grew, toast `${DIS[type].name} is next`.
Where: 319, 1410-1426, 2569-2585.
Check: cast all 8 for both teams: every knight that takes damage stood in the marked area. Bars stay visible under the banner. The quake toast matches the nest change.
Impact: high
Effort: M

### UI-09 Show whether Merge or Send 1 was picked
Problem: 2777 adds only `armed`; both choices look identical and tapping the other half switches silently. The ghost ignores merge. On desktop Merge is a 91x19 px pill with no bonus shown. (047-2, 4, 5, 059-2, 063-7)
Change:
- 2777: `b.classList.add("armed",place.merge?"am":"as")`; 3534: in the forEach also toggle `am` with `i===place.i&&place.merge` and `as` with `i===place.i&&!place.merge`.
- CSS [ran]: `#dock #units .hc.merge.am .cmerge,#dock #units .hc.merge.as .csend{outline:3px solid var(--ember)}#dock #units .hc.merge.am .csend,#dock #units .hc.merge.as .cmerge{opacity:.45}`
- 469 -> `#dock #units .hc .cmerge.poor{background:#e9d49a;opacity:1;color:#4a3f36;box-shadow:none}` [ran]
- 2844: while merge is short of food, the button's small text reads `9 food · 5s` using `Math.ceil((mc-p.food)/elixRate(0))`, else `9 food`. Wrap that text in its own `<i class="mt">` (font-style normal) so `<s>` stays; write with setT.
- 2729: `const n=place.merge?mergeN(M.pl[0].hand,place.i):1,z=3.5*(1+.15*(n-1))` for w and h (the real merged size, 2529). Above the ghost write `"★".repeat(n)` when n>1, or `×${sp.n}` for squads, 700 16px, gold with INK stroke 3.
- Desktop: `@media (min-height:521px) and (pointer:fine){#dock #units .hc .cmerge{min-height:32px;font-size:14px;padding:4px 12px}#dock #units .hc .cmerge small{font-size:12px}#dock #units .hc .cbonus{display:inline!important;margin-left:8px}}`
Where: 469, 2728-2729, 2776-2777, 2844, 3534, CSS.
Check: tap Merge, then Send 1: the outline moves. Shift+number outlines Merge. The ghost shows stars. 1366x768: bonus visible, no overflow.
Impact: high
Effort: S

### UI-10 A food gauge you can read without looking
Problem: fill contrast is 1.35:1 (455); "full" is 9 px; spending changes nothing but the digit; the rate is 9 px and rounds bonuses away (Bees really earn 0.648). (044-1 to 5, 044-7, 054-6)
Change:
- Phone block [ran, "10/10" and "+0.6/s · full" fit the 96 px panel]: `#dock .food{background:repeating-linear-gradient(to top,transparent 0 calc(10% - 1px),rgba(23,17,14,.22) calc(10% - 1px) 10%),linear-gradient(to top,rgba(207,61,38,.5) var(--food,0%),transparent var(--food,0%)) var(--bone)}#dock .food b{font-size:32px}#dock .food b::after,#dock .food small{font-size:12px;color:var(--ink)}`
- 413 desktop: the same background (`.2` -> `.5`), small text `var(--ink)`.
- After all food rules, every size [ran on phone]: `#dock .food.max{background:var(--ember-d)}#dock .food.max b,#dock .food.max b::after,#dock .food.max small,#dock .food.max small::after{color:var(--bone)}`
- 2840: `toFixed(1)` -> `toFixed(2)`; in overtime prefix "×2 "; at max in overtime show only "×2". The two-decimal text at full food was not run: if it is tight at 96 px, drop the rate while `.max`.
- 2840, spend mark: `{const f=p.food,g=document.querySelector("#dock .food");if(hud.R===R&&hud.f-f>=.9){const s=document.createElement("i");s.className="spent";s.textContent="-"+Math.round(hud.f-f);s.onanimationend=()=>s.remove();g.appendChild(s);}hud.R=R;hud.f=f;}`
- CSS: `.spent{position:absolute;right:8px;top:14px;font:800 20px var(--body);color:var(--ember-d);animation:spent .5s ease-out both;pointer-events:none}@keyframes spent{to{transform:translateY(-18px);opacity:0}}@media (prefers-reduced-motion:reduce){.spent{animation-timing-function:steps(1,end)}}`
Where: 413, 455-460, 2840.
Check: play a 5-food card: "-5" shows once. At 10 the panel is solid dark red. A new round shows no mark.
Impact: high
Effort: S

### UI-11 Marks above knights: on top, apart, outlined
Problem: bars, role marks, stars and stun/poison/root marks are painted inside `draw()` (2552-2559), but knights are queued by `sprite2` and painted later by `flush()` (3867), so bodies cover them: 95 of 139 bars had under a quarter showing. Bars are 20x3 css px and pile up; role marks are 7.6 px with no outline; 43% sit on free wave insects. Team is told by hue alone. (058-3, 059-6, 060-1 to 4, 061-1 to 7)
Change:
- draw(): replace 2552-2555 and 2557-2559 with `u.ty=ty;u.yy=yy;u.fy=y;`.
- New `drawMarks(clock)`, called in drawOver directly before the pops line (2719), so numbers stay on top:
```js
function drawMarks(clock){const f=Math.max(1,.55*DPR()/scale),put=[],shown=[];ctx.save();ctx.lineJoin="round";
  for(const u of R.units.filter(u=>!u.dead&&!u.under&&!(u.pupa>0)&&!(u.cocoon>0)&&u.ty!=null).sort((a,b)=>a.x-b.x)){
    const tr=isTroop(u.sp),hurt=u.hp<u.maxHp,bw=(tr?44:24)*f,bh=(tr?6:4)*f,r=roleOf(u.sp),
      dup=!hurt&&!(u.star>1)&&!u.vet&&shown.some(s=>s.t===u.team&&s.r===r&&Math.abs(s.x-u.x)<26);
    if((hurt||tr)&&!dup){let y=u.ty-9;const w0=hurt?bw:14*f;
      for(let k=0;k<4&&put.some(p=>Math.abs(p.x-u.x)<(p.w+w0)/2&&Math.abs(p.y-y)<bh+4);k++)y-=13;
      put.push({x:u.x,y,w:w0});
      if(hurt){const w=bw*Math.max(0,u.hp/u.maxHp);ctx.fillStyle=INK;ctx.fillRect(u.x-bw/2-1.5,y-1.5,bw+3,bh+3);ctx.fillStyle=BONE;ctx.fillRect(u.x-bw/2,y,bw,bh);
        ctx.fillStyle=TEAMC[u.team];ctx.fillRect(u.team?u.x+bw/2-w:u.x-bw/2,y,w,bh);} // the enemy bar empties the other way
      if(tr){shown.push({t:u.team,r,x:u.x});const gx=hurt?u.x-bw/2-7*f:u.x,gy=y+bh/2,q=5*f;ctx.beginPath();
        if(r==="w")ctx.rect(gx-q*.85,gy-q*.85,q*1.7,q*1.7);else if(r==="r")ctx.arc(gx,gy,q,0,7);else{ctx.moveTo(gx,gy-q);ctx.lineTo(gx+q,gy+q*.8);ctx.lineTo(gx-q,gy+q*.8);ctx.closePath();}
        ctx.strokeStyle=INK;ctx.lineWidth=3*f;ctx.stroke();ctx.fillStyle=TEAMC[u.team];ctx.fill();}
      // stars (2555), then chevrons (2554): same drawing as before, first at x=u.x+(hurt?bw/2:8*f)+8*f, next to its right; y as the bar
    }
    // stun, poison, root: lines 2557-2559 unchanged, but with u.yy and u.fy, and the stun centre at u.ty-4
  }
  ctx.restore();}
```
- 2546 foot ring: stroke INK at lineWidth 5 first, then TEAMC at 2.5 with `ctx.setLineDash(u.team?[7,5]:[])`, then `ctx.setLineDash([])`.
- Impact colours: 2521 `f.team?EMBER:INK` -> `TEAMC[f.team||0]`; 2698 `col=TEAMC[k.team?1:0],alt=INK`; 2720 `TEAMC[w.team?1:0]`.
Where: 2521, 2546, 2552-2559, 2698, 2719-2720.
Check: stills mid-fight at 844x390 dpr 2 (ants v beetles, 60 s): most bars fully visible (audit 061 tried it: mostly hidden bars fell to 5 of 128), no console error, stars and chevrons apart, frame time unchanged, knights the same size.
Impact: high
Effort: M

### UI-12 End of round: collapse, clear result, true reason
Problem: 3862 steps effects only in "play", so the last blow freezes with dust hanging and the nest pale. Win and loss share one card and the title wraps. A crumble says "You broke their nest", and "Nest damage dealt" counts crumble damage. Rematch pops up under a tapping thumb. No knight is named and there is no next step. (043-5, 055-2, 3, 4, 6, 7, 064-3)
Change:
- 3862, add: `else if(state==="rend"&&R){let n=0;while(acc>=DT&&n++<4){cosmetics();for(const b of R.bases)if(b.flash>0)b.flash--;if(R.shakeT>0)R.shakeT--;for(const p of R.pops)p.t-=DT;acc-=DT;}}`. Effects only: no slow motion, no freeze.
- endRound, after 1528: `if(w>=0){const x=R.bases[1-w].x,g=groundY(x);for(let i=0;i<24;i++)R.puffs.push({x:x+(Math.random()-.5)*110,y:g-Math.random()*80,vx:(Math.random()-.5)*3,vy:-Math.random()*2,life:50});for(let k=0;k<3;k++)R.waves.push({x,team:w,t:k*.14});R.shakeT=24;}`. 1540: 1200 -> 1800.
- 1531: `w<0?"A draw":w===0?"Victory!":"Defeat"`, plus `$("rend").dataset.res=w<0?"draw":w===0?"win":"lose"`.
- 1532: if `R.fin&&w>=0`: win "Time ran out. Their nest crumbled first.", loss "Time ran out. Your nest crumbled first."
- 1075 hurtBase, once `a` is set: `if(kind!=="ot")b.taken=(b.taken||0)+Math.min(a,b.hp);`. 1534: `dmg=t=>Math.round(R.bases[1-t].taken||0)`.
- 1097 die(), after `killer.kills++`: `if(isTroop(killer.sp)&&killer.kills>(R.best[killer.team]?.n||0))R.best[killer.team]={id:killer.sp.id,n:killer.kills};`. 915: add `best:[null,null]`. 1536: new row "Best knight" (`Stag Beetle, 4 felled`, or "-"); "Knights hatched" -> "Knights sent".
- 1530: append ` · ${BOT_LEVELS[M.diff].name} bot`. 569: new `<button id="rUp" hidden>`; after a win on easy or normal show "Try Normal" / "Try Hard": set `M.diff=pickDiff=next`, save "anthold-diff", then `$("rAgain").onclick()`.
- 1540, after show: `$("rend").inert=true;setTimeout(()=>{$("rend").inert=false;$("rAgain").focus();},600)`.
- CSS: `#rend .row{justify-content:flex-end}#rend .row button{min-height:44px}#rend .page::before{display:none}#rend[data-res=win] .page{border-top:8px solid #2f78d6}#rend[data-res=win] h1{text-shadow:-3px 3px 0 #2f78d6}#rend[data-res=lose] .page{background:#e4d9b8}#rSig{position:absolute;right:20px;top:18px}`. New `<span id="rSig">` in 564 holds `sigilSVG(M.pl[w].cls,64)` (empty for a draw).
Where: 564-570, 915, 1075, 1097, 1526-1541, 3862, CSS.
Check: win, loss, draw, crumble: right title, reason and colours; dust settles; card at 1.8 s; a tap in its first 0.6 s does nothing; fits 667x375 without scrolling.
Impact: high
Effort: M

### UI-13 Quit asks first; pause works from the keyboard
Problem: both Quit buttons call `menu()` on one tap (3557), next to Sound, 34 px tall. The key handler returns unless state is "play" (3544), so P and Esc cannot resume. Ctrl+A or a held A flips Auto. Resume drops straight into the fight. (049-2, 6, 7, 056-5, 6, 065-2)
Change:
- 3557: `const twice=fn=>e=>{const b=e.currentTarget;if(b.dataset.sure){b.textContent=b.dataset.sure;delete b.dataset.sure;fn();return;}b.dataset.sure=b.textContent;b.textContent="Sure?";setTimeout(()=>{if(b.dataset.sure){b.textContent=b.dataset.sure;delete b.dataset.sure;}},2500);};$("quitBtn").onclick=twice(menu);$("pQuit").onclick=twice(menu);`
- 3544, first in the handler: `if(e.ctrlKey||e.metaKey||e.altKey||e.repeat)return;if(state==="pause"&&/^(p|escape)$/i.test(e.key)){$("resume").click();return;}`
- 3551 pause(): after show, `$("resume").focus()`. 3556 resume: add `R.count=Math.max(R.count,1);` (a one-second "1"; update and drawOver already handle it).
- 3555: autoBtn onclick also `$("autoBtn").blur()`.
- CSS: `#pause .row button{min-height:44px}#pQuit{margin-left:auto}`.
Where: 3543-3557, CSS.
Check: Quit once: "Sure?", reverts after 2.5 s; twice quits. P, P toggles pause. Ctrl+A does nothing. Leaving the tab still pauses.
Impact: high
Effort: S

### UI-14 Deck screen: nothing is lost, cards visible on phones
Problem: only dkGo saves (2827), so Back drops deck and relic edits. At 844x390 the pool starts at y 266 with the footer at 322; at 667 no card shows. Back and Default deck touch (0 px gap, 28 px high) and Default wipes the deck. Slot names are 8 px and slot costs are not shown. (051-2, 053-2, 3, 5, 6, 054-2, 3, 058-4)
Change:
- 2803, top of draw(): `if(deckOk(cls,deck))saveDeck(cls,deck);saveLoadout(cls,load);$("dkDeck").parentElement.hidden=tab!=="deck";$("dkSlots").parentElement.hidden=tab==="deck";`
- 2826 dkBack: ``()=>{if(!deckOk(cls,deck))toast(`Deck not saved: it needs ${KC.deck} cards. Your last full deck is kept`);menu();}``; wrap the dkClr handler in `twice` (UI-13).
- 2800: slot label `<b>${cardCost(0,c)} food</b>`, plus `e.setAttribute("aria-label",e.title)`. 2802: `8 of 8 · average 4.3 food` (sum of cardCost over deck.length, one decimal).
- 2813 badge: `×${n}` -> `${n}/${dis?1:KC.deckCopies}`. The disaster text comes from UI-02 step 2.
- CSS: `.cx-load[hidden]{display:none!important}.deckpg .cf{display:flex;align-items:center;gap:12px}.deckpg .cf .sp1{flex:1}.deckpg .cf button{min-height:40px}.cx-tabs button{min-height:36px}.deckpg .tc-chk{width:auto;padding:0 5px}.slot b{font-size:11px;letter-spacing:0;white-space:normal;max-width:100%}`; phone block: `.deckpg .cx-title{display:none}.deckpg .cx-head{position:sticky;top:-10px;z-index:2;background:var(--bone)}.deckpg #dkDeck .slot{width:48px;height:56px}`.
Where: 2784-2828, CSS.
Check: edit, Back, reopen: kept. 7 cards, Back: toast, old deck kept. At 844 and 667 at least one full card row shows (audit 053 measured 168 px at 844 without the sticky part); the sticky row does not cover cards.
Impact: high
Effort: S

### UI-15 Contrast and small-type fixes
Problem: below 4.5:1: "GET READY" 1.6 on Creek; bone on `--ember` 4.16; deck card headers 1.7 to 4.2 on five colonies; Legendary 2.4, Common 3.3; disabled Start 1.9; dossier red labels 4.0. Nest labels are grained type about 16 px high. (043-6, 054-7, 058-5, 058-7, 059-1, 3, 4, 5, 7, 060-6)
Change:
- 2735, before the fills: `ctx.lineJoin="round";ctx.strokeStyle=BONE;ctx.lineWidth=10;ctx.strokeText(n,0,0);`. 2736, before GET READY: `ctx.lineWidth=6;ctx.strokeText("GET READY",0,100);`.
- 10: `--ember:#cf3d26` -> `#c2361f` (4.71 on bone, 4.54 on paper2, computed). Leave the canvas EMBER (1546) and the crests.
- 70: `.tc-rar{background:var(--ink);border-bottom:3px solid var(--rc)}`; 307: 9px -> 11px. 61 and 72: `.gl` colour -> `color-mix(in srgb,var(--rc) 65%,var(--ink))`.
- `#menu .foot button:disabled{opacity:1;background:#d8c9a0;color:#4a3f36;box-shadow:none}` (6.22).
- `#clsInfo .ut .meta,#clsInfo .ups em{color:var(--ember-d)}` and `#diffs button.on::before{content:"✓ "}`.
- 2408 and 2480: font -> `"700 26px 'Barlow Condensed',sans-serif"`, add `x.lineJoin="round"`.
Where: 10, 61, 70, 72, 307, 2408, 2480, 2735-2736, CSS end.
Check: countdown on Creek and Night Porch; deck screen for Bees and Termites; menu before a pick; the footer still fits one row with the tick.
Impact: medium
Effort: S

### UI-16 Dossier: buttons on screen, start the colony you are reading
Problem: ciPick and ciStart sit at y 457 to 564 on a 390 px screen behind two nested scrolls. While paging, the menu footer stays and starts the previously picked colony (`quickStart` uses pickCls; the hiding rule at 510 is only in the upright block). (051-4, 052-1, 2, 6, 7)
Change:
- 2885: print ciPick and ciStart in `.nav` after the `.sp1` span; delete the `.row` at 2892.
- Move rule 510 out of its media block, so it holds at every size.
- CSS `@media (max-height:520px) and (orientation:landscape){#menu #clsInfo:not([hidden]){position:fixed;inset:6px max(6px,env(safe-area-inset-right,0px)) 6px max(6px,env(safe-area-inset-left,0px));overflow:hidden;z-index:5}#clsInfo .dz{grid-template-columns:minmax(0,1fr) minmax(0,1.5fr)}#clsInfo .roster{max-height:none}#clsInfo .art.kn.big{height:96px;margin-top:23px}#clsInfo h1{font-size:24px}#clsInfo .nav .tag{display:none}#clsInfo .nav button{min-height:44px}}` (audit 052 tried it at both sizes).
- 202: line-clamp 2 -> 4. 2889: `${b.name}: ${boostText(b)}` in the span.
- 2891: labels "Health, Damage, Speed, Reach" with the value after each bar (s.hp, s.dmg, slow/steady/fast as in 834, s.range); add "each" after health when `s.n>1`. 203: 9.5px -> 11px, three columns; 199: 96px -> 130px.
Where: 199-203, 510, 2883-2898, CSS.
Check: all 8 dossiers at 844 and 667: five nav buttons visible without scrolling; page from Ants to Beetles, Choose and start plays Beetles; upright layout still works.
Impact: medium
Effort: S

### UI-17 Damage numbers tell the truth
Problem: 1161 prints `d` before armour, dodge and the hatch shield (94 of 244 numbers off by more than 1). Specials on a nest show nothing (land returns at 1156): 32% of landed specials. Pops overlap ("142"). VOLLEY! shows for spray and dust knights. Text is 10 to 13 px. (062-1 to 6)
Change (display only):
- hurt() 1062-1072: early returns give `0`, the end gives `a`. land() 1160: `const got=hurt(t,d,u,"hit");`. 1161: use `got` for the `>=18` test and the number; when `got===0` push only the word "MISS" (dodge) or "BLOCKED". Leave 1163-1165 on `d`.
- One kind for both: `const kind=u.sp.range>40?(/spray|dust/.test(WEAPON(u.sp))?WEAPON(u.sp):"shot"):WEAPON(u.sp)` for SPWORD and R.hits. SPWORD.dust -> "DAZZLE!".
- 1156: `if(u.special&&isTroop(u.sp))addPop({x:t.x-u.dir*34,y:groundY(t.x)-90,n:Math.round(NEST.hit*d*(u.sp.siege||1)),t:R.t,team:u.team,big:true});` and `sp:!!u.special` on that R.hits entry.
- `function addPop(p){if(R.pops.length>=24)return;const near=R.pops.filter(q=>Math.abs(q.x-p.x)<(p.word?90:34)&&R.t-q.t<(p.word?.7:.35));if(p.word&&near.some(q=>q.word))return;for(let k=0;k<3&&near.some(q=>Math.abs(q.y-p.y)<24);k++)p.y-=24;R.pops.push(p);}` Use it for every push.
- 2719: life .7 -> .9 (both uses); size `*Math.max(1,.68*DPR()/scale)`; `ctx.strokeStyle=p.big?["#17447f","#8f1f10"][p.team]:INK`.
Where: 1062-1072, 1150-1165, 2719.
Check: log pop number against health lost for 60 s: equal after rounding. hurt() still subtracts the same amounts (diff shows only return values). Stills show no fused numbers.
Impact: medium
Effort: M

### UI-18 Placing knights: put back, too far, one finger, visible ghost
Problem: a tapped card cannot be put back on touch (the second tap plays it, 3529). A tap on the enemy nest drops the knight 492 px away (`deployX` clamps). A second finger lifting drops the card (no pointer id). After a tap no ghost shows, and the idle strip is 1.05:1 on the night deck. (063-1 to 5, 064-1)
Change:
- After 3541: `for(const id of["dock","top"])$(id).addEventListener("pointerdown",e=>{if(place&&!drag&&!e.target.closest("button")){place=null;renderHand();}});`
- 3530 tip: "Tap the field to drop it. Tap the bar below to put it back." Shown once ever: replace `armCard.told` with localStorage "anthold-tip-drop".
- One helper for 3538 (dragged=true) and 3541 (false):
```js
function dropAt(e,dragged){const[x,y]=world(e),c=M.pl[0].hand[place.i];
  if(SP[c]&&x>WW/2){toast("Too far: drop on your side");if(!dragged)return;}
  else if(playCard(0,place.i,place.merge,x,laneAt(x,y))||!dragged)return;
  place=null;renderHand();} // a refused drag goes back to the hand; a refused tap stays picked
```
  Between dropEdge and midfield the clamp stays. 3535: for knights set `place.x=null` past WW/2.
- 2778: add `id:e.pointerId` to drag; 3533, 3536, 3539 start with `if(drag&&e.pointerId!==drag.id)return;`.
- 2727: idle `.34` -> `.55`, fill always "#ffd257", outline BONE lineWidth 4 then INK 1.5. 2728: while `place.x==null`, draw only the knight ghost, alpha .4, at `(R.bases[0].x+40+dropEdge(0))/2`.
- 2728: `const bad=R.count>0||blockWhy(place.i,place.merge);` if bad, strip and ring in EMBER, ghost alpha .35 (UI-05 gives the words).
Where: 2725-2730, 2778, 3530-3541.
Check on touch: pick, tap the dock gap: put back, food unchanged. Tap the enemy nest: toast, still armed. Lifting a second finger does not drop. Double tap still sends from the nest.
Impact: medium
Effort: M

### UI-19 How to play: correct, short, reachable from the menu
Problem: "You can field 12 knights" is false: the cap is 12 weight slots (791-793). Merge "at half price" is wrong (a 5-food pair costs 8). Food and Auto are not explained. The page overflows every phone by 50 to 80 px and exists only inside a paused match. (047-6, 054-6 pause part, 056-1 to 4, 056-7)
Change:
- 577-583 -> eight paragraphs, first word bold:
  - Win. Break their nest. At 0:00 both nests crumble and the healthier one wins.
  - Food. Cards cost food. It refills by itself up to 10, twice as fast in the last minute.
  - Play. Drag a card onto your side, or tap it, then the field. Tap a card twice to send it from the nest.
  - Roles. ■ walkers beat ● ranged, ● beat ▲ flyers, ▲ beat ■. Many walkers can't reach flyers overhead.
  - Merge. Two the same? Tap the gold Merge button: +60% health and damage for each extra copy. 8-food knights can't merge.
  - Disasters. Tap to aim, tap again to cast. They strike after 1 second.
  - Refresh. ↻ swaps all 3 cards for 1 food.
  - Army. Big knights fill your army faster than small ones. Auto plays your cards for you.
- 584: "P pause" -> "P pause / resume".
- 549: add `<button id="helpBtn">How to play</button>` before `#deckBtn`; onclick: `$("pause").querySelector("h1").textContent="How to play";$("pQuit").hidden=true;$("resume").textContent="Back";show("pause");`. pause() sets "Paused", pQuit visible, "Resume". 3556 resume starts with `if(!R){show("menu");return;}`.
- 845 toast: "one stronger knight" -> "one stronger squad" when `SP[c].n>1`.
- Phone block: `#pause .page{max-width:760px}#pause .rules{display:grid;grid-template-columns:1fr 1fr;gap:6px 22px}#pause .rules h2{grid-column:1/-1}#pause .rules p{margin:0;font-size:16px;line-height:1.25}`.
Where: 549, 573-586, 845, 3551, 3556, CSS.
Check: no scrolling at 844x390, 740x360, 667x375 (audit 056 measured 318 to 335 px with slightly shorter text; trim words if over). The menu row still fits one line at 667 (UI-22 frees room). Back returns to the menu.
Impact: medium
Effort: S

### UI-20 Refresh: protect pairs, say why it is off
Problem: one tap throws away a ready merge pair. When off, it only fades. It looks live during the countdown but does nothing. It sounds like hatching. A same-knight replacement does not deal in, so it looks unused. (046-6, 048-1, 3, 4, 6, 7, 065-4)
Change:
- New, used in 2783 and key R (3548):
```js
function askRefresh(){const p=M.pl[0],left=(p.rerollT||0)-R.t,now=performance.now();
  if(R.count>0)return toast("Wait for Fight!");
  if(left>0)return toast(`Refresh ready in ${Math.ceil(left)} s`);
  if(p.food<KC.reroll){foodNudge();return toast("Refresh needs 1 food");}
  if(p.hand.some((c,i)=>mergeN(p.hand,i)>1)&&now-(askRefresh.t||-9999)>2000){askRefresh.t=now;return toast("This swaps your pair away. Tap Refresh again to do it.");}
  askRefresh.t=0;refreshHand(0);}
```
- 2843: instead of `rb.disabled=...`: `rb.setAttribute("aria-disabled",R.count>0||left>0||p.food<KC.reroll);setT(rb.querySelector("b"),left>0?Math.ceil(left):"↻");setT(rb.querySelector("small"),left>0?"Wait":p.food<KC.reroll?"Need 1":"1 food");`
- 318: `:disabled{opacity:.6}` -> `[aria-disabled=true]{color:var(--muted)}`; its small text `var(--ink)`. 2782: `rb.setAttribute("aria-label","Refresh: swap all 3 cards for 1 food")`.
- 818: for team 0 `sfx("ui")` instead of "hatch", and `renderHand.prev=[]` before renderHand(). 814 dealHand: `p.fresh=[...slots]`; 2777: `if(prev[i]!==c||p.fresh?.includes(i))`; clear `p.fresh` after the loop.
Where: 318, 814-818, 2777, 2782-2783, 2843, 3548.
Check: with a pair the first tap only warns, a second within 2 s swaps. Cooldown counts 6 to 1. All three cards deal in.
Impact: medium
Effort: S

### UI-21 Auto explains itself and respects your hand
Problem: Auto is saved (1006) and returns in every later match without a word, which also hides the coach (2854). While on, the bot's play clears your picked card (847 sets place=null) and your own refusals are muted (841). (049-3, 049-4)
Change:
- setAuto 1005: when `state==="play"` toast "Auto on: your knights are played for you. Tap again to take over." or "Auto off: you play the cards". 926: if `autoOn&&!preview` show the "Auto on" toast instead of the arena toast.
- 2851 quickStart: `if(!coach.done&&autoOn)setAuto(false);` before startRound.
- 1517: `if(p.bot||p.auto)` -> `if(p.bot||p.auto&&!(p.team===0&&(drag||place&&R.t-place.t<4)))`; add `t:R.t` wherever place is created (3530, 3534). The 4 s limit stops a forgotten pick from stalling Auto.
- 841: drop `&&!p.auto` (botThink checks food and army room first). In the UI-05 code drop the `!p.auto` tests too.
- `#dock #autoBtn[aria-pressed=true]{background:var(--ember-d)}`.
Where: 405, 841, 926, 1005, 1517, 2851, 3530, 3534.
Check: Auto on, pick a card: it stays up to 4 s and can be dropped. A full Auto round shows no refusal toasts.
Impact: medium
Effort: S

### UI-22 The menu remembers you and explains the bot
Problem: pickCls is null after every reload although everything else is saved. Easy, Normal and Hard are explained only in a hover title. "Sound on" sits 8 px after Hard in the same style. (051-3, 5, 6, 064-6)
Change:
- 2850: `pickCls=(()=>{try{const c=localStorage.getItem("anthold-cls");return CLASSES[c]?c:null;}catch(e){return null;}})()`; save it (in try) in quickStart (2851) and dkGo (2827).
- 549: after `#diffs` add `<span id="diffNote"></span>` (13px, muted); menu(): `$("diffNote").textContent={easy:"Bot food -20%",normal:"Bot food equal",hard:"Bot food +20%"}[pickDiff]`.
- Move `#sndMenu` from 549 into the header (546) with `margin-left:auto`. Upright grid at 509: `#deckBtn` spans 1/4.
- Words: 2885 "All classes" -> "All colonies", "Class n of 8" -> "Colony n of 8"; 3584 "Choose your class first." -> "Pick a colony first."
Where: 509, 546-549, 2827, 2850-2851, 2867-2885, 3584.
Check: play Bees, reload: Bees chosen, Start enabled, one tap to fight. A first-time visitor still has nothing chosen. One footer row at 667.
Impact: medium
Effort: S

### UI-23 Relics: show the total, drop the fake levels, point at empty slots
Problem: relic effects sit below the fold and the slots scroll away; "Lv 1, 0/2" never changes (nothing writes the collection, 870); there is no total. The default leaves 3 of 6 slots empty although every relic is owned, and in audit 054's runs six good relics beat three commons 45 to 3. (054-1 UI part, 3, 5, 6, 7)
Change:
- 2823: delete the `.tc-foot` span.
- ``const loadSum=l=>{const s={};for(const id of l)for(const k in BOOST[id].fx)s[k]=(s[k]||0)+BOOST[id].fx[k];return Object.entries(s).map(([k,v])=>`+${Math.round(v*100)}% ${STAT[k][1]}`).join(", ");};`` 2815 and 2825: `#dkN` = `4 of 6 · +27% health, +25% damage` (one line, ellipsis on phones).
- 2819: `if(!on&&load.length>=KC.loadout)e.classList.add("full")`; CSS `.tc.full{opacity:.6}`.
- 2786 art(): show the first two stat glyphs for every relic (the "Beetles only" line already names the class).
- 2879: `const free=pickCls?KC.loadout-loadLoadout(pickCls).length:0;$("deckBtn").textContent=free?`My deck (${free} relics free)`:"My deck";`
Where: 2784-2826, 2879, CSS.
Check: the sum equals the card values added by hand; a seventh relic is dimmed and toasts; the menu note goes at 6 of 6 and the menu row fits at 667.
Impact: medium
Effort: S

### UI-24 Dossier facts match the card game
Problem: by the game's own cost formula, average card food is Ants 4.8 (called "Cheapest"), Beetles 4.6, Scorpions 5.0, Flies and Butterflies 2.4; average speed is Termites 0.81 ("The slowest army") against Beetles 0.66 and Scorpions 0.71. Dung Beetle says four times, `siege` is 2.5. "Hatches 30% faster" and "slow to hatch" refer to `cd`, which cards never use. Forager Bee is listed but cannot be in a deck (803). Portrait heads are cut. (052-3, 4, 5)
Change (words and one crop, no numbers):
- 614 pro -> "Fields the most ground troops; crowds climb into ladders to reach flyers". 625 desc -> "Three to a card. Strength in numbers." 619 con -> "Expensive and slow on the march". 620 pro: "more food" -> "a little more food". 621 con -> "Slow walkers". 630: "four times the damage" -> "two and a half times the damage". 676 bees how -> "The hive: cheap flyers, ready at once".
- 2890: `c.species.filter(id=>!SP[id].forage).map(...)`.
- 3472: solo `14` -> `5`. 3483: `H*.74` -> `H*.72`, `by=fl?gy-3+Math.sin(t*4):gy+1` (calculated by audit 052, not run).
Where: lines listed.
Check: rosters of Flies and Beetles: no head touches the frame. The diff changes only strings in CLASSES, SP and DEPLOY.
Impact: low
Effort: S

### UI-25 Keyboard, screen reader and reduced-motion basics
Problem: menu(), deck draw() and renderHand() rebuild their buttons, so focus falls to the page body after each press. Behind pause and the end card Tab still reaches the hand. Arrow keys cannot place a knight. Countdown zoom, special flash and nest waves ignore reduced motion. (065-1, 2, 3, 5, 6)
Change:
- Ids: 2872 `b.id="pk_"+k`, 2878 `b.id="df_"+k`, 2800 `"dks_"+k`, 2812 `"dkc_"+c`. In the three functions, first `const f=document.activeElement?.id;`, last `if(f&&$(f))$(f).focus({preventScroll:true});`. ciBack focuses `sumDos` if present.
- 2762 show(): `$("hud").inert=!!id;`. 564 and 573: `role="dialog" aria-modal="true"` with `aria-label` "Result" / "Pause".
- keydown (3543) while `place`: Left and Right set `place.x=deployX(0,(place.x??R.bases[0].x+40)±40)`; Enter with `place.x!=null`: `e.preventDefault();playCard(0,place.i,place.merge,place.x,0)`. 2779: merge = `e.shiftKey||!!e.target.closest(".cmerge")`.
- 588 canvas `role="img" aria-label="Battlefield"`; 526 and 528 `role="group"` with "Your nest health" / "Enemy nest health"; difficulty buttons `aria-pressed`; 3744 and the three sound buttons lose aria-pressed (the text already says on or off; drop rule 415); renderHand sets `aria-label` to name, role and cost.
- Under `calm`: 2693 and 2710-2711 skip glow and rays; 2712 uses t=.5; 2720 skips waves; 2733 `s=1`.
Where: lines listed.
Check: play with keys only: 1, Right five times, Enter drops a knight. Tab on the end card reaches Rematch first. With reduced motion emulated there is no gold flash.
Impact: low
Effort: M

## Dropped

No finding asked for a paid tool, bigger knights, a moving camera, faster swings or a freeze-frame. These were left out:

Combat balance, not UI (allowed only with a balance retest; pass to the balance area)
1. 043-1 overtime at 2:00 instead of 3:00: changes income in every long round.
2. 054-1 six best relics by default and for the Normal bot, or a cap on the bonus: changes combat strength. UI-23 only points at the empty slots.
3. 048-5 let the bot and Auto refresh: changes bot strength.

Not reachable now: online play is hidden by line 218 (`#menu .net{display:none}`). Do these when it returns
4. 049-1 no way out of, or mute in, an online match.
5. 055-1 wrong stats on the guest's end card.
6. 055-5 online end card is a dead end.
7. 056-2 (online part) and 057-6 no lesson or rules online.
8. 061-7 (online part) guests see no merge stars.
9. 062-7 guests see no numbers.
10. 064-4 guests get no worded disaster warning.

Wrong, replaced or not worth it
11. 045-2 "Forager Bee reads FLYER in the hand": wrong, deckPool (803) keeps it out of every deck. The dossier part is in UI-24.
12. 045-1 "tight" Merge layout and 058-1 width-limited layout: replaced by the one stacked layout in UI-02, run at three widths.
13. 058-3 bigger font for role marks and 060-3 bone-coloured marks: replaced by the outlined shapes in UI-11.
14. 054-7 (relabel part) swap the rarity of Honeycomb Walls and Night Chorus: no player benefit while every relic is owned.
15. 065-5 (switch part) in-game "Less motion" button: the phone's own setting covers it once UI-25 adds the missing checks.
16. 057-5 (tip part) "Save it for a crowd": UI-07 shows who will be hit before casting.

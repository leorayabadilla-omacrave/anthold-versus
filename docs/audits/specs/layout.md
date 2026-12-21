# Layout specs (audits 023-041), ranked by player impact per hour

How to use
- Line numbers are those of code.html = versus.html; the quoted code was checked there. Work from the bottom of the file up, or search for the quoted text, because edits shift lines.
- **Block P** = one new `@media (max-height:520px){ ... }` (phones held sideways). **Block S** = `@media (max-height:520px) and (max-width:780px){ ... }`. **Block T** = `@media (pointer:coarse) and (min-width:701px) and (min-height:521px){ ... }` (tablets). Put P, S, T in that order right before `</style>` (line 522), so they win over the many older rules. Do not edit old rules unless told to.
- "Tried" = the auditor ran it. "Not tried" = from code or arithmetic only: look at a screenshot before accepting it.
- Dependencies: LA-03 before LA-08 and LA-11. LA-13 before LA-11. LA-12 with LA-16.
- Combat: only LA-13 and LA-25 change rules. LA-03 and LA-11 change shot flight paths a little. Run the balance check once after these four.
- After all edits rebuild app/index.html with app/build-app.py.

### LA-01 Battle must stop behind the "turn sideways" screen, and that screen needs buttons
Problem: Held upright, the match runs unseen (12 s of food, units and nest damage measured). Start never tries to turn the phone. The screen has no button and does not mention rotation lock. (037)
Change:
- Before `frame()` (3858): `const TURN=matchMedia("(orientation:portrait) and (pointer:coarse)");`
- Line 3862: `if(state==="play"){` -> `if(state==="play"&&!(TURN.matches&&M&&!M.online)){`. Online matches keep running.
- Call `goLandscape();` in `quickStart()` (2851, after the `!pickCls` check), in `dkGo.onclick` (2827, after the deckOk check), and first in `rAgain.onclick` (1539).
- Line 572: span text -> `The battle waits for you. Not turning? Switch off rotation lock.`; after the span add `<div class="row" style="justify-content:center;margin-top:16px"><button class="go" id="rotGo">Turn it for me</button><button id="rotMenu">Menu</button></div>`. CSS: `#rotate button{min-height:48px}`.
- After line 3557: `$("rotGo").onclick=goLandscape;$("rotGo").hidden=!document.documentElement.requestFullscreen;$("rotMenu").onclick=menu;`
Where: frame(), quickStart(), deckScreen(), endRound(), #rotate.
Check: 390x844 --touch: start, wait 10 s, R.t unchanged; turn to 844x390, R.t moves on. Menu returns to the menu. requestFullscreen is called once per start. iPhones may refuse the lock; the screen stays as the fallback.
Impact: high
Effort: S

### LA-02 Merge card: no field jump, and no 23 px button on small phones
Problem: A matching pair makes the phone dock grow 95 -> 117 px; the field moves up 22 px and the arena re-bakes (25-93 ms on a PC). On 667x375 the Merge button is a 23 px sliver, because line 478 fixes a 58 px portrait column. (023, 025, 032, 033)
Change:
- Block P: `#dock #units .hc.merge{margin-top:-22px}` (tried: dock stays 95 px, field 250 px; the card pokes up over empty soil).
- Block P: `#dock:has(.hc.merge) #clashBox.near{bottom:calc(100% + 24px)}` so the army pill does not sit on a raised first card (not tried).
- Block S: `#dock #units .hc.merge{grid-template-columns:36px minmax(0,1fr)} #dock #units .hc.merge .cart{width:36px} #dock #units .hc .cmerge{padding:2px 3px} #dock #units .hc .cmerge em{font-size:14px} #dock #units .hc .cbonus{display:none!important} #dock #units .hc.merge .csend{font-size:9px}`
- Ship with LA-04 (food column 62 px in Block S). Tried together at 667x375: button 69x64 px, text fits.
Where: CSS 448-479.
Check: `--dockH` identical for three different cards and for a pair at 844x390, 740x360 and 667x375; `baked.key` unchanged when a pair is dealt; Merge button at least 60 px wide at 667.
Impact: high
Effort: S

### LA-03 One floor line for knights, nests, flags and ground effects; Creek knights on the bridge
Problem: Knights stand at groundY + laneY (y 520), but nests, banner poles, shockwaves, the quake rift, flames, kick dust and embers use groundY alone (y 560), 25 px lower. On The Creek feet are at y 551, in the water in front of the bridge deck (y 472-506). (023, 028, 029)
Change:
- MAPS 771-776: terrain y 560 -> 520 in every map except The Creek, which becomes `terrain:[[0,492],[1400,492]]`; delete its `lanes:[-32,-9,14]`.
- Line 918: `LANE_DY.fill((map.lanes||[0,-40])[1]);` -> `LANE_DY.fill(0);`. Line 1548: `[-40,-40,-40]` -> `[0,0,0]`.
- First statement of resize() (3716): `VIEW.bottom=(R?groundY(WW/2):520)+86;` (was a fixed 630, line 3715). Feet then sit at the same screen height on every map, about 54 px above the dock at 844x390, and unused ground becomes sky.
- Do NOT also change NEST.sink or add LANE_DY to single effects: this one change covers them all.
Where: MAPS, startRound(), LANE_DY, resize().
Check: On the five other maps knights keep world y 520. Screenshot all six arenas at 844x390 and 667x375: nests stand on the floor, "your nest" labels (base y + 40) are not cut by the dock, Creek feet are mid-deck, the shockwave ring is at the victim's feet. Creek and Log terrain tried; the other four maps and the VIEW.bottom value not tried. Shots at nests fly slightly flatter: include in the balance check.
Impact: high
Effort: S

### LA-04 Phone dock columns: wider cards, whole role words, readable buttons
Problem: Food is 96 px wide, and Next is 60 px although 44 was asked for (no border-box). At 667 the role reads "W...". Auto, Pause and food rate are 9 px, Next is 8 px. Pause does not line up with Auto. (025, 033)
Change:
- Block P: `#dock{grid-template-columns:68px minmax(0,1fr) 76px} #dock .acts{grid-template-columns:1fr} #dock .acts button,#dock #autoBtn{font-size:11px} #dock #autoBtn::before{display:none} #dock .food small,#dock #units .card.next small,#dock #units .card.reroll small{font-size:10px} #dock #units .card.next{box-sizing:border-box;width:44px;padding:3px} #dock #units .card.next img{max-width:100%}`. The Auto switch picture is hidden so "Auto off" fits 76 px; the word and the red fill still show the state.
- Block S: `#dock{grid-template-columns:62px minmax(0,1fr) 76px} #dock #units .hc:not(.merge) .crole{font-size:11px!important;letter-spacing:0}`
Where: CSS 319, 340-367, 390, 403-405, 454-460.
Check: 667x375 and 740x360: Walker, Flyer, Ranged and Disaster labels are whole (scrollWidth <= clientWidth). Next = 44 px. Auto and Pause have equal left and right edges. Column widths tried; 11 px button text not tried.
Impact: high
Effort: S

### LA-05 Lock the end card for a moment
Problem: The end card appears 1.2 s after the win with Rematch exactly over hand card 1. A player still tapping starts a new match and never sees the result. (041)
Change: Line 1540 -> `setTimeout(()=>{if(state!=="rend")return;const b=[$("rAgain"),$("rGo")];b.forEach(x=>x.disabled=true);show("rend");setTimeout(()=>b.forEach(x=>x.disabled=false),700);},1200);`. CSS: `#rend button:disabled{opacity:1}`.
Where: endRound().
Check: Tap card 1's spot every 100 ms through a win and stop when the card shows: the card stays. After 0.7 s Rematch works. Same after a second match.
Impact: high
Effort: S

### LA-06 Messages visible on the deck screen, and shown long enough
Problem: #toast lives inside #hud (541), which show() hides when there is no round, and overlays are z-index 50. So "A deck holds 8 cards", "Your deck needs 8 cards" and all relic limits never show. In battle every toast lasts 2.6 s whatever its length, and a merge message can wipe a disaster warning. (037, 038, 040)
Change:
- Move `<div id="toast" hidden></div>` from line 541 to just before `#rotate` (572). CSS: `#toast{z-index:60}#toast.urgent{background:var(--ember);box-shadow:4px 4px 0 var(--ink)}`.
- Line 2763: `function toast(t,urgent){const now=performance.now();if(!urgent&&now<(toast.until||0))return;if(urgent)toast.until=now+1000;const el=$("toast");el.textContent=t;el.classList.toggle("urgent",urgent===true);el.hidden=false;clearTimeout(toast.h);toast.h=setTimeout(()=>el.hidden=true,Math.max(2600,t.length*55));}`
- Line 1420: pass `true` as second argument of the "strikes in 1 second!" toast.
Where: HTML 541/572, toast(), disEngine().
Check: Deck screen with 8 of 8: tap a card, the message shows above the page. Take one out, tap To battle: message shows. Merge within 1 s of a disaster warning: the warning stays.
Impact: high
Effort: S

### LA-07 Deck screen on phones: deck on the left, cards on the right
Problem: On opening, 0 of 13 cards are fully visible at all five phone sizes. The deck row and tabs scroll away when you reach the cards. Footer buttons touch and are 28 px high. Knights sit half outside their round frame. Back drops edits silently. (033, 034, 035, 036, 040)
Change:
- After Block T add (layout tried: 4 whole cards at 844, 3 at 740, 2 at 667):
```css
@media (max-height:520px) and (orientation:landscape){
#draft .page.deckpg{height:calc(100dvh - 16px);max-height:none;overflow:hidden;grid-template-columns:270px minmax(0,1fr);grid-template-rows:auto minmax(0,1fr) auto;gap:6px 14px;padding:8px 14px 0}
.deckpg .cx-head{grid-column:1;grid-row:1/3;flex-direction:column;flex-wrap:nowrap;align-items:stretch;justify-content:flex-start;gap:6px}
.deckpg .cx-title .sig,.deckpg .cx-title .tag{display:none}.deckpg .cx-load{display:block}
.deckpg #dkDeck,.deckpg #dkSlots{display:grid;gap:5px;margin-top:4px}.deckpg #dkDeck{grid-template-columns:repeat(4,1fr)}.deckpg #dkSlots{grid-template-columns:repeat(6,1fr)}
.deckpg #dkDeck .slot,.deckpg #dkSlots .slot{width:auto;min-width:0;height:48px}
.deckpg .cx-tabs{grid-column:2;grid-row:1}.deckpg .cx-tabs button{min-height:36px}
.deckpg .cx-grid{grid-column:2;grid-row:2;overflow-y:auto;align-content:start;grid-auto-rows:max-content;padding:4px 4px 8px}
.deckpg .cf{grid-column:1/3;position:static;margin:0 -14px;padding:5px 14px}
.tc-art img.pix{width:100%!important;height:100%!important}}
@media (max-height:350px) and (orientation:landscape){.deckpg #dkDeck .slot,.deckpg #dkSlots .slot{height:44px}}
```
- All sizes, after line 312: `.deckpg .cf{display:flex;align-items:center;gap:10px}.deckpg .cf .sp1{flex:1}.deckpg .cf button{min-height:44px}`.
- deckScreen `draw` (2803): first line `const top=$("dkPool").scrollTop;`; set it back after BOTH pool builds (before the `return` on 2815 and at the end, 2825). Tab onclick (2807): after draw(), `$("dkPool").scrollTop=0`.
- Line 2826: `$("dkBack").onclick=()=>{if(deckOk(cls,deck))saveDeck(cls,deck);else toast("Deck not saved: it needs 8 cards");saveLoadout(cls,load);menu();}` (needs LA-06).
Where: CSS, deckScreen().
Check: Whole cards on opening as above; the deck stays put while the pool scrolls; swap two cards, Back, reopen: the swap is there. 1024x768 and 1366x768: To battle at the far right, 10 px gaps. Upright rules (514-519) still win when upright.
Impact: high
Effort: M

### LA-08 First-match tip off the landing lane; readable GET READY
Problem: The coach tip covers the drop strip, the landing ring and fighters' legs, while the ground below is empty. GET READY is dark ink without an outline, and the coach says it a second time. (023, 024, 038)
Change:
- Line 488: `#coach{font-size:16px;padding:7px 14px;bottom:calc(var(--dockH,120px) + 40px)}` -> `#coach{font-size:15px;padding:5px 12px;bottom:calc(var(--dockH,120px) + 12px)}`.
- coach() 2858: `R.count>0?"Get ready…":"Tap a knight card"` -> `R.count>0?"":"Tap a knight card"`; merge tip -> `"Two alike? Merge them into one stronger knight"`.
- drawOver() 2735-2736: before each INK fillText (the number and GET READY) set `ctx.lineJoin="round";ctx.lineWidth=8;ctx.strokeStyle=BONE;` and strokeText with the same arguments.
Where: CSS 488, coach(), drawOver().
Check: 844x390 and 667x375 with localStorage anthold-met cleared and a card armed: the tip's top is below the landing ring; it stays readable beside a raised merge card. GET READY readable on all six arenas.
Impact: high
Effort: S

### LA-09 Dossier: choose buttons on screen, one set of buttons, right colony
Problem: Choose and Start are off screen on every phone (262-710 px of scrolling). At 760 px wide or less it becomes one column with no knights visible and a scroll inside a scroll. The menu's red Start stays below it and starts a different colony from the one shown. The dossier's red button says "Chosen" and only goes back. (033, 035, 036, 041)
Change:
- Move line 510 out of the upright block to after line 226, so it applies at every size.
- Block P (tried): `#clsInfo .dz{grid-template-columns:minmax(0,1fr) minmax(0,1.2fr)} #clsInfo .roster{max-height:none;overflow:visible} #clsInfo .dr>.row{position:sticky;bottom:-8px;background:var(--bone);padding:6px 0;z-index:2} #clsInfo .dr>.row button{min-height:44px} #clsInfo .nav{position:sticky;top:-8px;background:var(--bone);z-index:3} #clsInfo .nav .tag{display:none} #clsInfo .nav button{min-height:40px}`
- dossier() 2892: `<button id="ciPick">${pickCls===k?"Keep "+c.name:"Choose "+c.name}</button><button class="go" id="ciStart">Start battle</button>`.
- Line 223: `max-height:64vh` -> `68vh` (tablets cut the fifth knight; phones already have none).
Where: CSS 223, 228, 260, 510; dossier().
Check: 844x390, 740x360, 667x375, 568x320: both buttons visible without scrolling, knights beside the art, one scroll area. Next, then Start battle, starts the shown colony. No .foot or #clsSum while it is open, at 1366x768 too.
Impact: high
Effort: S

### LA-10 Knights close up in ranks instead of a half-field queue
Problem: spread() (3845) files each side in one line 66 units apart. In a 9-knight siege the last is drawn at 699 units while really standing at 177; 35% of melee swings are drawn over 88 px from any enemy. The depth stagger in laneY (1549) never runs, because 1519 and 3701 always set u.ly, so all feet share one line. The two fronts overlap. Files open at a speed tied to the screen's frame rate. (024, 029, 030, 031)
Change (drawing only, no rule touched):
- Line 1549: `const laneY=u=>u.ly??LANE_DY[u.lane??2],depthK=u=>1;` (dead stagger removed; do not "repair" it: laneY feeds posY, which rules use).
- Line 1552: `const dep=u=>laneY(u)+(u.row||0);`
- Replace spread() 3842-3845:
```js
function spread(dt=DT){ // drawing only: files three deep; the rules keep the real spot
  const T=R.units.filter(u=>!u.dead&&isTroop(u.sp)),fr=[0,1].map(t=>{const x=T.filter(u=>u.team===t).map(u=>u.x);return x.length?(t?Math.min(...x):Math.max(...x)):NaN;}),
    g0=fr[1]-fr[0],mid=(fr[0]+fr[1])/2,cap=66*dt,ez=1-Math.pow(.85,dt*60),er=1-Math.pow(.92,dt*60);
  for(const t of[0,1])for(const air of[false,true]){const d=t?-1:1,back=R.bases[t].x+d*110,f=T.filter(u=>u.team===t&&!!u.sp.fly===air).sort((p,q)=>(q.x-p.x)*d);
    let lim=g0>=0&&g0<80?mid-d*(air?24:10):null,k=0; // fronts touching: open a visible gap between the sides
    for(const u of f){const gap=(air&&k?66:30)*Math.pow(u.sp.size||1,.6);let tx=lim==null?u.x:d>0?Math.min(u.x,lim-gap):Math.max(u.x,lim+gap);
      if((tx-back)*d<0)tx=d>0?Math.max(tx,Math.min(u.x,back)):Math.min(tx,Math.max(u.x,back));lim=tx;
      u.row=(u.row||0)+([0,-13,13][k%3]-(u.row||0))*er;k++;
      u.sx=(u.sx||0)+Math.max(-cap,Math.min(cap,(tx-u.x-(u.sx||0))*ez));u.x+=u.sx;}}}
```
- tween (3836) -> `tween(a,dt)`, and it calls `spread(dt)`. frame(): before 3861, which overwrites lastT, take `const fdt=Math.min(.1,((now||0)-(lastT||now||0))/1000);` and pass it at 3865.
- drawOver 2692: `y=posY(u)` -> `y=posY(u)+(u.row||0)`.
Where: laneY, dep, spread(), tween(), frame() (3858-3865), drawOver().
Check: Bot rounds with a fixed random seed: swing counts and round length equal before and after. Staged 9-walker siege: furthest drawn knight near 400-430. Swings drawn over 140 units from an enemy about 19% (was 35%). Flies v bees and ants v beetles: a gap between the sides. If too tight, try 36-40 instead of 30. The auditor's trial used 30 for flyers too; keeping 66 for flyers, and the frame-time part, are not tried.
Impact: high
Effort: M

### LA-11 Flyers look airborne on a phone
Problem: VIEW.air squashes flight height to 49% at 844x390 (15-40 px of lift on 100 px knights), so flyers' feet hang at walkers' waists while 46 px of sky is unused. (023, 032)
Change (LA-03 and LA-13 first):
- resize() 3720-3721: delete the `VIEW.air=...` assignment; at the end add `VIEW.topY=(top-oy)/scale;`. VIEW (3715): `air:1` -> `topY:200`.
- Before posY (1060): `const liftOf=(u,g)=>Math.min(u.alt,Math.max(30,g-VIEW.topY-18-165*Math.pow(u.sp.size||1,.6)*(u.star>1?1+.15*(u.star-1):1)*(u.vet?VET.scale:1)));`. In posY: `u.alt*VIEW.air` -> `liftOf(u,g)`.
Where: posY(), resize(), VIEW.
Check: 844x390, 740x360, 667x375, all six arenas: Swallowtail and Atlas Moth (also merged x3 and veteran) at height 130 keep their health bar below the top bar. Fewer flyers cover a walker (prototype: 48 of 201 samples -> 11 of 194). Shots start and end at posY, so flight time shifts by a few ticks: include in the balance check.
Impact: high
Effort: S

### LA-12 Health bars and marks on top of knights, with outlines
Problem: draw() paints bars, role marks, chevrons and stars at once (2552-2555), but knights are queued and painted later by flush(), so other knights cover the bars (boxes crossed in 174 of 235 samples). Role marks are about 7.6 px at 85% with no outline (contrast as low as 1.04:1). Team rings and shots have no dark edge. (024, 027, 028, 029, 032, 033)
Change:
- Line 2253: add `labels=[]` to the `let`. First line of draw(): `labels=[];`. Wrap 2552-2555 in `labels.push(()=>{ ... });`. Line 3867: after `flush(main);ctx=main;` add `for(const f of labels)f();` before `drawOver();`.
- Line 2553: `700 12px` -> `700 16px`; `globalAlpha=.85` -> `1`; before fillText add `ctx.lineJoin="round";ctx.lineWidth=3;ctx.strokeStyle=INK;` and strokeText with the same arguments; fill `["#6db1ff","#ff6a4d"][u.team]` (the pair miniMap uses).
- Line 2546: flyer floor `.35` -> `.6`; stroke the ellipse in INK at lineWidth 5, then in TEAMC at 2.5.
- Line 2563: shot rim lineWidth `.8` -> `1.6`.
- Line 2719: multiply z by `Math.max(1,.62*DPR()/scale)` so damage numbers keep their size on small phones (scale is in device pixels while drawing).
- Line 2725: far-side alpha `.22` -> `.4`.
Where: draw(), frame(), drawOver().
Check: Crowded fight at 844x390 on Meadow, Creek and Log: every hurt knight's bar is whole; marks readable in red and blue. No leftover labels when paused or in the menu.
Impact: high
Effort: S

### LA-13 Blue Morpho's dazzle must not depend on screen size (combat)
Problem: Line 1115 measures distance with posY(), which includes the screen's flyer squash. With radius 70, Morpho (height 95-130) reaches walkers on a phone but not on a desktop. (032)
Change: Line 1115: `posY(b)-posY(a)` -> `(altOf(b)-altOf(a))*.5`. Radii unchanged. This keeps today's phone behaviour on every screen.
Where: auraBuffs().
Check: Same result at 844x390 and 1366x768 for a Morpho 40 units from a walker. COMBAT: changes large screens; needed before LA-11. Balance retest for butterflies.
Impact: medium
Effort: S

### LA-14 Quit, Pause and Resume that cannot misfire
Problem: Desktop and tablet Quit is 84x21 px, 2-3 px under Pause, and ends the match with one tap. On the pause page Quit does the same beside Sound. P pauses but cannot resume. The pause page keeps its old scroll position, so Resume can be off screen. (035, 036, 041)
Change:
- Line 393-395 block: third column `84px!important` -> `96px!important`; `#dock .acts button` font 10px -> 12px plus `min-height:32px`; `#autoBtn` font 10px -> 12px; add `#dock .acts #quitBtn{display:none}` (the pause page has Quit match).
- Block T: `#dock .acts #sndBtn{display:none}#dock #pauseBtn{min-height:56px;font-size:15px}#dock{grid-template-columns:76px minmax(0,1fr) 112px!important}`.
- Line 3557: `$("quitBtn").onclick=pause;$("pQuit").onclick=()=>{const b=$("pQuit");if(b.dataset.sure){b.dataset.sure="";b.textContent="Quit match";menu();return;}b.dataset.sure=1;b.textContent="Tap again to quit";setTimeout(()=>{b.dataset.sure="";b.textContent="Quit match";},2500);};`
- Keydown 3544, before the state check: `if(state==="pause"&&!e.repeat&&/^(Escape|p)$/i.test(e.key)){$("resume").click();return;}`. Help text 584: `P pause` -> `P pause / resume`.
- show() 2762: append `if(id)$(id).scrollTop=0;`.
- CSS: `#pause .row button{min-height:44px}#pQuit{margin-left:auto}`. Block P: `#pause .page{max-width:820px} #pause .rules{columns:2;column-gap:22px} #pause .row{position:sticky;top:-8px;background:var(--bone);z-index:2}`.
Where: CSS 393-397, 3543-3557, show().
Check: One tap on Quit never leaves the match. P, P: state is play. 844x390 and 667x375: the pause page fits without scrolling (tried). Online play is switched off today; when it returns, pause is refused there, so it needs its own Quit.
Impact: high
Effort: S

### LA-15 Safe areas: menus, field and home bar
Problem: viewport-fit is cover, but .overlay has a flat 8 px padding (159), so a camera cut-out covers the Ants card, deck titles and Back. The field ignores the insets too, so about a third of one nest sits behind the camera. The dock leaves 26 px of blank paper above the iPhone home bar. (023, 034, 039, 040, 041)
Change:
- Line 159: `.overlay{padding:8px}` -> `.overlay{padding:8px max(8px,env(safe-area-inset-right,0px)) max(8px,env(safe-area-inset-bottom,0px)) max(8px,env(safe-area-inset-left,0px))}`.
- Block P: `#dock{padding-bottom:max(5px,calc(env(safe-area-inset-bottom,0px) - 8px))}`.
- resize(), after the `const on=...` statement: `const ds=on&&getComputedStyle($("dock")),pad=on?Math.max(0,Math.max(parseFloat(ds.paddingLeft),parseFloat(ds.paddingRight))-23):0;VIEW.w=1340*cv.clientWidth/(cv.clientWidth-2*pad);`
Where: CSS 159, resize().
Check: In a test copy at 932x430 replace env() with 59 px left/right and 21 px bottom: menu at x 59-873, all 8 colonies in one row, nests mostly clear, knights about 8% smaller (never bigger). Without insets VIEW.w is exactly 1340. Look once on a real iPhone. Overlay padding tried, field code not tried.
Impact: medium
Effort: S

### LA-16 Arena wash so knights stand out
Problem: On the Garden Bed 52% of the soil behind bodies is near black. On the Night Porch heads against the garden have 1.01:1 contrast. On Creek, Log and Meadow inked plants sit right behind helmets and bars. (027, 028, 029)
Change: In bake(), end of line 2406 (arena branch, before the nests are drawn). Baked once, no per-frame cost:
```js
const WASH={garden:["224,184,130",100,640,[[0,.25],[.45,.25],[.6,.42],[.85,.42],[1,0]],1],meadow:["239,230,203",100,640,[[0,.3],[.42,.3],[.5,0]]],
  creek:["205,222,224",430,470,[[0,.34],[1,0]]],log:["228,216,176",430,470,[[0,.34],[1,0]]],porch:["110,140,178",395,397,[[0,.35],[1,0]]]}[map.art];
if(WASH)for(const c of WASH[4]?[b,x]:[b]){const h=c.createLinearGradient(0,WASH[1],0,WASH[2]);for(const[s,a]of WASH[3])h.addColorStop(s,`rgba(${WASH[0]},${a})`);
  c.save();c.globalCompositeOperation="source-atop";c.fillStyle=h;c.fillRect(-500,-400,2400,1500);c.restore();}
```
Porch: do not go above .5. The Sandpit needs no wash. Ship with the ring outline of LA-12, since the garden wash lowers ring contrast.
Where: bake().
Check: All six arenas with dark knights (flies, scorpions). No visible seam at y 396 on the porch or y 540 in the garden. Garden, Meadow, Creek and Log values tried; the porch value is calculated.
Impact: medium
Effort: S

### LA-17 Top score bar: wide equal nest bars, fixed clock
Problem: "overtime" and "The nests are crumbling" squeeze the names and make the two health bars unequal (65 v 91 px at 667). Bars are thin, use a third of the strip and start at a different place per colony. The number runs into the clock. (026, 033)
Change:
- hud() 2839: set only `` `${Math.floor(left/60)}:${String(Math.floor(left%60)).padStart(2,"0")}` `` and add `$("rnd").classList.toggle("hot",!!R.ot);`. Both events are already announced (1522-1523).
- HTML 526 and 528: move `<b id="pHpN">` and `<b id="eHpN">` inside their `.bar` spans, after the `<i>`.
- CSS, end of file: `#score{min-width:64px}#rnd.hot{color:var(--ember-d)}#top .bar{position:relative}#top .bar b{position:absolute;left:6px;top:0;font-size:14px;line-height:16px;color:var(--bone);text-shadow:1px 0 var(--ink),-1px 0 var(--ink),0 1px var(--ink),0 -1px var(--ink)}#top .bar.red b{left:auto;right:6px}`
- `@media (min-width:641px) and (orientation:landscape){#top .who{flex:0 0 7.4em}#top .side.r .who{text-align:right}#top .bar{flex:1 1 0;width:auto;min-width:0;height:16px}}`
- `@media (max-width:640px) and (orientation:landscape){#top .who{font-size:0;flex:none}#top .bar{flex:1 1 0;width:auto;height:16px}}`
- Upright rule 497: add `.bar{height:16px}` so the numbers fit there too. Block P: `#rnd{font-size:20px}`.
Where: hud(), #top.
Check: Butterflies v Ants at 844x390 and 667x375 in normal time, overtime and after 4:00: bars equal within 1 px, names whole, strip still 35 px high. Numbers readable on a full and an empty bar.
Impact: medium
Effort: S

### LA-18 Phone menu: one tidy row, whole names, colony remembered
Problem: At 667x375 names split ("Butterfl/y") and Hard wraps to a second row. Sound looks like a fourth bot level. Buttons are 34 px high. 115-125 px of height is empty while art is 71 px. The panel jumps on the first pick. Start is disabled on every visit. (033, 034, 039)
Change:
- HTML: move `#sndMenu` from .foot (549) into header.mh (546). Line 509: `#menu .foot #deckBtn{grid-column:2/4}` -> `1/4`.
- Block P: `#menu{--ah:clamp(64px,calc(100vh - 286px),92px)} #menu .mh{justify-content:space-between;align-items:center;flex-wrap:nowrap} #menu .pick .art{height:var(--ah)} #menu .pick{padding-top:calc(.24*var(--ah) + 2px)} #menu .foot button{min-height:44px} #menu .foot #diffs{flex-wrap:nowrap;gap:6px} #menu .sum{display:grid;grid-template-columns:1fr auto;gap:2px 14px;min-height:44px;font-size:15px} #menu .sum .pro,#menu .sum .con{grid-column:1} #menu .sum button{grid-column:2;grid-row:1/3;min-height:40px}`
- `@media (max-height:520px) and (max-width:700px){#menu .pick b{font-size:11px;overflow-wrap:normal}#menu .foot button{padding:9px 10px}}`
- menu() 2875 onclick: `pickCls=k;try{localStorage.setItem("anthold-cls",k);}catch(e){}menu();`. Line 2850: `pickCls=(()=>{try{const c=localStorage.getItem("anthold-cls");return CLASSES[c]?c:null;}catch(e){return null;}})()`.
Where: menu(), CSS 221-265, 489-490, 509.
Check: 844x390, 740x360, 667x375: no scrolling, one bottom row, whole names, no jump on the first pick, wing and weapon tips not cropped worse than now. Second visit: Start enabled. First visit: "Tap a colony to pick it." Row, names, summary tried; 92 px art and 44 px buttons together by arithmetic only (about 310 px at 360 high).
Impact: medium
Effort: M

### LA-19 Disaster banner as a plaque under the score bar
Problem: The tilted full-width stripe covers y -2 to 133: the score bar, most of the health bars and its own warning toast, for 1.6 s. (038)
Change: Line 319: replace `#disBanner{top:9%!important}` with `#disBanner{top:calc(74px + env(safe-area-inset-top,0px))!important;left:50%;right:auto;width:max-content;transform:translateX(-50%) skewY(-2deg)}`. Block P: `#disBanner{top:calc(52px + env(safe-area-inset-top,0px))!important} #disBanner>div{padding:3px 22px 5px!important} #disBanner b{font-size:26px!important}`. disIntro() (2571), after the banner texts: `$("toast").hidden=true;toast.until=0;`.
Where: CSS 319, disIntro().
Check: 844x390, longest disaster name: both health bars and names visible through the whole animation. The slash and slam animations do not set the banner's own transform, so the centring holds. A plaque at 46 px was tried.
Impact: medium
Effort: S

### LA-20 Sieges: visible banner, calm flashes, blows on the wall
Problem: The banner pole stands where attackers stop (130 units from the nest centre) and is hidden in every siege. The nest flashes white on each hit, estimated up to 9 times a second (guideline: 3). Bursts appear inside the nest, 55 px behind the wall being hit. (024, 030)
Change:
- draw(): move the sigil block 2505-2507 above the nest block (2500). x -> `b.x-dir*40+nj[i][0]`, pole from g-60 to g-262, ball at g-264, flag translate g-252. The nest picture's top is at g-216, so more than half of the shield shows above the roof.
- hurtBase 1076: `b.flash=8;` -> `if(R.t-(b.flT??-9)>.4){b.flash=8;b.flT=R.t;}`.
- land() 1156, the R.hits push only: x `t.x-u.dir*34` -> `t.x-u.dir*100`; y -> `groundY(t.x)-70-Math.random()*40`. Drawing only.
Where: draw(), hurtBase(), land().
Check: 9-knight siege with all 8 nests at 844x390 and 667x375: shield visible and clear of the top bar; tune g-252 by eye. At most 3 flashes a second. Not tried.
Impact: medium
Effort: S

### LA-21 Tablet and desktop cards: no jump, and use the empty space
Problem: On desktop the 333x103 px cards show only name, portrait and role, because line 319 hides health, damage and ability at every size. On tablets a pair moves the field 6 px and re-bakes (441-486 ms). Merge is 88x19 px on desktop. Newly dealt cards do not lift on hover. (035, 036)
Change:
- Line 319: wrap `#dock #units .hc .cchips,#dock #units .hc .cdesc{display:none!important}` and `#dock #units .hc:not(.merge) .crole{...}` in `@media (max-height:520px),(max-width:700px){ }`. Move both together, or text overlaps. Phones stay as slim as now.
- Block T: `#dock #units .hc{box-sizing:border-box;min-height:124px!important} #dock .food small,#dock #units .card small{font-size:13px!important}`.
- After 421: `@media (hover:hover) and (min-height:521px){#dock #units .hc .cmerge{font-size:13px;padding:6px 12px}#dock #units .hc .cmerge small{font-size:12px}}`.
- Line 427: `both` -> `backwards` (the finished animation held the transform, which blocks the hover and the picked-card lift).
Where: CSS 319, 393-427.
Check: 1366x768: health, damage and ability shown, dock at most 2 px taller (tried: 1.2 px). 1024x768 --touch: `--dockH` and `baked.key` equal with and without a pair (124 px not tried; at 106 px 0.3 px remained, so raise it until exactly equal). The owner asked for slim cards: show him the desktop picture before keeping it.
Impact: medium
Effort: S

### LA-22 Special effects and free insects readable on every floor
Problem: Gold charge rings and landing rays are 1.5:1 on the Meadow's tan. Dust is 1.21:1 on the Sandpit. Free insects float 7-9 px above their shadows (blank space under their feet). Wildfire draws flames on knights whom the Creek's water protects. (027, 028, 029)
Change:
- 2694: stroke INK lineWidth 5, then "#ffd257" 2.5. 2711: draw the 8 rays in INK lineWidth 7 first, then gold 4.
- 2564: plain dust `"196,170,126"` -> `(R.map.art==="sand"?"128,88,48":"196,170,126")`. 2722: stroke INK lineWidth 4 before BONE 2.
- 2539: add `+(u.sp.bug||u.sp.id==="maggot"?11:0)` to yy.
- Lift the water test (1415) to a top-level `const overWater=u=>R.map.name==="The Creek"&&u.x>447&&u.x<933;`, pass it as `water`, and add `&&!overWater(u)` to the fire conditions on 2513 and 2637.
Where: draw(), drawOver(), disEngine(), drawDisasters0().
Check: A special on Meadow and Sandpit; wave insects' feet on their shadow; Wildfire on the Creek: no flames between x 447 and 933. No combat number changes.
Impact: medium
Effort: S

### LA-23 Tablet and desktop menu buttons at finger size
Problem: Bot level, Sound and My deck are 34 px high, dossier buttons 28, Meet the knights 23. Deck slot names are 8 px. (035, 036)
Change: `@media (pointer:coarse) and (min-width:701px) and (min-height:521px){#menu .foot button,#menu .sum button,#clsInfo .nav button{min-height:44px}}` and `@media (min-width:901px) and (min-height:521px){.deckpg #dkDeck .slot{width:68px}.deckpg .slot b{font-size:11px;max-width:100%;overflow:hidden;text-overflow:ellipsis}}`.
Where: CSS, end of file.
Check: 1024x768 --touch: the menu page still fits (643 px now, about 31 px more). Deck row not wrapped worse than now.
Impact: low
Effort: S

### LA-24 Upright phone: menu, dossier and deck page
Problem: The menu shows 4 of 8 colonies, and the pick's summary is a full scroll away. On 360x640 the dossier opens with no Choose button. The deck page is off centre, with 8 px slot names. (037)
Change:
- In the upright block (496-519): `#menu .pick{padding-top:27px}#menu .pick .art{height:104px}#menu #clsSum{position:sticky;bottom:168px;z-index:3;background:var(--bone);flex-wrap:wrap}#menu #clsSum .pro,#menu #clsSum .con{white-space:normal}`
- After the .dr rule on 513: `#clsInfo .dr{display:contents!important}` (tried). 514: `width:calc(100vw - 16px)!important` -> `width:100%!important` (tried).
- `#draft #dkDeck,#draft #dkSlots{width:100%}#draft .slot b{font-size:10px;max-width:100%}#draft .tc-art img.pix{width:36px!important;height:36px!important}#pause .row button,#rend .row button,#clsInfo .dr .row button{min-height:44px}`
- Short-phone block (520): `#menu #clsSum{bottom:134px}`.
Where: CSS 496-520.
Check: 390x844 and 360x640 --touch: six or more colonies visible, summary visible after a pick and not under the footer, dossier buttons on screen, equal left and right margins on the deck page.
Impact: low
Effort: S

### LA-25 Drop zone: off your own nest, further toward the middle (combat)
Problem: 23% of the drop zone lies on your own nest's art. Only 18% of fighting knights are in the middle 400 units; most fights happen at a nest door. (024)
Change: Line 825 `dir*40` -> `dir*110`; line 2727 `R.bases[0].x+40` -> `+110`. Separately, KC.dropReach (786) `.6` -> `.75` (your edge x 472 -> 557, the enemy's 928 -> 843).
Where: deployX(), KC, drawOver().
Check: COMBAT, for the bot too. Test the two edits one at a time: win rate per colony and round length against the current build. Leave dropReach at .6 if any colony moves out of the accepted band. Sending from the nest (no x) is unchanged. Not tried.
Impact: medium
Effort: M

## Dropped
No finding broke a hard rule outright. These were dropped because they go against an owner decision, touch combat only for looks, or clash with a better fix.
1. Health and damage on normal phone cards (023, 034): the owner chose slim phone cards.
2. Wider 60 px portraits on phone cards (025): same reason, untested.
3. pickTarget nest spread `(u.id*37)%110` (024): changes combat reach for a drawing problem that LA-10 solves in drawing.
4. Per-knight stagger inside laneY or u.ly (029, 030): laneY feeds posY, which rules use. LA-10 uses u.row instead.
5. Flyer file gap 96 (032) and air file one gap further back (031): untested, and they draw attackers even further from what they hit.
6. Lifting extra defenders by u.alt += 28 (030): fights the headroom cap of LA-11; LA-10's rows separate them.
7. NEST.sink 20 -> -20, and LANE_DY added effect by effect (029): LA-03 fixes the cause.
8. Fixed 612 for VIEW.bottom with label offset +26 (023): LA-03 moves floor and labels together.
9. Fixed 100 px cards that keep the dock at 117 px (025): LA-02's tested overlap gives the field 22 px more.
10. "Send 1" laid over the portrait (032): same, LA-02 is tested.
11. Stacked name/merge/send column at small widths (025): LA-02's two columns were tested and keep the portrait.
12. Toast moved to just above the dock (032): the coach tip and army pill are there.
13. Army pill moved right by 128 px (030): it would lie over hand card 1's raised merge card; audit 038 found its place fine.
14. Fading the banner pole near units (024): LA-20 moves it out of the way.
15. 50 px deck slots (033) and title reorder for 932x430 (034): replaced by LA-07.
16. Menu art at 100 px (034): LA-18's 92 px cap crops less.
17. 16 px colony names at 667 (033): not needed with LA-17's fixed name column.

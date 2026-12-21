# Mobile specs (audits 066 to 081)

Ranked by player impact per hour of work. Line numbers are those of code.html / versus.html before any edit: match on the quoted text, not the number.
"TESTED" = run by the spec writer in the headless game with touch, at 844x390 and 667x375 (menu, deck and merge sizes also at 812x375). The exact string replacements for most TESTED items are in `KIT\tmp\spec-mobile-patch.py` (it reads versus.html and writes only a copy in KIT\tmp). Steps files: `KIT\tmp\spec-mobile2.js`, `3.js`, `5.js`, `6.js`.
No spec changes a combat number, march speed, knight size or camera.
Order that matters: MO-01 before MO-13, MO-14, MO-25 (they reuse its `drag` fields). MO-02 before MO-03. "New phone block" = one new `@media (max-height:520px){...}` placed as the last rules before `</style>` (522). After all work run `python build-app.py`.

### MO-01 One finger owns the card: rewrite of the drag and tap input
Problem (063, 067, 068, 079, 080): a second finger steals, misplaces or cancels a drag; holding a card with one thumb and tapping the field with the other drops nothing; a tap that slides 15 px does nothing; a dragged disaster card does nothing; a field tap drops at touch-down with no aim or cancel; near misses round Merge arm a single knight; nothing shown on touch cancels a picked card.
Change:
1. Line 2778, replace `b.onpointerdown`:
```js
b.onpointerdown=e=>{if(e.button>0||drag&&!e.isPrimary)return; // isPrimary: a lone new finger replaces a stale drag, so cards can never lock up
  const mg=b.querySelector(".cmerge"),merge=!!mg&&(e.pointerType==="mouse"?mg.contains(e.target):e.clientX>=mg.getBoundingClientRect().left-4); // touch: right part of the card merges
  drag={id:e.pointerId,i,merge,sx:e.clientX,sy:e.clientY,t:performance.now(),was:place&&place.i===i?place:null,moved:false,out:false};};
```
2. Lines 3533-3539, replace the three window listeners (pointermove, pointerup, pointercancel):
```js
addEventListener("pointermove",e=>{if(drag&&e.pointerId!==drag.id)return;
  if(drag&&!drag.moved&&Math.hypot(e.clientX-drag.sx,e.clientY-drag.sy)>14){drag.moved=true;if(SP[M.pl[0].hand[drag.i]]){place={i:drag.i,merge:drag.merge,x:null};document.querySelectorAll("#units .hc").forEach((b,i)=>b.classList.toggle("armed",i===place.i));}} // the old "else drag=null" is gone; keep the old comment about not rebuilding cards
  if(drag&&drag.moved&&overField(e))drag.out=true;
  if(place){const w=world(e);place.x=overField(e)?w[0]:null;place.lane=laneAt(w[0],w[1]);}});
addEventListener("pointerup",e=>{const d=drag;if(!d||e.pointerId!==d.id)return;drag=null;if(state!=="play")return;
  if(!d.out&&Math.hypot(e.clientX-d.sx,e.clientY-d.sy)<40){if(d.moved)place=d.was;armCard(d.i,d.merge);return;} // a rolling tap is still a tap
  if(overField(e)){const k=SP[M.pl[0].hand[d.i]];if(playCard(0,d.i,d.merge,k?world(e)[0]:undefined,k?laneAt(...world(e)):undefined))return;if(!d.field&&R.count<=0)place=null;}else place=null;
  renderHand();}); // let go over the dock: cancelled. A refused tap-to-place stays picked; a refused drag does not
addEventListener("pointercancel",e=>{if(!drag||e.pointerId!==drag.id)return;if(drag.moved)place=null;drag=null;if(state==="play"&&M)renderHand();});
```
3. Line 3541, start of the canvas pointerdown handler (keep the `aim` tail as it is):
```js
if(state!=="play"||e.button>0)return;
if(drag&&!drag.moved&&SP[M.pl[0].hand[drag.i]]){place={i:drag.i,merge:drag.merge,x:null};drag=null;} // other thumb still on the card
if(place&&!drag){const w=world(e);place.x=w[0];place.lane=laneAt(...w);drag={id:e.pointerId,i:place.i,merge:place.merge,sx:e.clientX,sy:e.clientY,moved:true,out:true,field:true};return;} // drops when the finger lifts, so you can aim or slide to the dock to cancel
```
4. Before it add `$("dock").addEventListener("pointerdown",e=>{if(place&&!drag&&!e.target.closest("button")){place=null;renderHand();}});`
5. Line 3542, canvas contextmenu: after `e.preventDefault();` add `if(drag)return;` (a held finger can fire contextmenu on Android and would cancel the aim).
6. Line 2783: `rb.onclick=()=>{if(!drag)refreshHand(0);}`. Line 912: `drag=null;` at the start of startRound. Line 3551 pause(): after `state="pause";` add `place=null;drag=null;aim=null;`.
Where: renderHand 2778/2783, input block 3533-3542, startRound 912, pause 3551.
Check: TESTED with real multi-touch events: an 18 px slide arms; field touch-down spends nothing and lift drops; two-thumb play drops; a second finger moves nothing; out to the field and back cancels; tapping the food panel cancels; a dragged Hailstorm casts (food 10 to 6); a tap on the name strip above Merge arms merge. Still to try: mouse drag, keys 1-3 and Shift+1 on desktop.
Impact: high. Effort: M

### MO-02 The battle waits while the phone is upright, and comes back with a short count
Problem (071, 072, 078): the round runs on behind "Turn your phone sideways" (whole matches lost unseen); the opening count is spent there; Resume and turning back drop you into live play at once.
Change: above `function frame` add
```js
const upMQ=matchMedia("(orientation:portrait) and (pointer:coarse)"),turned=()=>upMQ.matches&&M&&!M.online,
  again=()=>{if(state==="play"&&R&&!R.over&&!M.online&&R.count<=0)R.count=1.5;}; // reuses the opening count in update()
upMQ.addEventListener("change",()=>{if(!upMQ.matches)again();});
```
Line 3862: `if(state==="play"){let n=0;` -> `if(turned())acc=0;else if(state==="play"){let n=0;`. Line 3556: `$("resume").onclick=()=>{state="play";show(null);again();renderHand();};`
Online keeps running, as it must. Use this gate, not a pause() call in resize(): one mechanism only.
Where: frame() 3862, resume 3556.
Check: TESTED: 60 frames upright: R.t moves 0; back sideways: R.count starts at 1.5 and play resumes; same after Resume. Also check that a disaster in progress holds during the count.
Impact: high. Effort: S

### MO-03 The turn screen helps instead of being a dead end
Problem (071, 072): two sentences, no way out with rotation lock on, no word that the battle is safe, says "phone" on tablets, same text online.
Change: line 572 inner div -> `<b>Turn your screen sideways</b><span id="rotT"></span><p>Screen not turning? Switch off rotation lock in your quick settings.</p><button id="rotQuit">Quit match</button>`. End of startRound: `$("rotT").textContent=M.online?"Quick! Your rival is still fighting.":"Your battle is paused and carries on when you turn.";`. Next to line 3557: `$("rotQuit").onclick=menu;`. CSS in the block at 493: `#rotate p{margin:10px 0 14px;font-size:16px} #rotQuit{min-height:44px}`.
Where: line 572, 493, 912-927, 3557.
Check: 390x844 with touch during a match: text, 44 px button; Quit returns to a usable upright menu.
Impact: medium. Effort: S

### MO-04 Full screen and sideways lock for normal matches and the installed app
Problem (071, 072, 073, 078): goLandscape() is only called from draftScreen (online). Manifest orientation is "any", left over from the portrait layout.
Change:
1. First statement of startRound (912): `if(!preview)goLandscape();` It covers Start, dossier, deck and Rematch. Delete line 3495. Put `goLandscape();` first inside `$("dGo").onclick` (the online Ready tap, about 3518) and first in the resume handler (3556), so a lost full screen can be regained.
2. Replace goLandscape (3490-3491):
```js
function goLandscape(){if(!matchMedia("(pointer:coarse)").matches)return;const el=document.documentElement,
  lock=()=>{try{screen.orientation?.lock?.("landscape")?.catch(()=>{});}catch(e){}};
  if(document.fullscreenElement||matchMedia("(display-mode:fullscreen),(display-mode:standalone)").matches)return lock();
  try{const p=el.requestFullscreen?.({navigationUI:"hide"});if(p)p.then(lock).catch(()=>{}).then(resize);}catch(e){}}
```
3. build-app.py: `"orientation": "any"` -> `"landscape"`; rebuild. iPhones ignore both, so the turn screen stays.
Where: lines above; build-app.py manifest.
Check: the startRound call TESTED (headless went full screen). Parts 2 and 3 need an Android phone with auto-rotate off, in the browser and installed.
Impact: high. Effort: S

### MO-05 The dock keeps one height, so the field never jumps or repaints
Problem (077, 070, 080, 066): a pair in hand makes cards 100 px high instead of 78 and the dock 117 instead of 95: the field jumps 22 px and bake() repaints (0.4 to 0.5 s in headless). On 667 px phones Merge is only 23 px wide and reads "ERGE". Pause is 51 px wide beside 32 px of dead space.
Change: in the new phone block:
```css
@media (max-height:520px){
 #dock #units .hc{height:86px;box-sizing:border-box}
 #dock #units .hc.merge{grid-template-areas:"name name" "art merge";grid-template-rows:auto minmax(0,1fr)}
 #dock #units .hc.merge .csend{grid-area:art;align-self:end;z-index:1;margin:0;padding:3px 0}
 #dock #units .hc.merge .cart{min-height:0;height:100%;box-sizing:border-box}
 #dock #units .hc .cmerge{min-height:0;height:100%;box-sizing:border-box;padding:0 4px}
 #dock .acts{grid-template-columns:1fr}}
@media (max-height:520px) and (max-width:760px){
 #dock #units .hc.merge{grid-template-columns:30px minmax(0,1fr);grid-template-areas:"name name" "send merge";gap:3px 5px}
 #dock #units .hc.merge .cart{display:none}
 #dock #units .hc.merge .csend{grid-area:send;align-self:stretch;display:grid!important;place-items:center;line-height:1.15;white-space:normal}
 #dock #units .hc .cmerge em{font-size:12px;letter-spacing:0}#dock #units .hc .cbonus{display:none!important}}
```
Where: CSS only.
Check: TESTED: dock 103 px and `oy` identical with and without a pair at 844 and 667; Merge 82x50 at 844 and 54x50 at 667 with all text readable; Pause 84x44. With MO-01 the whole right part of the card (86 px high) merges. Confirm `baked.key` is unchanged when a pair arrives.
Impact: high. Effort: S

### MO-06 Cheaper knight scaling and no empty layers: the big frame-time win
Problem (077, 075, 076): line 3867 shrinks every knight with "high" smoothing each frame (217 ms against 80 ms in the same headless fight, no visible difference). Two full-field nest layers are baked, fuzzed, kept (12 MB) and painted every frame although drawNest returns at once when the nest picture is ready.
Change: 3867 `main.imageSmoothingQuality="high"` -> `main.imageSmoothingQuality=scale>.9?"low":"high"` (scale there includes dpr; .9 so 667 px phones at dpr 2, scale 0.996, also qualify). Leave 3470 (`g.`) alone. Lines 2407 and 2479: `nests=M.pl.map((p,i)=>{const[c,n]=mk()` -> `nests=M.pl.map((p,i)=>{if(nestSpr[i])return null;const[c,n]=mk()`. Line 2498: `baked.nests.forEach((c,i)=>ctx.drawImage(` -> `...=>c&&ctx.drawImage(`.
Where: 2407, 2479, 2498, 3867.
Check: TESTED: runs with no page errors and nests still draw. Compare a 10-knight frame before and after at dpr 2: no visible change. Hit a nest: shake and flash still show.
Impact: high. Effort: S

### MO-07 Cards redraw without re-encoding pictures
Problem (067, 069, 076): icon() (2764) encodes a new PNG per card on every renderHand and deck redraw: 16 ms a hand on a PC, 112 to 331 ms from finger to sound at 4x slowdown.
Change: line 2764, rename the current body and cache by sprite canvas:
```js
const ICON=new WeakMap(),icon=sp=>{const s=bugSprite(sp,1);let u=ICON.get(s);if(!u)ICON.set(s,u=iconUrl(sp,s));return u;};
const iconUrl=(sp,s)=>{ /* the old body from "if(!hasAnim(sp)" on */ };
```
Late art gives a new canvas, so a new icon. Leave the picture size alone: once cached, halving it gains little.
Where: 2764.
Check: TESTED: average renderHand 2.6 ms in headless (auditors measured 16-17 ms before).
Impact: high. Effort: S

### MO-08 "Loading the knights" instead of a dead menu
Problem (074, 075): the page is 5.45 MB gzipped. During the download the player sees a title, a gap and dead buttons (about 11 s at 4 Mbit/s).
Change: line 547: inside `<div class="grid" id="classes">` put `<p id="boot" role="status">Loading the knights...</p>`; menu() already empties that box. CSS: `#boot{grid-column:1/-1;min-height:127px;margin:0;display:grid;place-items:center;font:600 18px var(--body)} #menu:has(#boot) :is(.foot,.net){visibility:hidden}`.
Where: 547, CSS end.
Check: open a copy cut off before the script (606): message, no dead buttons. Whole file: message gone after menu().
Impact: high. Effort: S

### MO-09 The back gesture pauses instead of throwing the match away
Problem (078, 079): browser back mid-battle leaves the page; no popstate or pushState in the code.
Change: near pause() (3551):
```js
const mark=()=>{try{if(!(history.state&&history.state.m))history.pushState({m:1},"");}catch(e){}};
addEventListener("popstate",()=>{if(state==="play"||state==="pause"){mark();pause();}});
```
Call `if(!preview)mark();` in startRound. Quit stays on the pause screen; from the menu, back leaves as usual (one extra press after a match). Online, pause() behaves as in MO-18.
Where: 3551, 912.
Check: TESTED: history.back() in play gives state "pause" with M still set. Check a second back stays paused, on Android Chrome and in the installed app.
Impact: high. Effort: S

### MO-10 Safe areas: nothing under the camera or the home bar
Problem (070): `.overlay` padding is flat, 16px (123) and 8px (159): with a 59 px inset the menu starts at x 8, Start runs 35 px past the safe edge, the upright title sits behind the island. The dock adds 5 px on top of the home-bar inset.
Change: line 123 overlay padding `16px` -> `max(16px,env(safe-area-inset-top,0px)) max(16px,env(safe-area-inset-right,0px)) max(16px,env(safe-area-inset-bottom,0px)) max(16px,env(safe-area-inset-left,0px))`; line 159 the same with 8px. Line 341 dock bottom padding `calc(5px + env(safe-area-inset-bottom,0px))` -> `max(5px,calc(env(safe-area-inset-bottom,0px) - 8px))`. Line 509 (upright menu foot): `bottom:-16px` -> `bottom:calc(-1*max(16px,env(safe-area-inset-bottom,0px)))`, `padding:10px 0 12px` -> `padding:10px 0 calc(12px + env(safe-area-inset-bottom,0px))`. Ship with the `#diffs` and `.go` rules of MO-11, or Hard wraps at 812 px.
Where: 123, 159, 341, 509.
Check: in a test copy replace each env() by numbers: 852x393 with 59 left and right and 21 bottom; 812x375 with 50; 393x852 with 59 top and 34 bottom. On a real iPhone check the cards clear the home bar.
Impact: high on notched iPhones. Effort: S

### MO-11 44 px buttons in the menu, deck, dossier, pause and end screens
Problem (066): deck footer 28 px high with 0 px between Back and Default deck; tabs 24 px high; menu row 34; Meet the knights 23; dossier nav 28; Quit match 34 and 10 px from Sound; relic slots 42 wide. At 667x375 the deck wraps to a second row and pushes the tabs and the card pool under the footer.
Change: in the new phone block:
```css
.deckpg .cf{display:flex;align-items:center;gap:12px;padding:4px 20px 6px}.deckpg .cf .sp1{flex:1}.deckpg .cf button{min-height:44px}
.cx-tabs button{position:relative}.cx-tabs button::after{content:"";position:absolute;inset:-10px -3px}
#dkSlots .slot{width:44px}
#menu .foot button,#menu .sum button,#clsInfo .nav button,#clsInfo .dr .row button,.page.narrow .row button{min-height:44px}
#pQuit{margin-left:24px}
#menu #diffs{flex-wrap:nowrap;gap:6px}#menu .foot button.go{font-size:19px;padding:9px 14px}
```
and in the `(max-width:760px)` block: `#draft #dkDeck{flex-wrap:nowrap}#draft #dkDeck .slot{width:48px;height:58px}`.
Where: CSS end.
Check: TESTED at 844, 812 and 667: menu row on one line, menu does not scroll, listed buttons 44 px high (deck, dossier, pause, end). At 667 the deck is one row and the pool shows above the footer. Tab touch area is 24+20=44 px by the rule, not measured.
Impact: medium. Effort: S

### MO-12 Font server can no longer blank the screen, and fonts work offline
Problem (073, 074, 075): line 7 is a render-blocking Google Fonts link: first paint waits as long as the server does (4.3 s with a 4 s delay, 0.14 to 0.36 s otherwise). sw.js does not store fonts at install and deletes them on update.
Change: delete line 7. Embed Latin subsets as base64 woff2 `@font-face` rules with `font-display:swap`: Rubik Dirt 400 (basic characters, about 209 KB) and Barlow Condensed 500, 600, 700 (about 44 KB); fontTools is already installed here for the subsetting. Put them in a `<style>` directly before `<script>` (606), so the menu HTML paints first. Before line 3877 add `document.fonts&&document.fonts.ready.then(()=>{baked=null;});` so the nest names repaint. Both fonts are free. Stop-gap if time is short: add `media="print" onload="this.media='all'"` to the link (fixes the blank screen only).
Where: line 7, before 606, 3877. Nothing needed in build-app.py.
Check: headless with fonts.googleapis.com and fonts.gstatic.com blocked: title, clock and "your nest" in Rubik Dirt; first paint under 0.5 s; symbols such as × ♥ ⚔ look as before.
Impact: high. Effort: M

### MO-13 Say why a tap did nothing, and let cards be picked early on every phone
Problem (067, 068, 069, 080): drops during 3-2-1 are ignored in silence; an unaffordable card gives its reason only after a wasted field tap; Refresh without food is mute; a drop past the line lands elsewhere without a word. Cards use `disabled`, and browsers differ on touch events for disabled buttons.
Change:
1. Line 839 -> `if(!c||!R||R.over)return false;if(R.count>0){if(team===0&&!p.auto)toast("Wait for Fight!");return false;}` (the card stays picked, so one tap after "Fight!" works).
2. armCard (3530), after `place={i,merge,x:null};`: `` const need=playCost(0,i,merge),lack=need-p.food;if(lack>0)toast(`Needs ${need} food: ready in ${Math.ceil(lack/elixRate(0))} s`);else if(!armCard.told&&... `` (keep the first-time toast in the else, with the text "Tap the field: your knight lands on your side. Tap the card again to send it from the nest."). Coach text (2858): "Now tap the field to drop your knight".
3. hud line 2844: `el.disabled=X;` -> `{const off=String(X);if(el.getAttribute("aria-disabled")!==off)el.setAttribute("aria-disabled",off);}`; line 2843 `rb.disabled=` the same way. CSS lines 287 and 318: `:disabled` -> `[aria-disabled=true]`; lines 410 and 442: `:not(:disabled)` -> `:not([aria-disabled=true])`.
4. rb.onclick (2783): `` {if(drag)return;if(!refreshHand(0)&&NET.role!=="g"){const p=M.pl[0],w=(p.rerollT||0)-R.t;toast(R.count>0?"Wait for Fight!":w>0?`Refresh is ready in ${Math.ceil(w)} s`:`Refresh costs ${KC.reroll} food`);}} ``.
5. In pointerup (MO-01), after a successful knight drop: `if(k&&world(e)[0]>dropEdge(0)+60&&!armCard.line){armCard.line=1;toast("Knights land on your side of the line");}`. The clamp in deployX stays.
Where: 839, 2783, 2843-2844, 2858, 3530, CSS 287, 318, 410, 442.
Check: food 0, tap a card: toast and it arms. Countdown drop: toast, still armed. Cards look the same as today when unaffordable. The bot and Auto raise no toast.
Impact: medium. Effort: M

### MO-14 You can see and feel a touch: pressed cards, armed half, vibration, pick sound
Problem (068, 069): a held card moves 1 px, Refresh not at all; the card sound comes only on lift; Merge and Send 1 look the same once armed; no vibration.
Change:
1. `const buzz=p=>{if(vibOn)try{navigator.vibrate&&navigator.vibrate(p);}catch(e){}};` with `vibOn` stored as "anthold-vibrate" the way anthold-sound is, and a "Vibration on/off" button after sndPause (575), hidden when `!navigator.vibrate` (iPhone).
2. Card onpointerdown: `audioInit();sfx("pick");buzz(8);b.classList.add("down");`. Remove `.down` from all .hc when `drag.moved` turns true and in pointerup and pointercancel. New sfx case: `case"pick":tone(620,.05,{type:"triangle",to:820,vol:.12});break;`. Line 3554: skip the "ui" sound when `b.closest(".hc")&&e.detail>0`.
3. playCard end (team 0, not auto): `buzz(n>1?[15,40,25]:15)`; in the online guest branch (840) `buzz(15)`. nestRally (1080) when team===0: `buzz(60)`. Nothing on ordinary hits.
4. renderHand (2777) and the pointermove toggle: also toggle class `am` when the card is armed and `place.merge`.
5. CSS after 452: `#dock #units .hc.down{transform:translateY(3px) scale(.97);filter:brightness(.92);transition-duration:0s} #dock #units .card.reroll:not([aria-disabled=true]):active{transform:translateY(2px);box-shadow:none;background:var(--blush)} #dock #units .hc.armed.am .cmerge,#dock #units .hc.armed.merge:not(.am) .csend{background:var(--ember);color:var(--bone)} #dock #units .hc.armed.am .csend,#dock #units .hc.armed.merge:not(.am) .cmerge{opacity:.4} #dock #units .hc.armed.am .cmerge :is(small,.cbonus){color:var(--bone)}`.
Where: 575, 838-851, 1080, 2777-2778, 3533-3539, 3554, sfx switch from 3755, CSS.
Check: touch run: pick sound on touch-down; armed screenshots differ for Merge and Send 1; count navigator.vibrate calls with a stub, none on Auto.
Impact: medium. Effort: M

### MO-15 Browser gestures stop interfering
Problem (079): long-pressing a card picture can open the phone's image menu and cancel the drag (expected on Android, not reproducible headless); iPhone ignores user-scalable=no and can zoom the HUD; the room code box inherits user-select none; the pull-to-refresh guard is on body only.
Change: beside 3542: `addEventListener("contextmenu",e=>{if(e.target.tagName!=="INPUT")e.preventDefault();});addEventListener("dragstart",e=>e.preventDefault());`. CSS: `html{overscroll-behavior:none} body{touch-action:pan-x pan-y} #hud,#hud *{touch-action:none} input{-webkit-user-select:text;user-select:text}`.
Trade-off: menus can no longer be pinch-zoomed; the phone's accessibility zoom still works.
Where: 3542, CSS after line 14.
Check: dispatch contextmenu on a card img: defaultPrevented true, on #netCode false; deck, dossier and pause pages still scroll by touch; hold a card 1 s on an Android phone.
Impact: medium. Effort: S

### MO-16 Match start: one bake, visible response
Problem (069, 075, 076): Start shows nothing while the field is built, and the field is baked twice because the dock settles after the first bake.
Change: last line of startRound: `hud();resize();`. Start button (2879): `$("startMatch").onclick=()=>{const b=$("startMatch");b.textContent="Marching...";b.disabled=true;goLandscape();requestAnimationFrame(()=>requestAnimationFrame(quickStart));};` (goLandscape must run inside the tap). In menu() set the text back to "Start the match" on the same line.
Where: 926, 2879.
Check: TESTED with hud();resize(): one bake at match start. Label shows before the freeze at 4x CPU slowdown; Quit then menu restores it.
Impact: medium. Effort: S

### MO-17 Memory stays flat from match to match
Problem (076): live canvases grow 124, 179, 221, 295 MB over four matches; old field layers and hit-flash twins linger. A killed page loses the match.
Change:
1. startRound, before `R={`: `const keep=new Set(M.pl.map(p=>p.cls));for(const o of[AN_FR,SIDE_BENT,spriteCache])for(const k in o){const s=SP[k.split("|")[0]];if(s&&!keep.has(s.cls))delete o[k];}`.
2. `function dropBake(){if(baked)for(const c of[baked.back,baked.ground,baked.front,...baked.nests])if(c)c.width=0;baked=null;}` Use it in startRound for `baked=null` (925), in menu(), when document.hidden (3739), and in draw (2493): `if(!baked||baked.key!==key){dropBake();baked={...bake(),key};}`.
3. flashSprite (1571) gets an optional target canvas: when `o` is given, reset transform and composite mode, clearRect, draw s, source-in fill BONE, set the mode back to source-over, return o, store nothing. Line 2550: pass `poolSprite(u.sp,250,178)` only when pspr came from fightSprite (same size); otherwise call as before. Leave 2504.
Where: 912-925, 1571, 2493, 2550, menu 2867, 3739.
Check: four matches with different colonies: canvas memory stays near the first match. Hit flash looks the same for knights, bugs and maggots. Hide the page, come back: the field redraws.
Impact: medium. Effort: M

### MO-18 Online on phones: sound and quit within reach, short absences forgiven
Problem (078, 081): phones hide #sndBtn (166, 500) and pause() refuses online, so an online phone player can neither mute nor quit. About 8 s away from the host's phone ends the match; netTick tests the 9 s limit before refreshing NET.seen (3646-3647).
Change: pause() (3551): online -> `$("pause").querySelector("h1").textContent="The match goes on";show("pause");return;` with state left at "play" (offline sets the title to "Paused"). resume then only hides the panel (again() already skips online). Swap lines 3646 and 3647. In visibilitychange, visible branch (3740): `NET.seen=performance.now();if(NET.gT)NET.gT=performance.now();`.
Where: 3551, 3646-3647, 3740.
Check: stub M.online=1: Pause opens the panel, R.t keeps moving, Sound works, Resume closes. Two-tab online test for the timeouts.
Impact: medium for online players (online is hidden in the installed app). Effort: S

### MO-19 Interruptions: screen kept awake, sound returns, calls pause
Problem (078, 081): no wake lock, so watching with Auto can lock the phone mid-round; an iPhone audio interruption on a visible page does not pause; sound unlock relies on pointerdown.
Change: `let wake=null;const awake=on=>{try{if(on)navigator.wakeLock?.request("screen").then(w=>{wake?.release().catch(()=>{});wake=w;}).catch(()=>{});else{wake?.release().catch(()=>{});wake=null;}}catch(e){}};` Call awake(true) in startRound (not preview), in resume, and on becoming visible while state is "play"; awake(false) in offline pause, endRound and menu. audioInit (3728), after creation: `AC.onstatechange=()=>{if(AC.state==="interrupted"&&!document.hidden&&M&&!M.online)pause();};`. Line 3737: add `pointerup` and `touchend` listeners calling audioInit. In visibilitychange before AC.suspend(): `MUS.gain.setValueAtTime(0,AC.currentTime);musMode="off";`. Do not pause on window blur (see Dropped).
Where: 912, 1526, 2867, 3551, 3556, 3728, 3737-3741.
Check: stub navigator.wakeLock and count requests and releases. On an iPhone take a call, return, Resume, sound is back.
Impact: medium. Effort: S

### MO-20 Louder, clearer sound on a phone speaker
Problem (081): battles average -30 to -35 dB with no limiter; nest hits lose 20 dB on a small speaker; specials sound like any heavy blow and can be dropped by the 35 ms gap.
Change:
1. audioInit (3729), instead of `OUT.connect(AC.destination)`: `const LIM=AC.createDynamicsCompressor();LIM.threshold.value=-14;LIM.knee.value=6;LIM.ratio.value=12;LIM.attack.value=.003;LIM.release.value=.15;OUT.connect(LIM);LIM.connect(AC.destination);`. Gain `.75` -> `1.8` in audioInit and setSound (3743); 1.8 is the knob to tune by ear.
2. case "nest" (3773): keep both sounds, add `if(!o.ot){tone(o.x<WW/2?440:620,.14,{type:"square",to:300,vol:.3,pan,cut:2600});hiss(.09,{f:1500,q:1.2,vol:.3,pan});}`; hurtBase (1076) passes `ot:kind==="ot"`, so crumbling nests do not rattle.
3. cosmetics (1498) plays specials first: `for(const k of R.hits)if(k.life===14&&k.sp)sfx("hit",k);for(const k of R.hits)if(k.life===14&&!k.sp)sfx("hit",k);`. In sfx before the gap check: `const gk=name==="hit"&&o.sp?"sp":name;`, use gk for the gap table and sfxLast, with `hit:.07,sp:.15`; in case "hit" add `if(o.sp)tone(760,.18,{type:"triangle",to:380,vol:.3,pan});`.
Sound only; no combat numbers.
Where: 1076, 1498, 3729, 3743, sfx 3755-3773.
Check: spy on tone(): the special tone plays among 10+ units; on a real phone at half volume, no crackle.
Impact: medium. Effort: S

### MO-21 Battle tune varies, and music has its own switch
Problem (081): the march repeats every 9.6 s, 25 times a round; one switch mutes both music and effects.
Change: music(), line 3830 -> `const pass=(mStep/48|0)%4;if(n){if(pass===1)recorder(mtof(n+12),step*1.6,at,.045);else if(pass!==2||ot)fiddle(mtof(n),step*1.6,at,.05);if(ot||pass===3)tone(mtof(n-5),step*1.6,{type:"square",vol:.022,cut:1300,at,dest:MUS});}` (pass 2 is drums, bass and drone only). Switch: `musOn` stored as "anthold-music"; line 3812 `!soundOn||!musOn||state==="pause"?"off"`; one button "Music on/off" after sndPause (575). Not in the menu row: it is full at 667 px.
Where: 575, 3552, 3812, 3830.
Check: 40 s of battle gives four different passes with no gap; music off leaves hits, countdown and warnings.
Impact: medium. Effort: S

### MO-22 No stutter as knights first march, lighter pictures, a fallback for slow phones
Problem (077): sideBend builds 13 pictures per species during the fight (15 to 56 ms each at 4x slowdown); knights are posed on 1000x712 canvases but shown at about 629x448; below 15 fps the game clock runs slow and nothing adapts.
Change, in this order; stop when a real phone holds 50 fps with 10 knights:
1. In frame(), after the draw try block, while `state==="play"&&R.count>0`: for species in your hand, then both decks, find the first i in 0..12 with `WALK_SIDE[id]&&ready(SIDE_IMG[id])&&!(SIDE_BENT[id]&&SIDE_BENT[id].c[i])` and call `sideBend(id,SIDE_IMG[id],WALK_SIDE[id],-1+i/6)`, once per frame.
2. poolSprite (2098): `z=Math.min(1,Math.ceil(scale*.52*20)/20)` (scale inside draw includes dpr), pool key `W*Q+"|"+z`, canvas size, c.k and c.q times z, `c.z=z`. poseBig (2049): `Z=c.z||1`; Y0's pad times Z; the posing setTransform calls at 2052, 2075 and 2091 scale by Z and place at Q*Z. Do not trim the canvas sides: specials need them.
3. Line 3715: `let QCAP=+localStorage.getItem("anthold-q")||2;` (in try) and `DPR=()=>Math.min(QCAP,devicePixelRatio||1)`. In frame during play average the frame gaps (skip gaps over 250 ms); above 28 ms for 3 s: `QCAP=1.5`, store it, `resize()`, once. Never raise it mid-round.
Where: 2012, 2049-2098, 3715, 3858-3872.
Check: headless filmstrips of walk, attack, special and death for 3 species before and after step 2: same size, feet on the same row, no clipping. Step 1: no new sideBend pictures after "Fight!" for hand species.
Impact: medium. Effort: L (step 1 alone S)

### MO-23 Installed app: icon, update flow, manifest
Problem (073, 074): the icon is a realistic six-legged ant on a mound, not an ANTHOLD knight, and round masks cut its antenna and feet; a new build is only used at the next launch with no sign; addAll can store the browser's old copy; every rebuild forces a 5.4 MB download; cleanup deletes other projects' caches on the same address.
Change:
1. Icons: with PIL crop the ant knight's helmet and shoulders from knights/final/ants-knight.jpg onto flat #ebe2c0: icon-180, 192, 512, plus icon-maskable-512 (subject inside the centre 410 px circle, flat colour to every edge). Manifest: 512 gets `"purpose":"any"`, the new file `"purpose":"maskable"`; add it to the addAll list. No image generator.
2. sw.js template: `c.addAll([...].map(u=>new Request(u,{cache:"no-cache"})))`; cleanup filter `k.startsWith("anthold-")&&k!==C`; cache name from `hashlib.sha1(...).hexdigest()[:10]` over index.html, manifest and icon bytes instead of int(time.time()). Double the braces inside the f-string.
3. Tail script: `const had=!!navigator.serviceWorker.controller`; on controllerchange, if had, append a button "Update ready" (location.reload()) to `#menu .foot`; on visibilitychange to visible with `state==="menu"` call reg.update(). Never reload by itself.
4. Manifest: add `"id":"./"`, `"lang":"en"`, `"categories":["games"]` and a one-sentence description. Skip screenshots.
Where: build-app.py, app/icon-*.png.
Check: build twice without a change: same cache name. Serve app/ locally, load, change the game, rebuild, reopen the menu: the button appears and loads the new build; it works offline. Look at the maskable icon in a circle at 48 px.
Impact: medium. Effort: M

### MO-24 Hand order and gap to Auto
Problem (080): the untappable Next card sits between card 3 and the right thumb; Auto is 8 px from Refresh, and one slip hands the army to the computer and is remembered.
Change: in the new phone block: `#dock #units .card.next{order:-1} #dock #autoBtn,#dock .acts{margin-left:8px}`. No confirm step on Auto.
Where: CSS end.
Check: 844x390 and 667x375: Next left of card 1, nothing clipped (not run).
Impact: low. Effort: S

### MO-25 Hold a card to read it
Problem (079): the card's description is only in a tooltip that touch players never see; holding a card picks it, or sends it if already picked.
Change: in pointerup (MO-01), first thing inside the tap branch: `if(e.pointerType==="touch"&&!d.moved&&performance.now()-d.t>500){toast($("h_"+d.i).title);return;}`. Needs MO-15.
Where: 3536.
Check: a 600 ms hold shows the text and leaves food and pick unchanged; a 200 ms tap arms.
Impact: low. Effort: S

## Decisions where auditors disagreed
- Upright phone: freeze in frame() (071, 072), not pause() from resize() (078).
- Manifest orientation: "landscape" (072, 073), not "any" (071): matches play in landscape only.
- Icon cache keyed by sprite canvas (067, 069), not by species id (076): an id key would keep a stand-in picture made before the art loaded.
- Fonts embedded in versus.html (075), not separate files in app/ (074): it also fixes the one-file version.
- Dock: all cards 86 px, found by test, instead of fixing every card at today's 100 px merge height: keeps 14 px more field.

## Corrected claims
- 077 "low smoothing when scale>1": 667 px phones at dpr 2 have scale 0.996 and would miss it, so the limit is .9.
- 066 relic tab areas with inset -5px sideways overlap, as the tabs are 5-6 px apart; -10px -3px is enough for 44 px.
- 078 line numbers: resume is 3556 (not 3552); 077 step limit and update loop are in frame() from 3858.
- 073 offered sigils/ants-sigil.png as an icon source: use the approved sheet in knights/final instead, the only design reference.

## Dropped
Breaks a hard rule: none of the findings does so outright. Close to one:
- 075 part 2, download progress by moving art into several script tags: near "no splitting the file"; MO-08 gives most of the value.
Dropped for other reasons:
- 070 nest behind the camera: the fix shrinks all knights 8% on notched phones for a cosmetic gain.
- 070 and 073 iPhone status text contrast when upright: calculated, never seen on a device, and the two proposed fixes conflict.
- 078 window blur pause: would pause an embedded game on any tap outside it; hidden pages already pause.
- 078 "Restart interrupted match" after a reload: a restart is already a few taps; MO-09 and MO-17 remove the main causes.
- 078 "opponent stepped away" protocol: online is hidden in the app; MO-18 does the cheap part.
- 080 second tap to switch Auto on, and Auto below Pause: adds friction, and puts Auto nearer the thumb corner.
- 080 left-handed layout: one more layout to maintain at every size; revisit if a player asks.
- 067 and 068 "let go / tap here to cancel" labels: low value once MO-01 makes the whole dock cancel.
- 069 sound when turning sound on: cosmetic; the menu music starting already confirms it.
- 081 "Phone on silent?" line and audioSession type: unverified on a device, clutters the pause card.

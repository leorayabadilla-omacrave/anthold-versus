# Audit 038: things floating over the field (toasts, coach tips, army pill, disaster banner, nest labels, countdown)

## What I looked at
- Images: battle-start, battle-merge-hand, battle-crowd-133s, battle-overtime.
- code.html: CSS 120, 171-178, 319, 369-372, 461, 483-490; disaster events 1420-1421; disIntro 2569; countdown 2733-2738; toast 2763; hud 2841; coach 2853; first-tap hint 3530.
- Two step files at 844x390, 667x375 and 1366x768, measuring every overlay. I forced units, tips, banners and toasts, so those shots are staged; positions are the game's own. The fixes for problems 1 and 2 were tried as a CSS override. Pictures are in KIT\tmp\a038 (844x390-b.png, 844x390-sheet.png, 667x375-sheet.png).

## Problems, worst first
1. **[high] The disaster banner covers the score bar and its own warning.**
   - Sees: a full-width tilted stripe hides the enemy name and most of the enemy health bar for 1.6 s.
   - Evidence: the stripe is 61 px tall, but the 5 degree tilt makes it span y -2 to 133 on 844x390 (score bar 4-39, toast 48-78). On 1366x768 it spans 9-203 and corners of the buried toast stick out. The "strikes in 1 second!" toast lasts 2.6 s, so it is still up when the banner lands.
   - Fix: replace the full-width stripe on line 319 with a centred plaque: `#disBanner{top:calc(52px + env(safe-area-inset-top,0px))!important;left:50%;right:auto;transform:translateX(-50%) skewY(-2deg)}`, `#disBanner>div{padding:3px 22px 5px!important}`, `#disBanner b{font-size:26px!important}`. Add `top:74px!important` for min-height 521px. In disIntro() add `$("toast").hidden=true`. Tried at top 46 px on 844x390: the plaque is 206 px wide, y 42-97, and the health bars stay visible.

2. **[high] In the first match, coach tips sit on the fighters' legs.**
   - Sees: a yellow box in the middle of the lane, over feet and ground attacks. While placing, it also covers the landing ring.
   - Evidence: tip y 218-255, feet line y 245 (844x390). On 667x375 the merge tip is 387 px wide (58% of the screen). Steps 2, 3 and 4 stay 7 s, 7 s and 9-30 s, so 23-44 s of a new player's first fight. Cause: line 488 lifts the phone tip 40 px above the dock.
   - Fix: line 488 `bottom:calc(var(--dockH,120px) + 5px);font-size:15px;padding:5px 12px`. Tried: the tip settles at about y 258-290, below the feet and between the nest labels. Shorten the merge tip (line 2858) to "Two alike? Merge them into one stronger knight" so it clears the army pill (ends x 168) on 667 px.

3. **[medium] "GET READY" is hard to read and is said twice.**
   - Sees: dark words lost on the bridge (battle-start.png), and a yellow "Get ready…" box right below them in a first match.
   - Evidence: line 2738 fills it in dark ink with no outline, at about 19 px on an 844 phone. The coach box starts at y 226 there, and at y 211 on 667x375, almost touching the words.
   - Fix: before the ink fillText calls for the number and "GET READY", add `ctx.lineJoin="round";ctx.lineWidth=8;ctx.strokeStyle=BONE;ctx.strokeText(...)` with the same text and position. In coach(), change `R.count>0?"Get ready…"` to `R.count>0?""`; the box then hides itself.

4. **[medium] One toast slot, one fixed time: long hints vanish and warnings can be wiped.**
   - Sees: the 18-word drop hint is gone in 2.6 s. A merge message can replace "Their Earthquake strikes in 1 second!" in the same black box.
   - Evidence: toast() on line 2763 always uses 2600 ms and always overwrites. Reading 18 words takes about 4.5 s at 240 words a minute.
   - Fix: time `Math.max(2600,t.length*55)`. Add a second argument for warnings: `if(!urgent&&performance.now()<toast.until)return;`, set `toast.until=performance.now()+1000` when urgent, and pass true from line 1420. Give urgent toasts an ember background.

5. **[low] The army pill's count is tiny.**
   - Evidence: "11 of 12 slots" is 10 px (line 462) on 844x390, beside a 12 px title.
   - Fix: line 462 `#ordF{font-size:12px!important}`. The pill hides the "your nest" label (label centre y 289, pill y 271-294), but covers it fully and cleanly. Leave that.

## Working well
- Plain toasts sit at y 48-78, in empty sky: the tallest crowds I measured started near y 138-144. Do not move them.
- The army pill appears only within 2 slots of the cap and stays off the lane.
- Nest labels sit under the nests, below the fighters' feet, and follow the dock when merge cards make it taller.

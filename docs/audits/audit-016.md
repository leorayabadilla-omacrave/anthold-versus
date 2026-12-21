# Audit 016: Merged knights and veterans (stars, chevrons, scale)

## What I looked at
- Code: 838-848 (playCard, merge), 1084-1097 (veterans), 2527-2556 (knight drawing, badges), 3630-3685 (online snapshot), 580 (help text).
- Images: battle-merge-hand.png, battle-crowd-133s.png.
- Own runs at 844x390: line-ups of plain / 2-star / 3-star / veteran / 2-star veteran / 3-star veteran for stag, worker, monarch; a row of merged bees; four auto-played rounds counted by script. World-to-screen scale was 0.63.
- The four rounds (bot against bot) had 3 to 8 merged knights and 3 to 23 veterans each. Veterans lived 16 to 61 s after promotion on average, so these marks are on screen often.

## Problems, worst first

1. **[high] Every knight is painted over the marks, even its own.** All knight pictures are queued by sprite2() (2254) and painted by flush() (2255) after draw() has finished, so bars, stars and chevrons always end up underneath. In the line-up the worker's own antenna covers its chevrons; in battle-crowd-133s.png a star is crossed by antennae in the melee.
   Fix: in draw(), replace the vet and star lines (2554-2555) with a push of `{u,ty}` to an array (emptied at the start of draw()), and draw all marks from it at the top of drawOver() (2689), which already runs after flush().

2. **[high] Stars and chevrons are printed on top of each other.** A merged knight that becomes a veteran shows a muddle: the top chevron covers the middle star of three, or the gap between two. Both use nearly the same height (2554: `ty-17/-10`; 2555: `ty-18/-10`). Clear in all three line-ups, hurt or not. One of the 44 veterans in my four rounds was also merged, but it was on screen for 76% of that round.
   Fix: draw one row, chevrons left and stars right. With both present, shift the chevrons to `u.x-6.5*u.star-6` and the stars to `u.x+7`. On a veteran without stars nothing moves.

3. **[high] The marks are too small and too pale for a phone.** The 13 px star font shows at 8.2 px; the chevrons are 7.6 px wide with a 0.9 px outline. Gold #e2b33c on the desert sky measures only 1.3:1 to 1.7:1, so only the thin outline carries the shape.
   Fix: size by screen, not by world: `const k=DPR()/scale` where the marks are drawn (scale already includes DPR there), star font `12*k` px, chevron half-width `6*k`. Put an ink pill (#17110e, 3*k padding, rounded) behind the row: gold on ink is 9.6:1. This enlarges only the badge, not the knight.

4. **[high] Online, the guest never sees who is merged.** The guest sees no stars and no size increase on any merged knight, his own or the enemy's. netSnap() (3633) packs `u.vet` but not `u.star`, and netApply() (3685) reads only `vet`. Found by reading the code, not by an online run.
   Fix: in netSnap send `enc((u.hop>0?u.hop:0)+(u.vet?32:0),1)` unchanged and append one new character per knight at the end of the record: `+enc(u.star||1,1)`. In netApply read it with `u.star=dec(s,i+13,1)` and change the record length from 13 to 14 (`i+14<=s.length;i+=14`), and the 975 chunk limit to 966 (69 x 14, about 207 knights instead of 225). Both players must be on the same version.

5. **[medium] Size tells the wrong story.** A veteran (+15% health and damage) is drawn 1.18x, larger than a 2-star knight (+60% health and damage) at 1.15x. In the line-ups the two are the same height, though the merged one is far stronger.
   Fix: `VET.scale` 1.18 to 1.08 (1084). It is used only for drawing (1550, 2529, 2543), so combat does not change. Correct the comment there too: it says +30%.
   At the same time the coloured foot ring (2546 area, `rx=31*...`) ignores merge and veteran size, so a 3-star veteran, 1.53x tall, stands on a normal ring. Multiply `rx` and `ry` by the same factor as `sz`, and for `u.star>1` stroke a second ring in #e2b33c outside it.

6. **[medium] The moment of becoming stronger is easy to miss.** Promotion is a short flash, a sound and 10 gold dots lasting 26 ticks (0.43 s); promote() still keeps a 6-second message timer (1088) but shows no message. A merged knight arrives with the same dust and sound as a plain one; only the player's own merge gets a toast, the enemy's gets nothing.
   Fix: in playCard, when `n>1`, push the 10 gold `g:1` puffs from promote() around each new knight, for both teams. In promote(), inside the existing 6-second check, call `toast(u.sp.name+" is now a veteran: +15% health and damage")` for team 0.

7. **[low] Nothing explains chevrons, and stars at the top can be cut.** The help text (580) explains merging but never mentions stars, veterans or chevrons. In my bee run the 3-star bumblebee's stars were clipped by the score bar.
   Fix: add to line 580: "Stars show how many were merged. Gold chevrons mark a veteran: a knight with 3 kills (2 for ants and bees), +15% health and damage." Clamp the badge height: `sy=Math.max(sy,(VIEW.top*DPR()-oy)/scale+14*k)`.

## Working well
- Size steps for 1, 2 and 3 copies are easy to tell apart when the same knight stands side by side, and the art stays sharp.
- Star count equals copies merged, and gold is the merge colour on both the card and the field.
- The merge button on the card shows the price, health, damage and bonus before you commit.

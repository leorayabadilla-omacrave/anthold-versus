# Audit 055: The end screen: result clarity, stats, emotional payoff, next action

## What I looked at
- Images: end-victory, end-lose, end-win. Code (code.html): 123-159 and 319 (CSS), 563-570 (HTML), 1074-1079, 1495-1541 (update, endRound), 2762, 2832 (show, hud), 3636-3712 (online), 3857-3875 (frame).
- Two headless runs at 844x390 touch: normal win, crumble win, draw, Rematch, Menu, the first 1.1 s after a nest falls, and the online guest's card (simulated: guest never fills `R.made`, so I emptied it and called `endRound`; not a real two-phone match).

## Problems, worst first

1. **[high] The online guest gets wrong, negative stats.** The player who joins by code sees "Knights hatched 0 / 0" and "Knights lost -2 / -11".
   - Evidence: `R.made` is only raised in `spawn` (1022); the guest runs `netGuestStep`, never `spawn`, and `netSnap` (3640) does not send it. My simulated guest card printed exactly those numbers.
   - Fix: add `md:R.made` to the object in `netSnap`; near the top of `netApply` add `if(Array.isArray(g.md))L.made=[g.md[1],g.md[0]];`. In `endRound` wrap both lost values in `Math.max(0,...)`.

2. **[high] The winning blow has no payoff: the field freezes.** For 1.2 s the rubble stays pale and jitters, dust hangs still, then a card covers it. The health strip does not drop to 0.
   - Evidence: `endRound` sets `state="rend"`; `frame` (3862) only steps effects in `play`, and `hud` (2834) returns early. Measured: nest `flash` was 7 at the blow, 7 at +0.5 s and 7 at +1.1 s; puffs stuck at life 20 and 50. No collapse effect is spawned. A shake still running at the end would also never stop.
   - Fix: in `frame`, when `state==="rend"`, use the same `acc` loop to run `cosmetics()`, and lower each `b.flash` and `R.shakeT` by 1. In `endRound`, if `w>=0`, push 24 `R.puffs` and 3 staggered `R.waves` at `R.bases[1-w].x`, set `R.shakeT=24`. Let `hud` run in `rend`. Raise the card delay from 1200 to 1800 ms. Effects only, no combat numbers.

3. **[high] Victory and defeat look the same.** Same cream card, same black-and-red title, same red triangle, same big red button. You must read the sentence to know. The enemy's colour (red) is on your win.
   - Evidence: compare end-victory with end-lose. `endRound` changes text only; no win or lose class exists. The win title also wraps to two 40 px lines (80 px of a 349 px card).
   - Fix: in `endRound` set `$("rend").dataset.res=w<0?"draw":w===0?"win":"lose"`. Titles "Victory!", "Defeat", "A draw". Show the winner's crest with `sigilSVG(M.pl[w].cls,64)` top right and hide the triangle (`#rend .page::before{display:none}`). CSS: win gets an 8 px top border and title shadow in team blue #2f78d6; lose keeps red with a #e4d9b8 page.

4. **[medium] Rematch lands under a tapping thumb.** A player still tapping cards when the nest falls can start a new match and never see the result.
   - Evidence: Rematch sits at x 142-338, y 297-349. The first hand card is at about x 117-285, y 307-385. The card pops in with no guard, and Rematch starts at once.
   - Fix: in the `endRound` timeout after `show("rend")`, set `$("rend").inert=true` and clear it after 600 ms. Right-align `#rend .row` as well (`justify-content:flex-end`).

5. **[medium] Online, the end screen is a dead end and can vanish.** The only button is Menu, which leaves the room, so friends must swap a new code each game. If the host leaves first, the guest is thrown to the menu while reading the result.
   - Evidence: `rAgain.hidden=!!M.online` (1539); `menu` calls `netLeave`; `netTick` calls `netLost` after 9 s without the peer, and its guest branch (3709) calls `menu()` in any state.
   - Fix: first line of `netLost`: `if(state==="rend"){toast("Your opponent left.");$("rAgain").hidden=true;netLeave();return;}`. Online, show Rematch and run `M.round++;draftScreen()`; the ready check already matches on `M.round`. Test it on two devices.

6. **[medium] The card says "You broke the nest" when time did.** After 4:00 both nests crumble by themselves, yet the text and "Nest damage dealt" credit the players.
   - Evidence: a run ending at 4:10 by crumbling alone read "You broke the Flies' nest". `dmg` is max minus current health, so it includes `hurtBase(...,"ot")` and hides healed damage.
   - Fix: in `hurtBase`, after `a` is set: `if(kind!=="ot")b.taken=(b.taken||0)+Math.min(a,b.hp)`. In `endRound` use `R.bases[1-t].taken||0`. For the guest, send `taken` in the `netSnap` base array and read it in `netApply`. When `R.t>KC.round` (works for the guest too): win "Time ran out. Your nest stood longest."; lose "Time ran out. The enemy nest stood longer."

7. **[medium] Nothing to be proud of and no next step.** Three army totals, no knight named, no difficulty shown, no win remembered. A win on Easy offers only the same match again.
   - Evidence: stats rows at 1534-1536. Each knight already counts `kills` (1097), but it is never shown. After a match, localStorage held no result. Menu is 67x34 px, under the 44 px touch size.
   - Fix: in `die`, beside `killer.kills++`, keep `R.best[killer.team]={id:killer.sp.id,n:killer.kills}` when higher (start it as `[null,null]` in `startRound`). Add the row "Best knight: name, kills" (skip it for an online guest). Append the level name to `rTag`. After a win on Easy or Normal, add a button "Try Normal" or "Try Hard" that sets `M.diff` and `pickDiff`, then runs the Rematch handler. `#rend .row button{min-height:44px}`.

## Working well
- Rematch is one tap, and keeps your colony, deck, relics, enemy colony and difficulty. The arena changes.
- The card fits 844x390 with no scrolling; the table is short and the numbers line up.
- Win and lose have different sounds, and the battle music stops for the calm tune.

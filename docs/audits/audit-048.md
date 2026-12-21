# Audit 048: Next card and Refresh (clarity, cost, cooldown, value)

## What I looked at
- code.html lines 48, 315-318, 335-370, 437-439 (styles), 583 (pause rules), 786 (numbers), 812-818 (shuffle, deal, refresh), 1435-1452 (bot), 2766-2783 (hand), 2827 (hud), 2853-2860 (coach), 3548 (key R), 3771 (sound).
- Shots battle-10s, battle-merge-hand.
- Two test files run headless with touch: every Refresh state at 844x390 and 667x375, 20,000 shuffles of each colony's default deck, and 6 full hard rounds with Auto on both sides. Then a trial of the new Next and cooldown labels.

## Problems, worst first

1. **[high] One tap on Refresh throws away a ready merge, with no warning or undo.** With Stag, Stag, Ladybug in hand, one tap gave Dung, Ladybug, Dung. `refreshHand` (815-818) always swaps all 3 cards. About 21% of opening hands hold a pair with a default deck (10% ants, 33% bees), and Refresh looks the same as ever.
   Fix: in a small `askRefresh()` used by `rb.onclick` (2783) and key R (3548): if `M.pl[0].hand.some((c,i)=>mergeN(M.pl[0].hand,i)>1)` and `performance.now()-(askRefresh.t||-9999)>2000`, store the time, call `toast("This swaps your pair away. Tap Refresh again to do it.")` and return. Otherwise clear the time and call `refreshHand(0)`. First return early if the button is disabled. Leave `refreshHand` itself alone (online play uses it).

2. **[high] Next is a picture you cannot read or plan with.** The knight is drawn about 20 px tall in a 78 px high box, under an 8 px "NEXT". The whole card is faded to 80%. There is no cost and no role. The name is only in a `title`, which touch never shows. Next matters most for saving food, and cost is exactly what is missing.
   Fix: in `renderHand` (2781) make the label `Next ▲ 5`: `SP[p.next]?ROLE_GLYPH[roleOf(SP[p.next])]:""` plus `cardCost(0,p.next)`. CSS: `#dock #units .card.next{opacity:1;padding:3px;border-style:dashed;box-shadow:none}`; label 11px, letter-spacing 0, nowrap; `.card.next img{object-fit:cover}`. Tried: the label is 41 px wide in the 54 px card at both phone sizes, and the knight is visibly larger. The dashed, flat look also says "not a button".

3. **[medium] When Refresh is off, it does not say why or for how long.** Under 1 food it only fades to 60%. On cooldown it fades the same way with a faint 16% ink sweep, still reading "1 food" (8 px, about 2.5:1 contrast by calculation). Knight cards show "6s" until affordable; Refresh shows no number.
   Fix: in `hud` (2827), while `left>0` use `setT` to put `Math.ceil(left)` in `rb.querySelector("b")` and "Wait" in the `small`; otherwise "↻" and "1 food". When food is short, set the small text to "Need 1". CSS: small text 11px in `var(--ink)`; replace `.reroll:disabled{opacity:.6}` with `opacity:1;color:var(--muted)`. "3 / Wait" was tried and fits the 44 px button.

4. **[medium] Nobody is told what the ↻ button does.** The phone button shows only "↻" and "1 food", never the word Refresh. The explanation is in a tooltip and the pause rules (583). The coach (2853-2860) never mentions it. "1 food" can be read as gaining food.
   Fix: label it "Swap 3" over "1 food" on phones (small line, 11px), or keep the icon and show a one-time tip after the coach ends: the first time food is 1 or more and all 3 cards have been unaffordable for 3 s, `toast("Nothing you can play? ↻ swaps all 3 cards for 1 food.")`. Store the flag in localStorage. Also set `aria-label="Refresh: swap all 3 cards for 1 food"`.

5. **[medium] Auto and the bot can never use Refresh.** In 6 full rounds they played 304 cards and refreshed 0 times. The only call (1446) needs a hand with no knights, but a deck holds at most 2 disasters and a hand is 3 cards, so it cannot happen (0 in 20,000 shuffles for every colony).
   Fix: remove the dead condition, or give it a use: just before the final `else if(full)` (end of `botThink`), when `full`, no hand card passes `can(i)` and `armyLoad(team)<KC.cap-1`, call `refreshHand(team)`. The second choice touches combat: it needs a balance retest.

6. **[low] Refresh looks live during the countdown but does nothing.** At `R.count=2` with 6 food the button was enabled; clicking it changed nothing and showed no message. `refreshHand` (816) refuses, but `hud` ignores the countdown.
   Fix: line 2827, `rb.disabled=R.count>0||left>0||p.food<KC.reroll`.

7. **[low] A refresh sounds like hatching a knight, and can seem half done.** It plays the same "hatch" sound as playing a card (818, 846). Only slots whose card changed get the deal-in motion (2772), and about 20% of refreshes (10% ants, 28% bees) put the same knight back in a slot, so that card sits still.
   Fix: play `sfx("ui")` or a short card flick for team 0 in place of "hatch", and set `renderHand.prev=[]` just before `renderHand()` in `refreshHand` so all three cards deal in.

## Working well
- The price is fair: 1 food is 1.7 s of normal income (0.6 a second), and the 6 s wait stops spam. Keep `reroll:1` and `rerollCd:6`.
- The order is honest: Next is always the first card dealt, and no default deck but bees ever got the same three cards back (bees 1.4%).
- Refresh is a fair tap target at 44x78 px, 8 px clear of Pause, and key R works on desktop.

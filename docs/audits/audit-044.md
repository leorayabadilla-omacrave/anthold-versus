# Audit 044: The food gauge (current food, rate, full state, spend feedback, corner of the eye)

## What I looked at
- Images: battle-start, battle-30s.
- code.html: CSS 43-45, 268-298, 397-460; `playCard` 838-848, `refreshHand` 815-818, `elixRate` 827, `mods` 880-900, overtime 1522, `hud` 2832-2846, input 3527-3549, `sfx` 3755+.
- Two headless runs at 844x390 (Bees v Flies): food forced to 0.2, 3.98, 9.98, 10, after a spend, overtime, and taps on cards I could not afford. The second run also tried the CSS below and it rendered cleanly.

Overall: the gauge is large (96x83 px), in a steady place, and correct. Its weakness is that nothing about it is loud enough to notice while watching the lane.

## Problems, worst first

1. **[high] The fill level is almost invisible unless you look straight at it.**
   Evidence: line 455 fills with ember at 22% opacity: about #edc7ad on #f6eed3, contrast only 1.35:1. There are no unit marks, though the comment on line 268 describes 10 segments (the bar is hidden on lines 413 and 456).
   Fix: in the phone rule (455) and desktop rule (413) use ember at .5, and put 10 lines over it: `repeating-linear-gradient(to top,transparent 0 calc(10% - 1px),rgba(23,17,14,.22) calc(10% - 1px) 10%)`. Do it together with problem 4, because muted text on a stronger fill gets harder to read.

2. **[high] Full food is a whisper, so players waste income.**
   Evidence: at 10 only the digits turn dark red (2.2:1 against the normal ink digits) and a 9 px "· full" appears (lines 429-430). The panel fill at 9.98 and 10 looks the same. No animation. Every second at full loses 0.6 food, 1.2 in overtime.
   Fix: `#dock .food.max{background:var(--ember-d)}` and bone colour for its b, small and their ::after (about 7:1). Place it after line 460, with the same `#dock .food.max` selector so it beats the fill rule. Optional: one 300 ms pulse when .max is added, off for reduced motion.

3. **[high] Spending gives no feedback on the gauge.**
   Evidence: played a 2-food card at 10: the number went 10 to 8 in one frame, and the panel had 0 running animations. On phones the fill has no transition. `playCard` (846) only plays the "hatch" sound; refresh spends 1 food just as quietly.
   Fix: in `hud()` (2840) remember the last food value and round. If the round is the same and food fell by .9 or more, append a `<i class="spent">-N</i>` to the gauge that rises 18 px and fades in 500 ms, then remove it on animationend. This one place covers cards, merges, refresh and online guests. Under reduced motion, show it still for 500 ms.

4. **[medium] The rate and "/10" are too small to read on a phone.**
   Evidence: measured 9 px for "+0.6/s" and "full", 10 px for "/10" (lines 459-460), muted brown at 4.17:1 on the fill. The number is 24 px in an 83 px tall panel with plenty of empty space.
   Fix: phone rule: `b` 32px, `b::after` 12px, `small` 12px, both small texts in var(--ink). At 844x390 it fits "10/10" and "+0.6/s · full" in the 96 px panel.

5. **[medium] Food bonuses do not show in the rate.**
   Evidence: `hud()` uses toFixed(1). Bees really earn 0.648 a second (measured) but the gauge says +0.6/s, the same as everyone. Full Pantry (+6%, line 856) is 0.636, also shown as 0.6. Overtime shows 1.3 for Bees, 1.2 for others.
   Fix: line 2840, `elixRate(0).toFixed(2)`: Bees read +0.65/s, others +0.60/s. Display only, no balance change.

6. **[medium] Being short of food never points at the food gauge.**
   Evidence: with 0.3 food, tapping a 4-food disaster shows a "Not enough food" toast at the top of the screen; the gauge does nothing. Tapping a knight you cannot afford picks it up with no message. Pressing R at 0.3 food returned silently (`refreshHand`, 816).
   Fix: add `foodNudge()`, which restarts a 250 ms, 3 px sideways shake with an ember border on `#dock .food` (border flash only for reduced motion). Call it where `playCard` says "Not enough food" (842), in `armCard` when food is below playCost, and in `refreshHand` when only food is missing; team 0 and not Auto only. Keep letting players pick a card early.

7. **[low] The doubled rate in overtime looks like the normal rate.**
   Evidence: at `R.ot` only the digits change, +0.6/s to +1.3/s, in the same 9 px brown. The only announcement is a toast that lasts 2.6 s (1522).
   Fix: in `hud()` toggle class `ot` on the gauge with `!!R.ot`; add `#dock .food.ot small::before{content:"×2 "}` in bold ember-d (bone when .max). Check the full state at 96 px: hide the rate there and show "×2 · full" if it is tight.

## Working well
- Rounding down is honest: 3.98 reads 3, and a 4-food card stays locked.
- Waiting time on each card ("3s") plus its bottom progress bar answers "when can I play this?" without mental sums, using the true rate.
- The gauge keeps its size and place in every state measured, so the numbers never push the cards.

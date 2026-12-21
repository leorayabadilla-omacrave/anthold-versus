# Audit 057: First match coaching

## What I looked at
- code.html 483-491 (coach and toast CSS), 570-585 (pause "How to play"), 806-845 (deck, hand, playCard), 905-926 (startRound), 2762-2861 (toast, hand, hud, quickStart, coach), 3520-3550 (input).
- Images: battle-start, battle-placing, plus my own two shots: KIT\tmp\057-countdown.png and 057-step2.png.
- One headless run (KIT\tmp\audit-057.js, 844x390, touch). A real first match with real taps, then 48 simulated first matches, 6 per colony, Easy bot, 70 seconds each. In 24 the player looked for an affordable card every second, in 24 every 10 seconds. The simulated player never merges, so pairs stay in hand; it is a script, not a real beginner.

Today's steps: tap a card > tap the field > "Knights march and fight whoever they meet" (7 s) > "Break their nest before they break yours" (7 s) > merge line, or "Break the enemy nest before the clock runs out" (9 to 30 s). Then it never shows again.

## Problems, worst first

1. **[high] The merge lesson usually never appears.** The only trick taught beyond "drop a knight" was seen in 8 of 48 first matches. 26 of 48 had a pair in hand at some point, so 18 had the chance and got no line. In 6 of those the pair itself ended the coaching the moment it appeared: line 2857 finishes when "9 s have passed AND there is a pair", before the merge text is drawn. The line is also only allowed in the last step, and pairs in the opening hand come too early for it.
   Fix, in `coach()`: from step 2 on, whenever a pair is in hand and `coach.mg` is not set, show "Two the same? Tap MERGE for one stronger knight" ahead of the normal line. Set `coach.mg=1` after 6 s on screen or after the player merges. Let step 4 end only on `coach.mg` or after 60 s (now 30). Clear `coach.mg` in `startRound()`.

2. **[high] Food, the thing that limits every move, is never mentioned.** After the first drop the player has 2.3 food, cards turn grey with a small "4s", and the yellow line talks about marching. A greyed card is a disabled button, so tapping it does nothing and the "Not enough food" toast never fires from a tap. Roles (squares, triangles, dots), Refresh and Disasters are not mentioned either.
   Fix: replace the step 2 text, which only describes what is already on screen, with "Cards cost food. It refills on the left, so keep dropping knights". Make the last step (see 3) the role line. No combat numbers change.

3. **[medium] The same goal is said three times, for up to 37 seconds.** The start toast says "break their nest!", step 3 says it for 7 s, step 4 says it again for up to 30 s (it was up over 24 s in 41 of 48 matches). The "before the clock runs out" wording is also wrong: at 0:00 the match goes on and both nests crumble (1504).
   Fix: keep step 3. Change the step 4 fallback to "■ beats ●, ● beats ▲, ▲ beats ■" for 10 s.

4. **[medium] During the 3-2-1 the coach asks for a tap the game ignores.** A card can be picked in the countdown. The coach then says "Now tap your side of the field to drop your knight", but `playCard()` returns false while `R.count>0`, with no sound or message. In my run I tapped at 2.15 s: knight not placed, line unchanged. The first instruction obeyed appears broken.
   Fix: in `coach()`, when `R.count>0` and step is 1, show "Good pick. Drop it when the count ends". The card stays picked, so the next tap works.

5. **[medium] A disaster can be in the first hand and is wasted by one tap.** 21 of 48 opening hands held one (chance is 3 in 8 with the default deck). It does not wait for a second tap like a knight: tapping Hailstorm at the start spent 4 of 10 food at once, on an empty field, while the coach still said "Tap a knight card".
   Fix: in `quickStart()` after `startRound()`, if `!coach.done`, swap any "dis:" card in `p.hand` with the first knight in `p.q`, set `p.next=p.q[0]`, call `renderHand()`. The first time a disaster is in hand and 3 or more enemies are out, show once "Hailstorm hits their army. Save it for a crowd" (use the card's name).

6. **[low] Players who start online get no lesson, and no way to read the rules.** `startRound()` sets step 9 whenever `NET.role` is set. "How to play" exists only in the pause window, and pause is refused online (3551). The menu has no help button, and the coach never says where the rules are.
   Fix: change the start line to `coach.step=coach.done?9:0` so first timers are coached online too (check the guest: `R.made[0]` must arrive from the host). When coaching ends, show one toast: "Full rules: press Pause".

7. **[low] The yellow line sits on the fight.** At 844x390 it covers y 218 to 255 and x 264 to 580, while the knights' feet are at y 226 in midfield. It hides feet and shadows, and the last 14 px of the glowing drop strip (which ends at x 278).
   Fix: in the phone rule (491), `bottom:calc(var(--dockH,120px) + 4px)` (now + 40px). That moves it to about y 254 to 291, below the feet and between the two nest labels. Check 667x375 and 740x360.

## Working well
- Learning by doing: steps 1 and 2 react to the player's own action, never pause the game, and let taps through (`pointer-events:none`).
- The first match always uses the plain Meadow and the Easy bot, and the lesson restarts if the player quits early.
- Text is easy to read: 16 px bold dark ink on yellow, with the drop area lit up while placing.

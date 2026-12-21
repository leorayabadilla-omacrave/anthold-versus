# Audit 064: toast and message wording

## What I looked at
- code.html: every `toast(`, `say(`, banner and callout string (841-845, 878, 926, 961-976, 1082, 1420, 1479-1494, 1522-1532, 2569-2572, 2735-2738, 2763, 2794-2798, 2827, 2839-2844, 2853-2859, 2885, 3530, 3551, 3570-3599, 3663, 3696, 3708-3709, 3873), callout words (1150), HTML 525-598.
- battle-start.png, battle-overtime.png.
- One headless run at 844x390: a full auto match with every message logged (ants v flies, 77 s, 3 messages), the coach replayed, a nest finished by the clock, and the toast and banner measured.

## Problems, worst first

1. **[high] The one-time drop hint cannot be read in time.**
   A returning player who taps a card gets "Tap your side of the field to drop it there. Tap the card again to send it from the nest." It is 89 characters (20 words) and stays 2.6 s; at 240 words a minute it needs 5 s. It also returns after every page load, because `armCard.told` (3530) is never saved.
   Fix: line 3530, text "Tap the field to drop it, or tap the card again" (47 characters). Only show it when `localStorage["anthold-tip-drop"]` is not set, and set it then. In `toast()` (2763) use `Math.max(2600,t.length*60)` ms.

2. **[medium] The first-match tips repeat themselves, and the merge tip can be skipped entirely.**
   Players see "break their nest!" (926), then "Break their nest before they break yours", then "Break the enemy nest before the clock runs out" (2858). The last is a leftover, and it suggests time up means failure when in fact both nests crumble.
   Evidence: replay with no pair for 12 s, then a pair dealt: the coach ended on that same call and the merge tip was never shown (step 4 to 9, hidden). When it does show, it never says what to tap.
   Fix: in `coach()` make the no-pair text of step 4 "". Record `coach.pair=R.t` when a pair first appears; finish 9 s after that, or at 120 s. Merge text: "Two the same? Tap Merge for one stronger knight". (Audit 047 found the same skip.)

3. **[medium] The end screen gives the wrong reason when the clock decides.**
   A nest that crumbles after 4:00 still reads "You broke the Flies' nest." or "The Flies broke your nest."
   Evidence: with their nest at 1 health at 4:01 and no knights played by either side, the screen said "You broke the Flies' nest." (1532).
   Fix: in `endRound(w)`, when `R.fin` is set, use "Time ran out. Their nest crumbled first." or "Time ran out. Your nest crumbled first."

4. **[medium] An online guest gets no worded warning before a disaster.**
   The host reads "Their Hailstorm strikes in 1 second!". The guest sees only the "unleash" banner, once it has already struck.
   Evidence: line 1420 calls `toast()`, which is local. Only `say()` sends text to the guest (3627), and `R.effects` (1426) leaves out the warning phase, so the guest's `disIntro` (3693) runs at impact. Read from code; I did not run two players.
   Fix: line 1420, replace the toast with `say(1-e.c, DIS[e.type].name+" incoming!", ()=>"")`. This warns only the side being hit, on both screens.

5. **[medium] Each disaster is announced twice, and the first message goes stale.**
   "Your Hailstorm strikes in 1 second!" stays 2.6 s, so for 1.6 s it still promises a strike that has happened, under a banner saying "You unleash Hailstorm".
   Evidence: logged at 33.6 s and 34.6 s. The toast (y 48-78) lies inside the banner's box (y -2 to 133).
   Fix: the change in problem 4 removes your own duplicate, and "incoming!" does not count down. In `disIntro()` add `$("toast").hidden=true`.

6. **[low] The same things have several names.**
   - The side you pick is a "colony" (546, 2876, 1531) and a "class" ("Choose your class first." 3584, "All classes" and "Class 1 of 8" 2885).
   - Knights are "hatched" (1536) but "dropped", "sent" and "played" elsewhere.
   - The room prompt asks for a "4-letter code" (3589), but codes can contain the digits 2 to 9.
   - A single round "wins the war!" (1531).
   Fix: change only visible text. "Pick a colony first.", "All colonies", "Colony 1 of 8"; "Knights sent"; "4-character code"; titles "Victory!" and "Defeat".

7. **[low] Screen readers never hear toasts.**
   `#coach` and `#disBanner` have `aria-live="polite"`; `#toast` (541) has none (measured: null), so "Not enough food" and "Overtime!" are silent.
   Fix: line 541, `<div id="toast" role="status" aria-live="polite" hidden></div>`.

## Working well
- Few messages: 3 in a 77 s match. Keep it that quiet.
- Refusals say what to do: "Not enough food: 5 needed", "Your army is full: wait for a knight to fall".
- "Overtime! Food income doubled" gives the event and its effect in four words. Special callouts (CHOMP!, PIERCE!, VOLLEY!) are one word and match the weapon.
- Old clash, tactics, rally and Last Stand strings are still in the code, but I found no live route to them, so players do not see them.

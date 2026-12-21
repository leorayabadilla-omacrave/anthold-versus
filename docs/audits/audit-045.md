# Audit 045: Card anatomy in the hand on phones (cost, name, art, role, stats)

## What I looked at
- Images: battle-10s, battle-merge-hand, size-667x375-battle.
- code.html: card CSS 156-168, 274-319, 340-390, 417-479; `cardInfo` 828-836, `playCard` 838, `renderHand` 2769-2784, `hud` 2844-2845, species 628-665, `roleMul` 943.
- Three headless touch runs: all 41 knights and 8 disasters measured at 844x390, 740x360 and 667x375. Also 844x390 with 47 px side padding, to imitate an iPhone notch (the dock adds the safe area, line 341). Trial CSS was injected in the second and third runs.

What a player needs in the two seconds before a tap, in order: can I afford it, who is it, what does it beat, what is special about it. The card gives the first two. Role fits only on wide phones, and the special part is missing.

## Problems, worst first

1. **[critical] The Merge card breaks on most phone widths, including a notched 844 px phone.**
   Player sees: "ERGE", a price lying over the portrait, stats running off the card.
   Evidence: "MERGE x2" needs 63 px and the bonus line 71-79. The button is 82 px at 844, 56 with notch padding, 47 at 740 and 23 at 667. The text overflows for all 49 units tried (41 knights less one, plus 9 small wild bugs) at 740 and 667, and for 14 even at 844. Cause: the fixed 58 px picture column (line 478). (Audits 025 and 033 also found this; the notch case is new.)
   Fix: in `renderHand()` add `box.classList.toggle("tight",box.clientWidth<600)`. At the end of the phone CSS, for `#dock #units.tight .hc.merge`: columns `36px minmax(0,1fr)`, areas `"name name" "art send" "merge merge"`, rows `auto 26px 1fr`, gap 3px 6px; `.cart` 36 px wide, min-height 26px; `.cmerge` min-height 34px, em 15px; `.cbonus` display:none!important. Tried: the button text fits at all three widths. With a 38px minimum the name strip was pushed up by a few px, hence 34.

2. **[high] Nothing on a card says what makes the knight different.**
   Player sees: Forager Bee reads "FLYER". It never fights or moves (damage 0, speed 0); it earns food. Carpenter Bee (2.2x to nests) and Bumblebee (heals allies) also read just "FLYER". Rhino, Kamikaze and Dung Beetle all read "WALKER".
   Evidence: `cardInfo` supplies `desc`, but line 319 hides `.cdesc` with !important, and the `title` tooltip needs a mouse. 20 of the 41 knights share the word "Walker" (some with x2 or x3).
   Fix: add a `HOOK` table (2-3 words per knight, under 18 letters) by `cardInfo`, for example forager "+1.2 food/s", carpenter "Nest x2.2", bumble "Heals allies", rhino "Charge x3", nasute "Roots target". Print it as `<em class="chook">` on a bottom row across the card at 12px bold ink. Do not use a `<span>`: line 164 hides every span in phone cards. Not seen on screen yet: my trial used a span and it was hidden. The trial card, 104 px tall, did leave an empty strip for it.

3. **[high] Disaster cards say "DISASTER" and nothing else.**
   Evidence: the red card and the picture already say that. Hidden: Earthquake, Boulder, Wildfire and Downpour damage only walkers, while Hailstorm hurts flyers 50% more. A tap casts at once (`armCard`, 3528), so a wrong guess costs 3-5 food.
   Fix: in `cardInfo` (829) replace `role:"Disaster"` with a target: quake, boulder, fire "■ Walkers"; rain "Slows ■"; hail "All, ▲ +50%"; gale "Blows back"; sun and tornado "Sweeps field". Same row and font as the knight role, 13px. Check the longest at 667 px, where the row is only 37 px today; put it on the hook row there.

4. **[high] Role is cut to "W..." on small phones.**
   Evidence: the row is 96 px at 844, 61 at 740, 37 at 667; it needs 56-80. Every card is cut at 667, and 24 of the 49 real cards at 740. The squad count (x2, x3, x4) is lost too. The font is forced to 15px (line 319).
   Fix: below 600 px of hand width keep only the mark and count, "■ x3". Wrap the word in `cardInfo` (833) as `<span class="rw">`; line 164 then hides it on every phone, so add `#dock #units:not(.tight) .hc .rw{display:inline}`. The mark matches the one over each unit on the field.

5. **[medium] The cost, the most used number, is the smallest thing on the card.**
   Evidence: 10px digit in a 15 px disc (line 362), beside an 11px name and a 15px role. The wait time under it is 9px. On a pair the disc says 5 while Merge costs 8.
   Fix, phone block: `.ccost{width:26px;height:26px;left:1px;top:0}`, `.ccost em{width:21px;height:21px;font-size:15px}`, `.ccost::after{top:26px;font-size:11px}`, name padding-left 31px. Tried: easy to read at 667 and 844, and no other text moved.

6. **[medium] No sign of how tough a knight is.**
   Evidence: at the same 5 food, Rhino has 210 health and one Bullet Ant 95. `cardInfo.chips` holds the figures but line 319 hides them. Showing all six would be noise.
   Fix: show only health and damage under the role: `.cchips{display:flex!important;gap:8px}` for knights, and hide `i:nth-child(n+3)`. 12px ink; at 667 use 11px and a 34 px picture. Tried: fits at 844 and with the notch; Rhino is 4 px too wide at 667, so hide damage there. Needs the taller card (item 2); a pair already makes the hand 100 px tall today.

7. **[low] Small noise: "SEND 1 · 5" and a Next card with no price.**
   Evidence: "1 · 5" reads like one point five, and the cost is already in the disc. Next is 60 px wide, with an 8px label and a small picture, but no cost, so you cannot save food for it.
   Fix: line 2776, `Send 1` only. Line 2781: change the label to `Next · ${cardCost(0,p.next)}` and set `#dock #units .card.next small` to 11px.

## Working well
- Name strip, colony colour line and red disaster frame separate the cards at a glance; all names fit at 844 px.
- An unaffordable card dims, counts the seconds and fills a bar, so "not yet" is clear without reading.
- At full width the Merge button is excellent: new price, old price struck out, and the resulting health.

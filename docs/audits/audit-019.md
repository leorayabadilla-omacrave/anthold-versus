# Audit 019: Card portraits versus field sprites

Verdict: same art, same facing, right colours, so a full-price card in the hand is recognisable. Two places fail outright (the deck collection and merge cards), and most portraits are drawn too small, in a pose the field never shows.

## What I looked at
- Screens: battle-30s, battle-merge-hand, deck-cards, dossier; knights/final/termites-knight.jpg.
- code.html: 71-72, 308-313, 380-390, 417, 481 (portrait CSS); 2013 sideBend; 2049-2073 poseBig; 2102 fightSprite; 2764 icon(); 2775 hand; 2784-2822 deckScreen.
- Two full runs at 844x390, dpr 2 (plus one that stopped early on my own script error). Run 1 captured 40 of the 41 knights (Forager Bee is not in the deck pool) as card, marching sprite and fighting sprite, with sizes and average colours. Run 2 captured the hand and deck now, and with the fixes for problems 1 to 4 patched in.
- Images in KIT\tmp\a019: sheet0-2.png (card beside field), cmp.png (hand: now left, fixed right), deckcmp.png (deck: now top, fixed below).

## Problems, worst first

1. **[high] In the deck collection the knights are cut off, only head and chest showing in the bottom-right of the circle.** The player builds a deck from these. The circle is 44 px (40 inside) but the picture is 62 px, starting at the circle's top-left corner, so about 22 px falls off the right and bottom. Cause: the inline `width:62px;height:62px` at line 2816 beats the phone CSS; the shrink rules at 308 and 313 never touch the picture. Evidence: deckcmp.png top.
   Fix: add `.tc-art img{width:100%!important;height:100%!important}` after line 481. Tested, good.

2. **[high] Merge cards cut off the knight's head.** Holding a pair shows a headless body; antlers, horn and visor are what tell beetles apart. The merge window is about 60x37 px (lines 477-478), and `object-fit:cover` with `scale(1.2)` (line 381) enlarges the picture to about 53 px high, anchored at the feet. Evidence: a019\merge.png, battle-merge-hand.png.
   Fix: `#dock #units .hc .cart img.pix{object-fit:contain;object-position:50% 50%;transform:none}`, together with fix 3 so the knight does not shrink. Tested, good.

3. **[medium] Portraits waste their frame.** Median knight height is 35 px in the hand, 23 px in Next and 19 px in the battle deck row, against 98 px on the field. At 19 px neither helmet nor weapon reads. The figure fills only 64 to 87% of the picture's height, because icon() (line 2764) uses one fixed 144x112 frame for every knight. Major Soldier, Fire Ant and Katydid also lose 5 to 7% of their pixels, mostly weapon tip, at the side.
   Fix: in icon(), measure the drawn knight with `spriteBox` (line 3463) and draw it centred on a canvas H = max(1.04 x figure height, min(figure width, 1.32 x figure height) / 1.1) high and 1.1 x H wide. Keep the result per species: icon() redraws and re-encodes on every hand change (about 12 ms for 3 cards on this PC). Tested: hand, Next and deck row all fill their frames.

4. **[medium] Flyers are drawn standing on their cards.** All 17 flyers measured show planted feet and folded wings; on the field they are always in the air, legs trailing and wings open. Walkers are caught mid-step instead of in their fighting stance. Cause: icon() uses bugSprite(sp,1), which is always a walk frame (line 2131).
   Fix: in icon(), call poseBig on a canvas of 250x178 x WALK_R x big: flyers `{pad:18,s:1,air:1,lean:.3,beat:.25}`, walkers `{pad:18,s:1}`. Tested (cmp.png right): Ladybug, the flies and the bees now match the field.

5. **[medium] A card you cannot afford yet washes out its knight.** Low food is normal in a fight, and that is when the player plans the next card. Line 417 sets the portrait to 60% opacity and line 287 drops its colour to 55%. Calculated contrast against the frame, from opacity alone: Housefly 8.2 to 3.1, Rhino 11.2 to 3.7, Bumblebee 5.0 to 2.4.
   Fix: take `.poor .cart` out of line 417 and change line 287 to `saturate(.8)`. The grey name strip, black cost disc and filling bar still say "not yet". Tested, clear.

6. **[medium] Some marching knights do not match their card.** Major Soldier's card is mostly a big shield; on the march he has no shield at all, only a hammer. Average brightness of the marching art against the fighting art: Leafcutter -31%, Fire Ant -26%, Worker Ant -22%, Bark Scorpion -20%, Deathstalker -18%. Bright red on the card becomes maroon on the field. Evidence: sheet0.png, sheet2.png.
   Fix (not tested, check by eye): `delete WALK_SIDE.major` just before line 2008, so he marches with the card's own shield and axe. In sideBend (line 2013), after B.s is read, multiply its red, green and blue by a gain: leafcutter 1.4, fire 1.35, worker 1.28, bark 1.25, deathstalker 1.2. Near-black stays near-black. Drawing only, no combat numbers.

## Working well
- Cards face right, the way your knights march, and use the approved knights with the same helmets and fighting weapons. Flyers match in colour within a few percent.
- The cream frame gives full-price portraits strong contrast (5:1 to 11:1 on the four measured), and the coloured line under the name marks the colony.
- Full body, not a face crop, is right: shield, claws, wings and weapon are what identify a knight at field size.

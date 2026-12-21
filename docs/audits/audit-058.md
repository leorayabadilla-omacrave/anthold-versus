# Audit 058: Typography at phone size (Rubik Dirt and Barlow Condensed)

## What I looked at
- code.html font rules, lines 9-520, and canvas text at 2408, 2480, 2553-2566, 2684, 2719-2736.
- Headless runs at 844x390 and 667x375 (touch, dpr 2). I read the computed size of all visible text on menu, dossier, deck, relics, battle, pause and end, and hooked `fillText` for the true on-screen size of battlefield text.
- I injected most of the fixes below and measured again, also at 740x360. Untested values are marked.

## Every phone text under 11 px
| Text | Now (line) | Do |
|---|---|---|
| Role marks on the field, ▲ ● ■ | 7.6 px at 844, 6 px at 667 (2553) | 11 px on screen |
| Merge stars ★★ | 8.2 px at 844 (2555) | 11 px on screen |
| "hold line" (only when that order is on) | 13 world units, about 8 px (2724, calculated) | 11 px on screen |
| Next, "1 food" on refresh | 8 px (364) | 11 px |
| Deck and relic slot names | 8 px (303) | 11 px, two lines |
| "+0.6/s", Auto, Pause | 9 px (460, 365, 343) | 11 px |
| Wait time on a card you can't afford, "9s" | 9 px (444) | 11 px |
| Busy note on disaster cards ("Get ready") | 9 px (433, from CSS) | 11 px |
| Deck card type, stats, "Lv 1", "0/2" | 9 px (307-310) | 11 px, letter-spacing .04em |
| HP / Dmg / Spd / Rch in the dossier | 9.5 px (203) | 11 px |
| Cost number | 10 px (362) | 13 px |
| "/10" after food | 10 px (459) | 11 px |
| Merge result, "Send 1" | 10 px (475, 476) | 12 px and 11 px |
| "12 of 12 slots" | 10 px (462) | 11 px |

The canvas timer label at 2684 (16 world units, about 10 px) was never drawn in my runs. If it is ever shown, give it the same scaling as problem 3. Leftover small rules at 254-262, 344 and 360 (tug bar, worker, old army cards) style controls that are hidden or never appeared in my runs. Leave them. Menu, pause and end panels have nothing under 11 px.

## Problems, worst first
1. **[high] The Merge label is unreadable on small phones.** At 667x375 the button is 23 px wide and its text needs 79 px. Players see "ERGE" cut on both sides, with the numbers spilling over the portrait (tmp/audit-058-t667-battle.png). Cause: line 478 fixes a 58 px portrait column. Fix: in `@media (max-width:760px) and (max-height:520px)`, give `.hc.merge` one column with areas "name" "merge" "send" and hide its `.cart`. Tested: the text fits at 667 and 740, but the dock grows from 117 to 140 px. To win that back, hide `.cbonus` there, set `.cmerge{min-height:36px}` and `.csend{padding:3px 0}` (about 120 px, untested).
   Same phone: the role reads "■ W..." because `.crole` needs 62 px at 15 px type and has 37. Fix there: `.crole{font-size:11px;letter-spacing:0}` and a 34 px portrait column (untested; 12 px with 38 px still cut). Long hand names still shorten at 667.
2. **[high] Dock text is 8 to 10 px.** Cost (10 px) and wait time (9 px) decide every play. Fix: the table values, in one last `@media (max-height:520px)` block after line 510, using the full `#dock #units ...` selectors. Tested at 844: 11 px labels and 13 px costs all fit, and the dock grows 1 px (117 to 118). The wait time was tested on its own.
3. **[medium] Field marks are 6 to 8 px.** Line 2553 draws 12 world units, but the phone shows the field at 0.63 scale (0.5 at 667). Flyer, ranged and walker marks become specks. Fix: at 2553, 2555 and 2724 use `Math.max(12,11*DPR()/scale)` as the font px, with 13 as the minimum for the last two. Move the role mark's side offsets from 16/23 to 20/28 (untested). Knights do not change size.
4. **[medium] Deck names are 8 px and one is cut to "Bombardier ...".** Fix: `.slot b{font-size:11px;line-height:1;letter-spacing:-.01em;white-space:normal;max-width:100%}`, `#dkDeck .slot{padding:3px 1px}` and 22 px high icons. Tested with the beetle deck: every name fits in the same slot size.
5. **[medium] Rubik Dirt is used too small.** The round clock is 16 px with the grain eating the digits. "your nest" is about 16 px (13 at 667) inside a spiky outline. Fix: phone `#rnd{font:700 20px/1 var(--body);font-variant-numeric:tabular-nums}` (tested, fits the same strip). At 2408 and 2480 use `700 26px 'Barlow Condensed'` and set `x.lineJoin="round"`, which removes the spikes. Rule: Rubik Dirt only at 18 px or more. Next to change: deck card names (12 px, line 313) to Barlow 700 13 px; menu names (13 px) can stay, being short and high contrast.
6. **[medium] The merge result line runs to the button's edges.** At 844 it is 79 px wide in an 82 px button, and the heart and "%" touch the border (tmp/audit-058-t844-battle.png). At 11 px it overflows. Fix: at line 2776 drop the last part, " · +60%". The health and damage shown already include it. Tested: "♥ 253 · ⚔ 14" is 58 px wide at 12 px.
7. **[low] Small coloured labels lack contrast.** Cream on Legendary gold is 2.4:1, on Common 3.3:1. Red 11 px text in the dossier is 4.0:1. Aim for 4.5:1. Fix: `.r-legend .tc-rar,.r-common .tc-rar{color:var(--ink)}` (about 6.7 and 4.9) and `#clsInfo .ut .meta,#clsInfo .ups em{color:var(--ember-d)}`.

## Working well
- Barlow Condensed bold is the right body face: "Bombardier Beetle" fits a hand card at 12 px on 844x390.
- Rubik Dirt looks great at 22 px and up: title, Start the match, the 3-2-1 countdown. Keep it there.
- The coach tip, food number and end card are easy to read.

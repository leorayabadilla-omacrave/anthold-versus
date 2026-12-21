# Audit 062: Damage numbers and special words (size, timing, overlap, meaning)

## What I looked at
- code.html 1062-1072 (hurt), 1118-1165 (strike, SPWORD, land), 1562-1570 (WEAPON), 2697-2719 (hit bursts and pops), 3637-3700 (online snapshot), 3721 (field scale).
- Images: battle-60s, battle-crowd-133s, film rhino-special and bombardier-special (the "0" there comes from the dummy setup, not a bug).
- One headless run at 844x390, dpr 2: ants v beetles (83 s), crickets v scorpions (117 s), bees v butterflies (117 s). Every call to land() and every pop was logged, plus 4 stills. In all: 419 pops, made of 244 numbers and 175 words.
- Text widths were measured with the game's own font string. Overlap means more than 20% of one text's box is covered by another while both are still solid.

## Problems, worst first
1. **[high] The number shown is not the damage dealt.** A beetle knight loses 11 health while "15" is shown; a dung beetle loses 26 while "34" is shown. Line 1161 prints `d`, but hurt() (1066-1069) then applies armour, the camel cricket's dodge and the fresh-from-nest shield. Of 244 numbers, 94 (39%) were more than 1 point off on a knight that survived the blow (48 of 58 in ants v beetles), and 20 appeared when the target lost nothing at all.
   Fix: make hurt() end with `return a` and its early exits `return 0`. In land(): `const got=hurt(t,d,u,"hit");`, then use `got` for the pop's test (`u.special||got>=18`) and its text. When `got` is 0, push one plain pop "MISS" for a dodge or "BLOCKED" for the shield, and no special word. Display only: leave the stagger, shove and splash lines on `d`, so no combat number changes.

2. **[high] Specials on the nest show nothing.** Breaking the nest is how you win, yet a special there gives no number, word or gold burst. land() returns at line 1156, before the pop code. 119 of 377 landed specials (32%) hit a nest; none was shown. Only the HUD total moves.
   Fix: in the nest branch, when `u.special&&isTroop(u.sp)`, push one gold number (`Math.round(NEST.hit*d*(u.sp.siege||1))`) at `t.x-u.dir*34`, `groundY(t.x)-90`, and set `sp:true` on the existing R.hits entry. Specials only, to avoid clutter.

3. **[high] Texts pile up and cannot be read.** Two knights hitting the same target print over each other: in tmp/a062-3.png a 14 and a 12 fuse into what reads as "142". During fights 38% of solid text time overlapped in ants v beetles, 16% in crickets v scorpions, 34% in bees v butterflies. Line 1161 only jitters x by 7 units either way, while a word is about 75 units wide. The cap of 24 never helps: the most alive at once was 10.
   Fix: one helper `addPop(p)` used by every push. For words: skip if another word younger than .7 s is within 90 units. For numbers: while a pop younger than .35 s is within 34 units across and 24 units up or down, move the new one up 24, at most 3 times. Nothing is lost: the gold burst still marks each special.

4. **[medium] You cannot tell whose special landed.** Plain numbers use bone for yours and salmon for theirs, but every special number is #ffd257 and every word #fff3c4 on both sides (line 2719). 175 of the 244 numbers (72%) were special ones, so most of the numbers on screen carry no side.
   Fix: in the draw line keep the gold fill, but use the attacker's colour for the outline of special pops: `ctx.strokeStyle=p.big?["#17447f","#8f1f10"][p.team]:INK` (dark blue for you, dark red for them), matching the foot rings.

5. **[medium] Plain numbers are too small on phones.** Sizes are in field units (21 plain, 25 word, 30 special) and the field is scaled to .63 at 844 wide and .50 at 667 wide. That gives about 13 / 16 / 19 px at 844, and 10.5 / 12.5 / 15 px at 667, for text that is solid for only .42 s of its .7 s life.
   Fix: in line 2719 multiply `z` by `Math.max(1,.68*DPR()/scale)` (`scale` is in device pixels inside drawOver(), see 3864). Plain text is then never under 14 px. Raise the life from .7 to .9 s in both places on that line. Do this after fix 3, or it adds overlap.

6. **[medium] The wrong word, over and over.** Venom sprays and butterfly dust shout "VOLLEY!", though SPWORD has "BLAST!" for both. Line 1161 replaces the weapon with "shot" for any range over 40, and all six ranged knights (monarch, morpho, atlas, hawk moth, vinegaroon, nasute) really spray or dust. In bees v butterflies 71 of 90 words (79%) were "VOLLEY!". Line 1165 already does this choice correctly for the burst.
   Fix: work out `kind` once above line 1161 with line 1165's expression and use it for both. Change `dust:"BLAST!"` to `dust:"DAZZLE!"` so butterflies and venom sprayers sound different.

7. **[medium] Online, the guest sees no numbers or words.** netSnap() sends R.hits (3637) but not R.pops, and netGuestStep() never runs land(). The guest gets gold bursts only, so the two players see different games. Found by reading the code; I did not run an online match.
   Fix: in addPop, when `NET.role==="h"`, keep the pop in a short list; add the last 6 to the snapshot as `[id,x,y,n,team,flags]`, and in netApply() push unseen ids with `x:mx(x)`, `team:1-team`, `t:L.t`. Watch the 3,700-character limit in netTick(), which drops units first.

## Working well
- The style is right: heavy condensed letters with a 5-unit ink outline stay legible over every busy arena I saw, and the pop-in (.6 to 1.1 size in about .1 s) is quick and clear.
- Showing only specials and blows of 18 or more is a good filter; keep it. No text was hidden behind the top bar in any run.
- A special's word and its own number sit neatly as a stack, and neither stops the action.

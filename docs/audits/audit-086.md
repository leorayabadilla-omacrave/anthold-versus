# Audit 086: Specials: charge-up, leap, burst, callout

Do they read as special? In a field duel between ground knights, yes. Do they differ between species? Barely.

## What I looked at
- All 40 `film/*-special.jpg` strips (bumble has none), plus `rhino-attack` to compare with a normal blow.
- code.html 785, 1130-1167, 1218-1228, 1245-1254, 1562-1569, 2098-2107, 2563, 2689-2719, 3629-3700, 3755-3767.
- Three full bot-against-bot rounds in the simulator (ants-beetles, bees-scorpions, flies-crickets: 210 s, 318 specials landed), and one real battle screen at dpr 2.
- Online play was read in code only, not run with two players.

## Problems, worst first

1. **[high] Half of all specials end in nothing, because they hit the nest.**
   - Player sees: a knight glows, leaps, comes down on the nest, and there is only a small bite mark. No gold burst, no word, no number.
   - Evidence: 158 of 318 landed specials (50%) hit a nest. In `land()` line 1156 the nest branch pushes a plain hit without `sp` and returns before the callout code (1161). See `mole-special.jpg`, frames 8-10.
   - Fix (drawing only): in that branch add `sp:!!u.special` to the `R.hits.push`. When `u.special`, also push the word pop at `t.x-u.dir*34, groundY(t.x)-110` (keeping the 24-pop cap) and set `R.shakeT` with the same .7 s `R.stopT` guard as line 1162. Do the same in the wall branch below it, without the shake.

2. **[high] The online guest never sees a charge-up, leap or callout.**
   - Player sees: the player who joined gets a gold burst out of nowhere. Knights do not show their blows either.
   - Evidence: `u.atk` is only set in `stepUnits` (1228), and `netGuestStep` (3699) does not run it. `netSnap` (3629) sends no attack state, and `R.pops` is only filled in `land()`. `fightSprite` and the charge glow both need `u.atk`.
   - Fix: add one character per unit in `netSnap`: 0 for none, else `1+round(p*30)+(sp?32:0)`. Record length goes 13 to 14 at both places in the decoder, and the 975 chunk limit becomes 980. The guest rebuilds `u.atk={p,dur,sp,hit:p>=.5}` (dur as in 1228) and advances `p` by `DT/dur` in `netGuestStep`. When a decoded hit has `sp`, push `SPWORD[k.kind]||"SMASH!"` to `L.pops`. Test with two devices.

3. **[high] Nearly every species shouts CHOMP!, whatever it is holding.**
   - Player sees: a spear, a machete, a mace, twin daggers, a drill lance and a naginata all "CHOMP!".
   - Evidence: 18 of the 40 fighting species get CHOMP!, and 101 of the 160 callouts on units (63%) in the three rounds. `SPWORD` (1150) is keyed by the old bug mouthpart (`WEAPON`, 1562), not the knight's weapon. Line 1161 also forces VOLLEY! on everything with range over 40, so Vinegaroon's acid and Nasute's glue never say BLAST!.
   - Fix: add `const SPCALL={...}` by species id, tried first in line 1161: `SPCALL[u.sp.id]||...`. Suggested: worker, wingedant, alate SKEWER!; leafcutter, katydid, camel, field SLICE!; horsefly CLEAVE!; housefly, fruitfly STAB!; botfly HOOKED!; robberfly LUNGE!; ladybug, kamikaze, bumble BONK!; carpenter DRILL!; mole DIG IN!; tworker SMASH!; swallowtail SKEWER!; rhino HAMMER!; nasute SPLAT!; vinegaroon ACID!; morpho DAZZLE!.

4. **[medium] A ranged special fires the same small dot as a normal shot.**
   - Player sees: a gold charge, then an ordinary dark speck with a short grey tail.
   - Evidence: the shot carries `spc` (1147), but the drawing at 2563 never reads it: radius 3.2 world units, about 2 px on the 844 px phone (scale 0.63). See `monarch-special.jpg` frames 9-10. Six species are affected: monarch, morpho, atlas, hawkmoth, nasute, vinegaroon.
   - Fix: in 2563, when `s.spc`, use radius 6.5, fill `#ffd257`, ink outline 1.5, tail width 5 and tail length x6, plus `softDot(ctx,s.x,s.y,18,"255,205,90")`. For the guest, send `spc` as +4 on the shot type character and decode it.

5. **[medium] The charge gathers at the shins and the burst goes off at the ankles.**
   - Player sees: glowing feet, not a glowing knight. For flyers the light hangs under their boots. The blow lands on the chest but the flash is on the floor.
   - Evidence: the glow centre is `y-24*sqrt(size)` (2692), but knights stand 101 to 206 world units tall (measured, most 120-180), so it sits about 12-21% up the body. Hits are placed at `posY(t)-8` (1165). Both offsets date from the small bug bodies. See `weta-special.jpg`, `hawkmoth-special.jpg`.
   - Fix: in 2692 use `cy=y-70*z`. Add 50 to the drawn height of unit impacts: `y:posY(t)-58` and `ay:posY(u)-58` in 1165. The ground shockwave uses `groundY` separately and stays put. Move the pops up to match (-64 to -110, -92 to -138) so they clear the torso.

6. **[medium] Every special is the same move.**
   - Player sees: every walker does one identical hop. Flyers in the air do not leap, they only swing a bit wider. Walking gunners hop straight up before firing.
   - Evidence: `fightSprite` (2107) uses one rule for all: `k=1.55` and `up=.75*sin(...)`, with `up` 0 in the air.
   - Fix: a small table by `WEAPON` kind in `fightSprite`, special only: bite up .75; sting up .15, `dx` +.45 (a long thrust); pinch up .3, `dx` +.3; toss up .5, wind-back lean x1.5; kick up 1.0; spray, dust and range over 40 up 0, recoil `k` 2.2. For close-fighting flyers in the air, add `dy` of -.35 easing to +.25 at p .5 (rise, then stoop). `p` and `dur` are untouched, so combat timing does not change.

7. **[low] Callouts pile on top of each other in a crowd.**
   - Player sees: two "CHOMP!" words smeared together over the numbers.
   - Evidence: a callout is on screen in 3,430 ticks, and two overlap in 554 of them (16%, peak 3 at once). Seen in a real battle 22 s in. Specials land about 1.5 a second. All words use x = `t.x` and one fixed height.
   - Fix: in 1161, before pushing a word, skip it if a live word pop (`R.t-p.t<.45`) is within 70 world units. The number still shows.

## Working well
- The timing is right: the leap comes down exactly on the impact tick (p .5), and the wind-up of 0.31 to 0.55 s is visible. No freeze is needed.
- Gold is saved for specials, so in the field a landed special is clearly bigger than a normal hit. The shake limit of one per 0.7 s keeps crowds calm.
- Only 14 of 359 started specials (4%) were knocked out before landing, so the charge is an honest promise.

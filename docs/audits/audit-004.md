# Audit 004: the Flies in game against knights/final/flies-knight.jpg

## What I looked at
- Sheets: `knights/final/flies-knight.jpg`, `knights/cutouts/flies.png`, species art `03-horsefly.jpg` and `04-botfly.jpg`.
- Film: all five walk strips (three only in part), horsefly and robberfly attack, fruitfly, botfly and horsefly death. Shot `arena1-butterflies-v-flies.png`.
- code.html 2005-2137 (`poseBig`, `fightSprite`, `gait`), and `tools/rig/export_big.py`, `export_side.py`, `big.json`.
- Two headless runs: a five-fly line-up at 844x390 (dpr 3), and close-ups of every fly standing, flying, striking and side-on, plus 60 one-second samples of a real round.
- I drew the cut outlines from `big.json` over the art to find where each defect starts.

Costume and shapes match the sheet well. The faults are in how the art was cut and brightened, not in the designs.
Fixes 1 to 5 are edits to `big.json` / `export_big.py`, then `python tools/rig/export_big.py preview.png fruitfly housefly horsefly botfly robberfly`, then `build-app.py`. This tool needs Python's free `opencv-python` (not installed here), so **the new coordinates are read off the art and not yet rendered: check the preview**.

## Problems, worst first
1. **[high] The Housefly, the knight on the colony sheet, has torn wings.** Both wings have ragged, leaf-like edges; the sheet has smooth outlines. Boot toes are chewed with pale specks and the far shoulder plate has a bite out of it.
   Evidence: the damage is already in `knights/cutouts/flies.png`, where background removal ate the edges. The other four flies come from clean species art.
   Fix, `big.json` housefly: borrow the Botfly's wing, as the Horsefly already does: `{"sheet":"botfly","cut":<horsefly wing cut>,"pa":[410,320],"at":[432,255],"beat":[-1.75,-1.05,0],"flip":1,"k":0.76}` and the same without `flip` at `[280,262]`, beat `[1.75,1.05,0]`. Put the old left wing outline in `bx` so it leaves the body. Boot: `"sheet":"botfly"` with the Botfly's boot `cut`, `a` and `sole`, `k` 0.65.
2. **[high] The Flies never got the brightness lift other colonies got, so they read as black shapes.** On dark or busy arenas the plates, wings and body merge.
   Evidence: `GAIN["flies"]=1.45` exists, but `lift()` only acts above saturation 0.3. Fly violet has median saturation 0.11 to 0.16, and 0% of its violet pixels pass (bees 93%, ants 96%, beetles 46%). Violet against ink is about 2.8:1; at 1.45 it would be about 5.1:1.
   Fix: give `lift(a, gain, lo=.3, span=.25)` and use `(sat-lo)/span`. In `src()` pass `lo=.04, span=.05` for `flies` and the four fly species, and set `"gain":1.45` on those four. This is a shade lighter than the sheet, as in the other colonies.
3. **[medium] The Housefly has two kneecaps on each leg.** A second cream ring shows above the real one, standing, flying and walking.
   Evidence: its thigh cut takes in half the knee ring, then is enlarged by `k:1.3`, so the ring no longer hides behind the shin's. The other four have no thigh `k` and line up.
   Fix: end the thigh above the ring: cut `[[405,350],[480,372],[496,400],[466,402],[452,425],[448,452],[393,425],[412,385]]`.
4. **[medium] Leftover limb and wing scraps ride on the Horsefly and Botfly.** When the Horsefly swings, a black stump with a knob stays at its side like a third arm. A loose violet blade floats at the Botfly's hip when its wings lift, and in its death fall.
   Evidence: the outlines are narrower than the painted limbs, so the rest stays on the body.
   Fix: Horsefly `arm` `[[622,365],[655,452],[740,415],[722,338]]`, `fore` `[[648,448],[745,418],[782,512],[716,545],[660,490]]`, and in the second `bx` outline replace `[740,397],[700,362]` with `[735,410],[700,385]`. Botfly first wing: lower edge `[850,625],[765,603],[700,552],[656,500],[618,425]` in place of `[790,592],[700,522],[640,440]`.
5. **[low] A thin slit of background shows beside the helmet in the strike pose** on the Housefly, Botfly and Robber Fly.
   Evidence: close-ups at `p:.55` on a green ground. `one()` cuts the helmet shape out of the body down to 14 px above the neck, so a small head turn opens a gap.
   Fix: in that line use `c["neck"][1]-c.get("nk",14)` and set `"nk":40` on the five flies, so the helmet's lower edge stays painted underneath.
6. **[low] A landed fly can turn into a different-looking knight.** The side-on Fruit Fly has no mouth grille and near-white wings; the Robber Fly's rapier jumps to its other hand; the art is softer, with speckled edges.
   Evidence: `WALK_SIDE` close-ups. It is rare: 4 of 37 Horsefly and 5 of 37 Robber Fly samples, none of the other three.
   Fix: in `fightSprite` set `vw:u.sp.cls==="flies"?1:Math.max(u.vw??0,air)`, so flies always use the sheet-matching art. It still mirrors to face its way. No combat change.

## Working well
- Five clear silhouettes from one costume: twin stilettos, cleavers, hooked blades, rapier and grapnel. Keep them.
- Dotted eyes, cream mouth grille, round belt and knee rings all survive from the sheet, and the bodies stay human.
- The two-part arms, legs and flight pose hold together: I saw no open elbow, knee or ankle in the close-ups.

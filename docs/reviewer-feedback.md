# Reviewer feedback (Dec 2026)

Comments from the external reviewers (a game developer and a character artist), in their words where we have them, logged as they come in.

| # | Comment | Area | Status |
|---|---|---|---|
| 1 | Character design is good | Art | Keep |
| 2 | Everything doesn't look smooth | Motion | Fixed in 2e068bc (motion drawn between steps, grain held still) |
| 3 | The movement is bad | Motion | Open: movement and animation pass |
| 4 | It doesn't look animated enough | Motion | Open: movement and animation pass |
| 5 | The movement is wrong on some of the species | Motion | Open: need the list of species |
| 6 | The game design looks bad | Look and feel | Open: needs specifics |
| 7 | The mechanics need a redesign altogether | Mechanics | Open: needs specifics |
| 8 | The armor and skin overlay looks too segmented | Art | Open: see note below |

## Note on 8 (segmented armor)

Comparing the in-game sprite sheets with the final design sheets in `knights/final`:

- The final designs read as a few large armour plates over a dark body suit, with rings only at the belt and knees.
- The sprites add a ring at almost every joint (knees, elbows, shoulders, hips, belt) and outline every plate in cream lines, so at game size the body breaks into many small pieces, like an action figure.
- The bee's stripes and the scorpion's plating cut their bodies into even more bands.
- Some frames also show cut lines left over from slicing the sheets.

This is a sprite art fix, not code: fewer and larger plates, joint rings only where the final designs have them, and inner lines darker and thinner so each knight reads as one shape.

## Note on the sheet walks ("are they actually walking?")

Measured how much each knight's legs change across its 8 walk frames (leg silhouette change per frame, relative to leg area):

- Lowest (under 0.4): weta 0.17 and honeybee 0.27 are a stance with a small shuffle, not a walk. Atlas 0.32 moves mostly its cape. Rhino 0.34, horsefly 0.35, forager 0.37 and stag 0.37 do alternate their legs, but with short, small steps.
- Real but stiff steps (0.4 to 0.6): most of the rest. The legs alternate, but the upper body, arms and weapon stay frozen and the body never rises or falls.
- Clearest walks (0.7 and up): leafcutter, mole, robberfly, major, camel, deathstalker, pseudo.

So the reviewers are right: many sheet walks are not full walk cycles. The walk rows need redrawing with the standard walk poses (contact, down, passing, up), arms and weapon swinging against the legs, and the body dipping on each step.

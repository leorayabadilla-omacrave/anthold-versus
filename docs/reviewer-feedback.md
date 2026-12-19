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

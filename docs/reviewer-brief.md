# ANTHOLD Versus: reviewer brief

**Play it:** https://claude.ai/artifact/LTghmYL7posMRUnU5sbZJ2 (version 76, commit 6d6872b). Best on a phone in landscape. On desktop, the number keys pick cards.

**What it is:** a one-lane real-time battler for two players or one player against a bot. Pick one of 8 armoured knight colonies, build an 8-card deck, drop knights on your half of the field, and knock down the enemy nest before they knock down yours. It's one HTML file: canvas rendering, synthesized audio, no engine.

---

## What changed since the first look

| Area | Change |
|---|---|
| **Decisions** | Drag-to-place on your half of the field, plus 8-card decks that cycle in order (hold 3, see the next one). This replaced random draws. In mirror tests the player who used placement won 78% of matches. |
| **Readability** | Blue is always you and red is always them: an outline, a ring at the feet, the health bar and the nest bar. Knights are 17% bigger and stand in shallow ranks. Battle cards show art, name, role and cost. |
| **Economy** | Merging copies now costs half a card per extra copy (it was a flat +1). Perks that did nothing now work and are tuned. The bot's food bonus is shown on each difficulty button. |
| **Stability** | Taps no longer die after a disaster card. The game auto-pauses in the background and has a crash guard. Online, the guest can play cards and a stalled host times out. |
| **End of match** | Stats (knights hatched, knights lost, nest damage) and a Rematch button. |

The full findings and fixes are in `docs/pre-audit-report.md`.

---

## Character art: what's final and what's placeholder

**Final: the designs.** There are eight colony sheets in `knights/final/`. They share one suit:
- angular visor eyes in the colony colour;
- a barred cream mouthguard and an ink chest plate with cream piping;
- a round-buckle belt, round pauldrons and knee pads.

Each colony changes the colour, the crest, the weapon and the silhouette accent (horn, wings, tail, antennae). The in-game crests are cut straight from these sheets.

**How the art was made:** _[fill in honestly before sending: who drew the sheets, which tools were used (for example AI-assisted renders with a paint-over), and who owns the rights]_.

**Placeholder: the in-game sprites.** The 41 species on the field are small pixel conversions, about 40 px tall on a phone. We know the following gaps:
- **The sheets and the game don't match.** The sheets are flat poster art, and the sprites are noisy pixels in which the visor, mouthguard and piping are lost.
- **Weak silhouettes inside a colony.** Most of the five Fly species read as thin grey figures, and most Bee species as small gold ones.
- **Size doesn't follow the stats.** For example, the Pseudoscorpion and the Emperor Scorpion are close in height.
- **Animation is thin.** The walks are fitted frames, and attacks are code-driven lunge and squash, with no drawn anticipation or follow-through.
- **The team outline is drawn over the art by code.** It's there for readability now. The goal is to build team colour into the design, such as a trim or cape swap, and drop the outline.

**Plan for production sprites:**
1. Make one style frame that settles the in-game look: resolution, line weight and shading.
2. Make a model sheet and turnaround per colony.
3. Draw each species from a silhouette-first lineup, so that every species reads in solid black and size follows its stats.
4. Draw hand-made idle, walk, attack and death cycles.

`knights/species-lineup.html` is the start of the lineup.

---

## Known open issues (not fixed yet)

- **Load and memory:** the file is 15 MB, and every image decodes at startup. That is a crash risk on older iPhones. The fix is to move the art into separate files and load one arena at a time.
- **No tutorial:** the rules are only on the Pause screen.
- **Balance:** win rates run from 32% to 61%, from small samples. Some Flies matches end in about a minute.
- **Mixed art styles:** the arenas are painted, the knights are pixel art and the interface looks like paper. Pop-up text sometimes covers the field, and the main menu still feels like a web page.
- **Online play with placement and decks** hasn't been tested live yet.

## Feedback we'd most like

1. Does placement plus the deck cycle give enough decisions per match? What would you add first?
2. Which character direction should the production sprites follow: the poster style of the sheets, or a cleaner game-scale style?
3. Which silhouettes or colonies would you cut, merge or redesign?
4. What's the first thing you'd fix before a soft launch?

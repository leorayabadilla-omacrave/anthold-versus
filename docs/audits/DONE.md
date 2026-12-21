# What was built from the audits

## Round one: 101 audits, 125 specs
Play it: https://claude.ai/artifact/LTghmYL7posMRUnU5sbZJ2

| Shipped | Commit | What changed |
|---|---|---|
| The phone and the hand | `aa11e05` | The battle waits while the phone is upright. Cards keep one height, one finger owns a card, a blocked card says why, and a round has a real ending. The deck screen and safe areas were redone. |
| The battle can be read | `d793893` | One floor line. Health, roles and stars sit above the knights. Shots leave the weapon and blows land on the body. Disasters mark who they will hit. Nests, food and clock read at a glance. |
| Movement | `946cf52` | Feet stop skating. Knights flinch, slide and fall with weight. Specials differ by weapon. Flyers dive in. Arenas move. Sound is clearer on a phone speaker. |
| Menus, cards and sound | `b6b36c7` | How-to-play page, whole-knight portraits, remembered colony, clearer Auto and Refresh, relic totals, music switch, keyboard play, new icon, "Update ready" button. |
| Knight art | `05e6847` | Marching colours and gear match the fight. Torn wings, stump arms and loose pieces are repaired. Flies no longer read as black shapes. |

`b6b36c7` also brought in a crash: the picture stopped when a termite mound was hit a second time. It was live for about
ten minutes on 21 December and is fixed in `05e6847`.

### Balance (computer against computer)
| | Before | After |
|---|---|---|
| Butterflies | 71% | 71% average of five runs (64 to 79), then 66% |
| The other seven colonies | 32 to 55% | 32 to 66% in single runs |
| Middle round length | 124 s | 115 to 129 s |

The goal was 35 to 65% for every colony. Butterflies were above it before this work and still are.

### Cost
Drawing 25 knights took about 70 ms a frame before batch 2 and 76 to 81 ms after batch 3, on a test machine with no graphics
card. That is slower, not faster. It has not been measured on a real phone.

### Not built, or only partly
| Spec | Why |
|---|---|
| CH-25, longer range for thrown and sprayed weapons | Changes combat; left until butterflies are back in range |
| LA-25, drop zone further forward | Changes combat; same reason |
| AN-09 and MO-18, online play | Online play is hidden from players |
| CH-19, two tools | The Rhino's hammer and the Worker Termite's mattock still have a different head on the march than in the fight |
| LA-21, more numbers on large cards | Slim cards were asked for, so only the Merge button and the deal animation changed |
| 76 smaller ideas | Dropped by the spec writers; reasons are at the end of each file in `specs/` |

### How it was checked
Win-rate runs, touch and screen-size tests in a browser, and picture strips of the knights in motion. Nothing was tried on a
real phone, and the specs were not each checked one by one; round two does that. Two tests under `knights/imported-art/disaster-*`
were failing before this work and still are.

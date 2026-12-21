# Audit 021: Personality and naming (names, descriptions, special words, colony pros and cons)

## What I looked at
- code.html 613-693 (CLASSES, SP, DEPLOY, prices), 803-840 (deck, costs, cardInfo), 1058-1240 (hurt, strike, land, stepUnits), the disaster engine, 1562-1566 (WEAPON), 2772-2895 (hand, deck screen, menu, dossier).
- Images: menu-picked, dossier, deck-cards, battle-merge-hand, film/housefly-special. docs/UNIT-ROLES.md.
- One headless run at 844x390 touch: card prices and speeds per colony, special word per species, clipped dossier text, whether card descriptions show, wind test on Hawk Moth and Monarch, nest damage of the Dung Beetle, hatch delay.

## Problems, worst first

### 1. [high] Four colony claims are false, so players pick a colony for the wrong reason
| Claim | What the game does (average card price, whole default deck, average speed) |
|---|---|
| Ants: "Cheapest army" (line 614) | The dearest default deck: 37 food (4.8 a card). Butterflies, Flies and Bees are 20. Worker Ant, "Cheap and quick to field", costs 6 food, second dearest price in the game |
| Termites: "The slowest army" | Average speed 0.81. Beetles 0.66 and Scorpions 0.71 are slower |
| Scorpions: "slow to hatch" | No hatch delay (measured 0 s). Beetles (3.5 s) and Butterflies (2.5 s) are the slow ones |
| Bees: "every card hatches 30% faster" (DEPLOY) | playCard() never reads hatch cooldowns; only the unused hatch() does. No effect |

Fix, text only:
- ants.pro "Most bodies per card; crowds climb into ladders to reach flyers"; worker.desc "Three spears for one card. Strength in numbers."
- termites.con "Slow on foot, light on damage"
- scorpions.con "Expensive: only a few on the field at once"
- DEPLOY.bees.how "The hive: ready to fight the moment they are played"
- butterflies.con "Fragile, and slow out of the chrysalis" (wind only matters if the enemy holds a Gale)

### 2. [high] Bees advertise a knight nobody can play
The Bee roster shows "Forager Bee, 2 food, brings in 1.2 more food a second (up to 5). Hits flyers." deckPool() and defaultDeck() filter out every `forage` species, so it can never be in a deck. It also does 0 damage, so "Hits flyers" is false twice over (own screenshot of the Bee dossier).
Fix: in dossier(), use `c.species.filter(id=>!SP[id].forage)` for the roster. Bees then honestly show 4 knights. Do not add the Forager to the deck without a balance retest.

### 3. [high] "CHOMP!" is the shout for 18 of the 40 playable knights, and none of them bites
WEAPON() falls back to "bite", so the Housefly with twin daggers (film/housefly-special), the Katydid with a naginata, the Bumblebee with a censer and the Worker Ant with a spear all shout CHOMP!. The Nasute's glue and the Morpho's light shout VOLLEY!, and the Swallowtail's lance shouts BOOM!. This is the loudest text in battle and it contradicts the armoured human knights.
Fix: add a table beside SPWORD and read it first in land(): `SPNAME[u.sp.id]||SPWORD[...]||"SMASH!"`. Words only; sounds and hit effects still use WEAPON():
worker SKEWER!, wingedant JAVELIN!, leafcutter HACK!, ladybug BONK!, swallowtail LANCE!, morpho DAZZLE!, fruitfly PRICK!, housefly STAB!, horsefly CLEAVE!, botfly HOOKED!, robberfly EN GARDE!, camel SLICE!, field ENCORE!, katydid SWEEP!, mole DIG IN!, bumble BONG!, carpenter DRILL!, alate JAB!, tworker MATTOCK!, nasute STUCK!, kamikaze BASH!.

### 4. [medium] Three species descriptions promise more than the code gives
- Dung Beetle: "four times the damage against a base". `siege:2.5`; measured exactly 2.5x a Stag blow of equal strength. Write "two and a half times the damage against a nest".
- Hawk Moth: "no wind or twister can push it". Measured: a Gale pushes it 216 px (Monarch 432), and a Tornado pushes both 105 px. Write "a Gale moves it only half as far". (Making it truly immune is a combat change and needs a retest.)
- Carpenter Bee: "more than double damage against nests and walls". Nests 2.2x, walls exactly 2x (land(), `siege?2:1`). Write "double damage or better".
- Beetles' pro "Armor shrugs off small hits": armour cuts the same percentage from every hit. Write "Armor takes a bite out of every blow".

### 5. [medium] On a phone, no description can be read in battle or in the deck builder
In battle `.cdesc` measured display:none, height 0 (rule at line 390). The deck builder prints only stats and puts the description in `title`, a hover tooltip that touch never shows. So where players choose cards, a Stag and a Rhino are both just "5 food, walker"; their personality lives only in the dossier.
Fix: in deckScreen()'s card pool, add `<span class="tc-kind">${f.desc}</span>` after the stats, clamped to 2 lines at 11px or more. Leave the battle card slim.

### 6. [medium] The dossier repeats itself, then cuts off
Each text is `desc + reachText()`, clamped to 2 lines (line 202). At 844x390, 6 entries overflow (47 px of text in 31 px): Rhino, Dung, Mole, Deathstalker, Worker Termite, Kamikaze. What is lost is mostly how they reach flyers. Others say it twice: Alate "it can reach flyers. Hits flyers."; Pseudoscorpion "bite low flyers. Reaches low flyers."
Fix: move reach into the `.meta` line with the existing `airShort(s)` ("▲ low") and print only `s.desc`. Shorten Mole to "Tunnels under the fight, surfaces near the enemy nest and hits it 2.5x as hard."

### 7. [low] The writing describes insects, not the knights on screen
Only the Monarch's text names the weapon it carries, plus the Leafcutter's leaf shield. Fire Ant has "its bite" but holds a glowing glaive; Stag has "huge mandibles" but holds an antler poleaxe; Major is "big-jawed" but holds a mattock and tower shield. Naming also drifts: menu "colony", dossier "Class 2 of 8".
Fix, keeping every number: fire "Its ember glaive sets enemies burning for 4 seconds."; stag "Its antler poleaxe adds a tenth of the victim's full health to every blow."; dung "Swings a great ball flail: ..."; killer "An angry pair whose barbs pierce armor."; major "Tower shield up, great mattock ready: it holds the line." In dossier() replace "Class" and "All classes" with "Colony" and "All colonies".

## Working well
- Most numbers are true: I checked Rhino (3x, 14 s), Bullet (1.5 s), Fire (4 s), Army (+15% to +75%), Field (25%), Camel (1 in 3), Robber Fly (80%), Deathstalker (4% for 3 s) and Mole (2.5x) against the code.
- The species names are real, distinct and memorable (Deathstalker, Vinegaroon, Giant Weta). Keep them all.
- Short lines with a voice, such as "Skittish and quick: it dodges one hit in three", are the model for the rest.

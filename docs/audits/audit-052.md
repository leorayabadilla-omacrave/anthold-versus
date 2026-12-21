# Audit 052: the colony dossier screen (content, readability, navigation)

## What I looked at
- Images: dossier.png, menu-picked.png, plus my own shots of all 8 dossiers at 844x390 and the Ant one at 667x375 and 1280x720.
- code.html: 187-265 and 510-513 (dossier CSS), 613-673 (classes, species, DEPLOY), 784-843 (KC, deck, cards), 1011-1036 (spawn, hatch), 1156, 2849, 2872-2899 (menu, dossier), 3466-3486 (portraits).
- Two headless runs: one measured every dossier, one tried the layout fix in problem 1 on Beetles at 844x390 and 667x375.

## Problems, worst first

1. **[high] On a phone the choose buttons are off the screen, and it takes two nested scrolls to read the page.**
   Both "Choose" and "Choose and start" sit at y 457 to 564 on a 390 px tall screen, in all 8 dossiers. The page is 618 to 670 px tall, and the roster is a second scroll box inside it (230 px window, 367 to 463 px of content). At 667x375 it turns into one column 989 px tall with the buttons at y 800.
   Fix, for `@media (max-height:520px) and (orientation:landscape)`: `#menu #clsInfo:not([hidden]){position:fixed;inset:6px;overflow:hidden;z-index:5}`, `.dz{grid-template-columns:minmax(0,1fr) minmax(0,1.5fr)}`, `.roster{max-height:none}`, `.art.kn.big{height:96px;margin-top:23px}`, `h1{font-size:24px}`, hide `.nav .tag`. In `dossier()` print `ciPick` and `ciStart` inside `.nav`, before `ciPrev`. Tried it: all five buttons stay on screen at y 18 to 62 at both sizes, and the page itself no longer scrolls. Each column still scrolls on its own. Add safe-area insets for notched phones.

2. **[high] "Start the match" under an open dossier starts a different colony.**
   With Ants picked, I paged to Beetles: `pickCls` was still "ants", while the menu footer and the Ant pros and cons stayed under the Beetle page. The footer button is the biggest on screen (see 1280x720) and `quickStart()` uses `pickCls`. "Meet the knights" also stays there and jumps back to Ants.
   Fix: move the line 510 rule (hide `.foot` and `#clsSum` while the dossier is open) out of its upright-only media block so it applies everywhere. The dossier has its own start button.

3. **[high] Several dossier facts are wrong in the current card game.**
   - Ants "Cheapest army": their cards average 4.7 food, about the same as Beetles (4.6, called "Slow and expensive"). Flies, Butterflies and Bees average about 2.4. Worker Ant "Cheap and quick to field" costs 6.
   - Termites "The slowest army": average speed 0.81. Beetles are 0.66, Scorpions 0.71.
   - Dung Beetle "four times the damage against a base": `siege` is 2.5 (line 630, used at 1156).
   - Bees "every card hatches 30% faster" and Scorpions "slow to hatch": that cooldown is only used in `hatch()` (1034). `playCard()` calls `spawn()` directly, so cards have no hatch time.
   Fix, text only: ants pro "Fields the most ground troops; crowds climb into ladders to reach flyers", worker desc "Three to a card. Strength in numbers.", termites con "Slow walkers", dung "two and a half times the damage", bees `how` "The hive: cheap flyers, ready at once", scorpions con "Expensive and slow on the march". No combat number changes.

4. **[medium] The Bee roster advertises a knight you can never play.**
   Forager Bee is listed as "2 food, Hits flyers", but `deckPool()` (803) leaves out every `forage` species, and its damage, range and speed are all 0.
   Fix: in `dossier()` use `c.species.filter(id=>!SP[id].forage)`. Change the Bee pro "more food" to "a little more food" (the real perk is +8%).

5. **[medium] The little knight portraits have their heads cut off.**
   In a 2x crop of the first three rows of every colony, most heads touch or pass the top edge. Worst: Fruit Fly, Housefly, Horsefly, Ladybug, Flying termite (Alate). Cause at 3480: the frame is about 44 px tall inside, a knight is fitted to 74% (32.6 px), but flyers have their feet at 62% (27 px) and walkers at about 31 px, so the top lands at -5 px and -2 px.
   Fix: for `solo`, set `gy=H-5`, `by=fl?gy-3+Math.sin(t*4):gy+1`, and scale with `H*.72`. That leaves about 4 px above flyers and 8 px above walkers. The knight itself is not drawn larger. Not run.

6. **[medium] Phone players cannot read the full rules or any relic effect.**
   Descriptions are cut to 2 lines (line 202). At 844x390 six are cut: Rhino, Dung Beetle, Mole Cricket, Deathstalker, Worker Termite, Kamikaze. The lost part is usually whether it can hit flyers. The full text and all relic effects ("+10% damage") exist only in `title` tooltips, which a finger cannot open.
   Fix: `#clsInfo .ut .desc{-webkit-line-clamp:4}` and print relics as `${b.name}: ${boostText(b)}`.

7. **[low] The stat bars are small, cryptic and have no numbers.**
   Labels are 9.5 px ("RCH", "SPD") beside 5 px bars. The deck screen shows real health and damage for the same knights, so the two cannot be compared. On ×2 to ×4 cards the bar is for one body, and nothing says so. Back and next buttons are 28 px tall.
   Fix: in `bar()` add the value after the bar (health, damage per second, speed as slow/steady/fast, reach), labels 11 px spelled "Health, Damage, Speed, Reach", stats column 96 to 130 px, "each" after health when `s.n>1`. Nav buttons `min-height:44px` on phones.

## Working well
- The big colony portrait, crest and name make each page recognisable at once. Keep the art.
- Role symbol, food cost and squad size sit on one line in the same order for every knight.
- Moving between colonies wraps around, names the next colony on the button, and works with the arrow keys and Escape.
- Description text is readable: 12.5 px at 5.4:1 contrast. The red role line is weaker at 4.0:1; `--ember-d` would help.

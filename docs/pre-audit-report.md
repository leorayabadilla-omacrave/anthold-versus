# ANTHOLD Versus: pre-audit report

This is an internal review done before the external audit. It covers the build at commit 71c1124.

Every finding is marked with how it was checked:
- **[Tested]** means I reproduced it in the running game.
- **[Code]** means it was traced in the source, with `versus.html` line numbers from a copy whose embedded images were stripped out.

Severity:
- **Blocker:** a reviewer will stop the review or fail the build over this.
- **Major:** it will be written up and will hurt the verdict.
- **Minor:** polish.

---

## Status after the fix pass (not committed yet)

| Finding | Status | How it was checked |
|---|---|---|
| #1 Dead taps after a disaster card | **Fixed** | Tested: a real click played a card after Hailstorm. The card buttons stayed the same elements, and page changes in the dock fell from 117 to 2 per second. |
| #2 Online guest can't play cards | **Fixed** | The guest sends `p` (play) and `r` (refresh) orders. The host plays them from its own copy of the guest's hand and sends that hand back. Not tested live: this needs two players in a claude.ai room. |
| #3 Online freeze when the host backgrounds | **Fixed** | The guest leaves with a message after 8 s without a new snapshot. A host that returns finds the guest gone and the bot takes over. Not tested live. |
| Online War Council wipe | **Fixed** | Online, the pre-match screen is now just a ready check. The guest's own relics are sent and checked by the host, replacing a random set. |
| Online after an offline match crashed | **Fixed** (found during the fixes) | The relic screen overwrote the council markup, so the next online match broke. The markup is now restored. |
| #5 No auto-pause or audio handling in the background | **Fixed** | Tested: hiding the page pauses an offline match. Audio is suspended when hidden and resumed after iOS interruptions. |
| #6 One error freezes the game | **Fixed** | Tested: a forced error in the draw pass showed a toast and the loop kept running. |
| #8 `mods()` recalculated many times per tick | **Fixed** | Stats are cached once per tick, and the collection is read once. |
| #11 HUD writes every frame | **Fixed** | Values are written only when they change. |
| #12 Service worker caches the page twice | **Fixed** | The page is cached once, and navigation requests are served from that copy. |
| #13 Double-tap plays the newly dealt card | **Fixed** | A freshly dealt slot ignores taps for 0.25 s. Can't afford it or army full now gives a message instead of failing silently. |
| "QUEUE FULL" at match start | **Fixed** | Tested: the card now says Get ready, Recharging or Queue full depending on the real reason. |
| Same-moment nest deaths | **Fixed** | Tested: the result is now "A draw" and no score is given. |
| Perks that did nothing | **Fixed and tuned** | Flies now really expire. Hive food now applies. The numbers were tuned by simulation (see below) and the text was changed to match: flies live 60 s, the hive gives +8% food, and termite nests regrow 0.6 a second. |
| Hidden bot food bonus | **Fixed** | Each difficulty button says how much food the bot gets, and screen readers read it too. The bot now brings as many relics as you do. |
| Dead `if(0)` HUD block | **Removed** | |
| #4, #7, #9 Image memory, 15 MB load, sprite caches | **Open** | This is the big job: move the art out to files and load one arena at a time. |
| Tutorial, card-cost rounding, merge pricing, smarter bot | **Open** | These are design decisions. |
| "Relics" title overlap | **Not a bug** | Measured: the boxes don't overlap. It's the heading's offset-shadow style, which looks muddy at 22 px. |

**Balance after the perk fixes:**
- Making the perks real at their advertised values gave Flies 14% and Bees 71%.
- At the tuned values (flies 60 s, hive +8%), the final run gave:

| Colony | Win rate |
|---|---|
| Ants | 61% |
| Butterflies | 61% |
| Flies | 57% |
| Bees | 54% |
| Beetles | 54% |
| Crickets | 50% |
| Scorpions | 32% |
| Termites | 32% |

- Caveat: 28 matches per colony carry about ±18% noise. Termites scored 50% and 61% in earlier runs of the same code. Fine-tuning needs roughly 500 or more matches per colony.

---

## Blockers

### 1. Card taps stop working on phones after the first disaster card [Tested]
- **Cause:** after a player plays any disaster, a check in the frame loop (line 3585) compares the disaster count with an element that is always empty. The check never passes, so the whole card hand is rebuilt every frame for the rest of the match.
- **Test result:** the card buttons were replaced within 300 ms while the flag was set, and stayed stable once it was cleared. Page changes went from 117 per second to 403 per second.
- **Effect on a phone:** a tap needs the same button to exist from finger-down to finger-up. Rebuilt buttons swallow taps, so the cards feel dead. Keyboard input still works, which is why desktop testing never caught it. Auto mode triggers it too.
- **Fix:** delete that one line.

### 2. Online: the guest can't play cards [Code, confirmed]
- **Cause:** `playCard` returns straight away for the guest (line 789) and never sends the play to the host. The host has no order for "play card". The guest's hand is also dealt on the guest's device and never synced with the host.
- **Effect:** the guest can only watch or turn on Auto.
- **Options:** fix it with a `["p", slot, merge]` order plus a hand synced from the host, or hide online play for the audit.

### 3. Online: one player backgrounding the app freezes the match for both [Code]
- **Cause:** the host's simulation only runs while its tab is visible. The guest only checks that the host is still in the room, not that the game is still updating.
- **Fix:** the guest should time out on stale snapshots, and the host should count as forfeiting after N seconds hidden.

### 4. Memory on iPhone [Code, sizes measured from the image headers]
- **Cause:** 151 images are embedded, and they decode to about 300 MB, all loaded at startup. Each of the six arena backgrounds is 2400×1500.
- **Effect:** iOS kills Safari tabs and PWAs well below that ("A problem repeatedly occurred").
- **Fix:** load only the current arena, shrink the arena art to the size it's actually drawn at, and move the images out into files.

## Major: engineering

| # | Finding | Evidence | Fix |
|---|---|---|---|
| 5 | No auto-pause when the app is backgrounded. Audio isn't suspended, and it isn't resumed after an iOS interruption such as a call or Siri. | [Code] There's no `visibilitychange` or `pagehide` handler. `audioInit` checks only for the `suspended` state. | Pause and suspend audio on hide. Resume on show. |
| 6 | One error freezes the game silently. | [Code] `requestAnimationFrame` is the last line of `frame()`. There's no `try/catch` and no `onerror`. | Schedule the next frame first, wrap the body, and show a "restart" message. |
| 7 | 15.2 MB single file with no loading screen. | [Tested] Transfer size is 15,183,476 bytes, of which only about 0.43 MB is code. | Add a splash screen and progress indicator, and split out the images. |
| 8 | `mods()` re-reads localStorage and parses JSON many times per tick. | [Code] Lines 828, 996 and 1109. | Cache the stats once per tick and read the collection once per match. |
| 9 | Sprite frame caches are never freed (worst case about 100 MB). | [Code] `animSprite` and `flySprite`. | Draw straight from the sprite sheets. |
| 10 | A resize mid-match re-bakes the full-screen blurred layers. | [Code] The baked layer is keyed on scale. | Debounce resizes and bake at a fixed resolution. |
| 11 | The HUD writes to the page about 30 times per frame, even when nothing changed. | [Tested] About 117 page changes per second while idle. | Write only when a value changes. |
| 12 | The service worker caches the 15 MB page twice and never revalidates it. | [Code] `build-app.py`, lines 19–23. | Cache it once, and self-host the fonts. |
| 13 | No `pointercancel` handling, and a double-tap plays the freshly dealt card. | [Code] | Add the handler, and lock each card slot for about 150 ms after a play. |

CPU cost was not the problem in testing. On desktop, `update()` took about 0.1 ms and `draw()` about 0.2 ms of CPU per frame. The real risks are memory, GPU fill at 2× pixel density, and page churn.

## Major: game design

### Balance simulation [Tested]
- **Setup:** 136 bot-vs-bot matches across all 28 colony pairs, both sides, with random relics.
- **Win rates:**

| Colony | Win rate |
|---|---|
| Flies | 64% |
| Butterflies | 61% |
| Crickets | 54% |
| Scorpions | 54% |
| Termites | 50% |
| Ants | 43% |
| Bees | 43% |
| Beetles | 32% |

  A 32–64% spread is wide. Competitive games aim for roughly 45–55%.
- **Side bias:** none. Mirror matches came out 12–12.
- **Match length:** 67 s to 281 s, median 177 s. Ant mirror matches end in about 65 s, which is too short for a "battle".

### Other design findings [Code]
- **Card costs:** food costs are clamped with `round(cost/10)` into the range 2 to 8, which erases the value formula. Some cards are clear outliers:
  - Giant Weta: Emperor-level effective HP at half the price.
  - Carpenter Bee: 2 food for a flying nest-killer.
  - Alate, Bumble and Nasute are weak picks.
- **Merging snowballs:** two copies give 2.56× power for about 1.2× the cost, and three copies give about 4.8×. Pairs show up in roughly half of all hands, and a refresh is cheap.
- **Perks that do nothing:**
  - Flies' 25-second lifespan: no species has a lifespan set.
  - Bees' +15% food: `elixRate` ignores it.
  - Cost changes per class only reach unused code.
- **The bot cheats, and it isn't disclosed:**
  - Hard gives it +20% food.
  - It always brings 6 random relics, while a new player brings 3 commons.
- **The bot can be exploited:**
  - Free waves bait out its disasters.
  - One unit parked near its nest makes it waste food on cheap cards.
  - It never saves up.
- **Online War Council:** what you buy there is wiped by `startRound`, so online players pay for nothing.
- **Card draw:** cards are drawn with replacement and with no cycle, so there's long-run bad luck with no counterplay. Use a shuffled deck cycle instead.
- **Ties:** if both nests fall in the same frame, team 1 wins. There's no draw result.

## Player-facing polish [Tested at 844×390]
- **No tutorial.** The first-match hint is a toast that shows for 2.6 s. The rules live only on the Pause screen, which is blocked in online matches.
- **Wrong card label at match start:** the Hailstorm card says "QUEUE FULL" before anything has been played.
- **Overlapping text:** on the relic screen, the "Relics" title overlaps "ANT KNIGHTS".
- **Tiny dock text:** the food rate, "SEND 1·5" and the refresh cost are about 8 px on the phone.
- **Hard-to-read melee:** units of both teams stack on the same spot, so it's hard to tell who is winning.
- **Silent failures:** an invalid action (can't afford it, army full) gives no feedback.
- **No rematch button** on the result screen.

## Strengths to point out
- **Fixed-step simulation:** 60 steps per second, with the delta capped and at most 4 catch-up steps, so a slow phone doesn't play in slow motion and the game can't fall into a catch-up spiral.
- **Safe storage:** every localStorage call is wrapped, so private browsing doesn't crash the game.
- **Mobile CSS:** proper touch-action, overscroll and safe-area handling, pixel density capped at 2, and a rotate prompt.
- **Pre-rendering:** static layers are baked once and sprite frames are cached.
- **Audio:** all synthesized, scheduled ahead on the audio clock, with sound effects rate-limited.
- **Online:** host-authoritative, with guest draft input checked against allow-lists.
- **Matches always end:** overtime at 3:00, nests crumbling from 4:00, and a hard stop at 6:00. Disasters can't finish off a nest.
- **Role triangle:** shown on every unit.

## Suggested fix order before the audit
1. #1, the one-line fix for dead taps.
2. #6 crash guard, #5 backgrounding, #13 input lockout. All are small.
3. Either fix online (#2, #3, the Council wipe) or hide online play for the audit.
4. Card-cost clamp, merge pricing, and the dead perks, then re-run the balance simulation.
5. Image pipeline (#4, #7, #9) and a first-match tutorial. These are the big jobs.

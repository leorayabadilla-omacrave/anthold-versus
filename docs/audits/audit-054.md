# Audit 054: Relics (boost cards) usability: rarity, levels, effects, clarity
## What I looked at
- Images: deck-relics.png, menu-picked.png, and my own shots in KIT\tmp: a54-667, 844, 932, 1366, scrolled, seventh.
- code.html lines 51-84, 301-313, 481 (CSS), 827-835, 849-890, 921, 2784-2829, 2851, 2889.
- Two headless runs: layout measurements, taps and saving, and 71 bot-against-bot Beetle mirror matches (Normal).

## Problems, worst first
1. **[critical] The relic choice nearly decides the match, and the game never says so.**
   Player sees: 3 grey commons already placed, 3 empty "+" slots, and no hint that this matters. "Start the match" skips the screen.
   Evidence: `loadLoadout` (875) defaults to jelly, edge, march, though all 10 usable relics are unlocked. Beetle mirror, both sides played by the same bot: 3 commons v 3 commons = 11-12. Six good relics (queen, horn, banner, shell, hymn, pantry) v 3 commons = **45-3 (94%)**. The six give +27% health, +25% damage, +11% attack speed and +6% speed and food; the default gives +5% health and damage, +6% speed. Easy and Normal bots always stop at 3 commons (921); online, a new player can meet someone with six.
   Fix: add `bestLoadout(cls)`: `boostsFor(cls)` sorted legend, ultra, rare, common, `.slice(0,KC.loadout)`. Return it as the default in `loadLoadout`, and use it for the Normal bot at 921 (keep commons for Easy). This changes combat strength: balance retest needed. If six still swings too much, cap the summed health and damage bonus at +15% each in `mods` (889).
2. **[high] Back silently throws away your relic changes.**
   Player sees: picks relics, taps Back, taps Start the match, and plays with the old set.
   Evidence: run: 3 of 6, tap Queen's Favour, "4 of 6", Back, reopen: "3 of 6" again; nothing in localStorage. Only `dkGo` (2827) saves; `dkBack` (2826) just calls `menu()`.
   Fix: call `saveLoadout(cls,load)` at the end of `toggle` (2794) and in the Clear handler. In `dkBack`, also `if(deckOk(cls,deck))saveDeck(cls,deck)`.
3. **[high] What a relic does is hidden until you scroll, and then your slots are gone.**
   Player sees: a row of coloured card tops with no names or effects.
   Evidence: first effect line starts at y=367 but the sticky footer starts at y=322 (844x390); 440 v 306 at 667x375; 367 v 361 at 932x430. Scrolled down to read, the slot row ends at y=-72. Slots show an 8px name only; the effect is in `title`, which touch cannot open.
   Fix: under `@media (max-height:520px)` hide the row not being edited: set `$("draft").dataset.tab=tab==="deck"?"deck":"relics"` in `draw`, then `#draft[data-tab=relics] .cx-load:has(#dkDeck),#draft[data-tab=deck] .cx-load:has(#dkSlots){display:none}`. Put the title and that one row on one line (`.cx-head{flex-wrap:nowrap}`). Not tried; audit 040 has a two-column alternative.
4. **[high] Tapping a seventh relic looks broken.**
   Player sees: nothing happens.
   Evidence: `#toast` held "You can bring 6 relics: take one out first" and was not hidden, but the element on top at that point was `#draft` (z-index 50; toast is auto). a54-seventh.png shows no message.
   Fix: `#toast{z-index:60}` (line 120). Also dim unpicked cards when full: in `draw`, if `!on&&load.length>=KC.loadout` add class `full` with `.tc.full{opacity:.6}`.
5. **[medium] Levels promise progress that does not exist.**
   Player sees: "Lv 1", an empty bar and "0/2" on every relic, forever.
   Evidence: `collection()` (870) says nothing writes it during play; no code adds copies. The level bonus (+25% of the boost per level, 889) is not explained, and the card's percent (2821) ignores the level, so a Lv 2 card would show the wrong number.
   Fix: remove `.tc-foot` from the template (2823) until copies can be earned. This also saves about 14px a card. If levels return, multiply the shown value by `1+.25*(c.lv-1)`.
6. **[medium] You never see the total, or any effect on your knights.**
   Player sees: six small percents to add up; the Cards tab still shows the old health and damage; the pause screen does not list relics.
   Evidence: On the Cards tab the first three knights read the same (55/5, 150/9, 180/11) with 3 commons and with six strong relics, because `cardInfo` (830) uses an old match or 1.0. In battle Full Pantry raises income 0.600 to 0.636, but `hud` prints `toFixed(1)`: "+0.6/s" both ways.
   Fix: after `dkN`, print a sum of `load` by stat, for example "+27% health, +25% damage". Reuse the `boostText` format. Show income with `toFixed(2)`. Add the same sum line to the pause screen.
7. **[low] Rarity and icons are unreliable guides.**
   Player sees: a common that beats a rare, and class relics that all share one picture.
   Evidence: Honeycomb Walls (common, +15% nest) beats Mud Mortar (rare, +12% nest); Night Chorus (rare, +8% attack speed) equals Swarm Buzz (common, +8%). Class relics all use the class shield (`art`, 2786); War Banner and Queen's Favour use the same heart as Royal Jelly. The rarity label is 9px; cream on Legendary gold is 2.4:1 and on Common grey 3.3:1.
   Fix: make Honeycomb Walls rare and Night Chorus common (labels only, no numbers). In `art`, show the first two stat glyphs for every relic; "Beetles only" already names the class. `.tc-rar{font-size:11px}` and `.r-legend .tc-rar,.r-common .tc-rar{color:var(--ink)}`.

## Working well
- Effects are plain numbers ("+12% health"), one per line, with no lore to decode.
- Rarity has a word as well as a colour, and picked cards get a tick plus a heavy border.
- Tapping a card keeps the scroll position (282 before and after), and class-only relics never appear for the wrong class.

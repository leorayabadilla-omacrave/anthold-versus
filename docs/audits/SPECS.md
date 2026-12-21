# ANTHOLD Versus: what 101 audits say to change

101 separate auditors looked at the game on 20-21 December 2026: 22 on characters, 19 on layout, 24 on UI,
16 on how it feels as a phone app and 20 on animation. Their reports are `audit-001.md` to `audit-101.md`.
They found 670 problems. One spec writer per area checked the claims against the code and wrote the exact edits
(`specs/characters.md`, `layout.md`, `ui.md`, `mobile.md`, `animation.md`: 125 specs, 76 dropped items with reasons).

This file merges the 125 into 62, because the areas often found the same thing. It is ranked by impact.
Each entry gives the problem, the change, where it goes and how to check it. The codes in brackets point to the
exact edits. All of it is in `versus.html` unless another file is named.
Results are in `DONE.md`.

## Decisions where the areas disagreed
- **Card height on phones.** UI asked for taller cards (dock 120 px), mobile for 86 px cards (dock 103 px), layout for
  a merge card that pokes out. The owner asked for slim cards, so: 86 px, one height always, role plus one ability line.
- **Where the floor is.** Layout moves the ground itself to where the feet are; animation and UI wanted each effect
  shifted by the lane offset. Moving the ground fixes all of them at once. The per-effect shifts are not needed.
- **Hit words.** Characters and animation each wrote a word list. One table is used, giving hit mark, word and sound.
- **Marks over knights.** Four areas designed bars. One function draws bars, roles, stars, chevrons and status last.
- **Deck screen on phones.** Layout's two-column version (deck left, cards right) beats a sticky header.
- **End card.** 1.8 s after the last blow, locked for 0.5 s more.
- **Knight sizes.** Nothing here makes a knight bigger. Merged and veteran knights shrink a little.

## Batch 1: the phone and the hand
| # | Problem | Change | Where | How to check |
|---|---|---|---|---|
| 1 | The battle runs unseen behind "turn your phone sideways", and that screen has no way out | The battle waits while upright and returns with a short count. The screen explains rotation lock and has Quit. Starting asks for full screen and sideways (LA-01, MO-02, MO-03, MO-04) | frame, startRound, goLandscape, #rotate, build-app.py | 390x844: the clock stands still; turning back counts down |
| 2 | Merge is a clipped 23 px sliver on small phones, and a pair makes the whole field jump 22 px | All phone cards 86 px high in every state; Merge gets most of the card; role and one ability line on each card (LA-02, LA-04, MO-05, UI-02) | phone CSS, cardInfo, renderHand | Dock height equal with and without a pair at 844, 740 and 667 |
| 3 | A second finger steals a drag; a rolling tap does nothing; a picked card cannot be put back; disasters fire on first touch | One finger owns the card; the knight lands when the finger lifts; tap the dock to put back; disasters aim first (MO-01, UI-07, UI-18) | input block, armCard | Real multi-touch run |
| 4 | Every message on the deck screen is invisible, and long ones vanish too soon | The message box moves out of the battle HUD, sits on top and stays longer for longer text (UI-01, LA-06) | #toast, toast | Full deck, tap a card: message shows |
| 5 | The last blow freezes the field, and Rematch pops up under a tapping thumb | The nest collapses, winners cheer, losers walk home, then a clear result card that is locked at first (AN-03, UI-12, LA-05) | endRound, frame, #rend | Win, loss, draw, crumble |
| 6 | No card is fully visible when the deck screen opens, and Back drops edits | Deck on the left, cards on the right; edits save; buttons 44 px (LA-07, UI-14, MO-11) | deckScreen, CSS | Whole cards on opening at 844, 740, 667 |
| 7 | Blocked cards look ready or do nothing without a word | They say why: food and seconds, army full, wait for Fight (UI-05, MO-13) | armCard, playCard, hud | Food 0, tap: "Need 5 food" |
| 8 | Quit ends the match on one tap; P cannot resume; the back gesture throws the match away | Quit asks twice; P and Esc toggle; back pauses (UI-13, LA-14, MO-09) | input block, pause | One tap never leaves |
| 9 | In the dossier the choose buttons are off screen, and the menu's Start plays another colony | Buttons in the top bar; one set of buttons (UI-16, LA-09) | dossier, CSS | 844 and 667: buttons visible |
| 10 | Pictures are encoded again on every tap (up to 0.3 s); empty nest layers and costly scaling every frame | Cache the pictures, skip empty layers, cheaper scaling, one bake at start (MO-06, MO-07, MO-16) | icon, bake, frame | Frame and tap time before and after |
| 11 | The font server can blank the screen for seconds, and a dead menu shows while loading | Fonts load without blocking; "Loading the knights" until ready (MO-08, MO-12) | head, #classes | Fonts blocked: still paints |
| 12 | Menus sit under the camera and the home bar | Safe-area padding on every page (LA-15, MO-10) | CSS | Test copy with fixed insets |
| 13 | First-match help teaches too little, at the wrong time, over the fighters' legs | New lines: food, merge when there is a pair, who beats whom; lower on the screen (UI-06, LA-08) | coach | Clear storage and play |
| 14 | It does not show whether Merge or Send 1 was picked | The picked half is outlined, the other dims; the ghost shows stars (UI-09, MO-14) | renderHand, CSS, drawOver | Tap one, then the other |
| 15 | Touch has no feel | Pressed cards, pick sound, short vibration that can be switched off (MO-14) | renderHand, sfx | Sound on touch-down |
| 16 | Browser gestures interfere: picture menus, pull to refresh, zoom | Block them in the game (MO-15) | input block, CSS | Long press a card |

## Batch 2: the battle can be read
| # | Problem | Change | Where | How to check |
|---|---|---|---|---|
| 17 | Knights that burn or are poisoned turn into pale statues | Only real blows flash (CH-01, AN-01) | hurt | Fire Ant fight keeps colours |
| 18 | Knights stand 40 units above the ground that nests, shockwaves and disasters use; on The Creek they walk in the water | Move the ground to the feet, on every arena (LA-03) | MAPS, LANE_DY, resize | Six arenas: feet, nests and rings on one line |
| 19 | Bodies cover health bars and role marks | Bars, role badges, stars, chevrons and status drawn last, outlined, spread apart (CH-02, CH-15, LA-12, UI-11) | draw, new drawMarks | Crowd still: bars whole |
| 20 | Blows burst on the ankles | Bursts and numbers at the chest of the drawn knight (AN-02, CH-05) | land, drawOver | Attack strips |
| 21 | Shots are dots from the boots, painted under the knights | They leave the weapon, are outlined, and land on the body. Flight time unchanged (AN-04, CH-05) | strike, drawOver | Archer strips |
| 22 | Knights queue half a field long; small ones vanish behind big ones; the two fronts overlap | Files three deep, small in front, a gap between the sides. Drawing only (LA-10, CH-06) | spread, dep, draw | Siege still; same fight results |
| 23 | Rings and bursts are hard to tell apart by side | Dark-edged rings, team-coloured bursts, facing mark (CH-10, UI-11, LA-22) | draw, drawOver | Mirror match |
| 24 | Free insects look the same on both sides and nobody explains them | Owner's colour, spaced apart, one message, a line in the help (CH-09) | bug drawing, spread | Both sides told apart |
| 25 | Knights melt into dark ground and plants | A light wash behind the fighters, painted once (LA-16) | bake | Six arenas, no seam |
| 26 | Nest bars: never reach zero, no warning when low | Bars finish, show percent, pulse and warn at 30% (UI-03, LA-17) | hud, hurtBase | Bar at 0 on the end |
| 27 | Overtime and crumble are one small line; both nests turn pale and rattle | Banners, ticks for the last ten seconds, one shudder a second (UI-04, AN-14, CH-11) | update, hurtBase | 3:00, 3:50, 4:00 |
| 28 | Food is hard to read | Clear gauge, bigger type, "-5" when spent, solid when full (UI-10) | food CSS, hud | Spend and fill |
| 29 | Disaster warnings mark the wrong ground, the title covers the nest bars, and nobody says what it did | Marks who will be hit, title during the warning, result after (UI-08, AN-15, LA-19) | drawStrike, disEngine | All eight, both sides |
| 30 | Numbers lie: armour, dodge and shields are ignored | Show health really lost, or MISS (UI-17, AN-08) | hurt, land | Log numbers against health |
| 31 | Knights appear out of nowhere | They drop in or step out of the nest (AN-12) | draw | Drop and nest strips |
| 32 | Pupae and cocoons are tiny, alike and show no damage | Bigger, owner ring, bar, time left, a puff at hatching (AN-13, CH-16) | draw, stepUnits | Beetle and Atlas |
| 33 | Weak contrast in small type | Darker red, outlined countdown, clearer deck headers (UI-15) | CSS, drawOver | Countdown on Creek |

## Batch 3: movement and fighting
| # | Problem | Change | Where | How to check |
|---|---|---|---|---|
| 34 | Knights slide with planted feet after a fight | Feet start and stop with the body (AN-05) | gait, spread | Slide under 15 units |
| 35 | Every knight shouts CHOMP!, and specials on a nest show nothing | One table of hit mark, word and sound per weapon; specials burst on nests too (CH-08, AN-06, AN-19) | land, sfx | No CHOMP! from a blade |
| 36 | Shake is the same for everything and never fades | It fits the event, fades, is rarer, and can be switched off (AN-07) | draw, pause page | Log it over a quake |
| 37 | Two in three blows get no reaction, and pushes teleport | Flinch while attacking; pushes slide (AN-08) | fightSprite, strike | Rhino charge |
| 38 | Flyers hit walkers from far above and jolt upward | They come down to the target and climb smoothly; they use the empty sky (AN-11, LA-11, LA-13) | tween, posY | Bee against Rhino |
| 39 | Deaths fall through the floor, silently | They land with dust, sound and weight, under the living (AN-16) | cosmetics, draw | Death strips |
| 40 | The blade arrives after the damage; stunned swings freeze in the air | Blade and damage together; swings come down (AN-17) | bigArm, gait | Tip height at the blow |
| 41 | Gunners do not aim; the Bombardier sprays from its boots | Aim, one kick, spray from the muzzle (AN-18) | poseBig, land | Strips |
| 42 | Specials look alike and are silent | Hop by weapon, charge sound, own hit sound (AN-19, MO-20) | fightSprite, sfx | Strips and sound log |
| 43 | Heavy knights walk light | Weight from size as well as health, dust by arena (AN-21) | poseBig, gait | Rhino against Worker |
| 44 | Flyers land stiff and beat one wing speed | Bent knees, lean by speed, own beat (AN-23, CH-12) | gait, fightSprite | Landing strip |
| 45 | Scorpion tails hang behind and sting backwards | Tails arc over and stab forward (CH-12) | poseBig | Emperor strip |
| 46 | Cards and pages snap; merging looks like a single card | Short motion, "Merged!" moment (AN-20) | CSS, playCard | Merge a pair |
| 47 | The arena is a still picture; idle knights barely breathe | Drifting motes, flags, breath, scarves (AN-24, AN-25) | draw, poseBig | Two stills a second apart |
| 48 | An order during "Get ready" is lost | It goes in on Fight (AN-10) | playCard, update | Drop with 2 s left |

## Batch 4: the knights themselves
| # | Problem | Change | Where | How to check |
|---|---|---|---|---|
| 49 | Flyers and the Major swap to side pictures without wings, weapons or shield | They keep their approved body (CH-03) | WALK_SIDE | March strips |
| 50 | Portraits are cropped to a head or a corner | Whole knight in every card (CH-04) | icon, CSS | Deck and hand |
| 51 | The Dung Beetle has two balls | Remove the old one (CH-07, AN-22) | draw | Walk strip |
| 52 | Merged and veteran knights outgrow the Emperor | Smaller steps: at most 1.22 times (CH-14) | draw | Line-up |
| 53 | Belts stretch in the walk; two look-alikes; light knights outweigh tanks | Belt fix; four knights drawn a little smaller (CH-17, CH-23) | sideBend, ANIM_PNG | Line-up |
| 54 | Text is wrong: "cheapest", "slowest", "four times" | True words; dossier shows real values (CH-13, UI-24) | CLASSES, SP, dossier | Read against numbers |
| 55 | Torn wings, stump arms, black Flies, colours that change when a fight starts | Re-export the art from the approved sheets (CH-18, CH-19, CH-20, CH-21) | tools/rig | Side by side with knights/final |
| 56 | The Major's shield, the termite wall and Wildfire look unfinished | Crest on the shield, a real wall, flames at the boots (CH-22) | draw | Stills |

## Batch 5: menus, sound, extras
| # | Problem | Change | Where | How to check |
|---|---|---|---|---|
| 57 | The menu forgets you, names split, the bot levels are not explained | Remembers the colony; one row; says what the level does (UI-22, LA-18) | menu | Reload |
| 58 | How to play has wrong facts and is only inside a match | Eight short true rules, also in the menu (UI-19) | #pause | No scrolling at 844 and 667 |
| 59 | Refresh throws away a pair; Auto comes back unannounced; relic totals are hidden | Refresh asks first, Auto says so, relic totals shown (UI-20, UI-21, UI-23) | refreshHand, setAuto, deckScreen | Each once |
| 60 | Sound is quiet on phones; the tune repeats every 10 s | Limiter and more volume, varied tune, music switch (MO-20, MO-21) | audio | Four passes differ |
| 61 | The screen can lock mid-match, memory grows, the icon is a real ant | Wake lock, memory freed, knight icon, clean updates (MO-17, MO-19, MO-23) | startRound, build-app.py | Four matches in a row |
| 62 | Keyboard and screen-reader gaps; tablets; upright menus | Focus kept, labels, 44 px tablet buttons (UI-25, LA-21, LA-23, LA-24) | menus | Keys only |

## Left out
The 76 items dropped by the spec writers are listed at the end of each area file. On top of those:
- **Thrown weapons at their documented range (CH-25)** and **a deeper drop zone (LA-25)**: these change who wins, not how
  the game looks or feels. Only worth trying after everything above is stable, and only if balance holds.
- **Online play (AN-09, MO-18)**: online is hidden in the menu today, and cannot be tested on one device.
- **Pausing when the window loses focus**, **making the Bombardier bigger**, **taller phone cards**: against a rule or an owner decision.

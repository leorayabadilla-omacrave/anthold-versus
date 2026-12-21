# Audit 081: Sound on phones (unlock, mute, loudness, clutter, looping)

## What I looked at
- code.html 166, 500, 537, 549, 575 (sound buttons), 1132-1168 (hits, specials), 1497-1501 (hit sound), 3551-3556 (pause, toggle), 3618-3626 (online), 3723-3837 (all sound code). Image: battle-30s.png.
- Two headless runs, ants against flies, both on auto, 61 to 100+ s of battle rendered to audio. "Phone level" means the same audio through a filter that cuts sound below 450 Hz, a rough stand-in for a small phone speaker. No real phone was used, so nothing here was heard on a device, and the unlock and mute switch points come from code and known browser rules.

## Problems, worst first

### 1. [high] An online phone player cannot mute during a match
On phones the dock's Sound button is hidden (lines 166 and 500: `#sndBtn{display:none}`) and the only other in-match switch is on the pause screen. Online, `pause()` only shows "An online match can't be paused" (line 3551). The M key does not exist on a phone.
Fix: in `pause()`, for `M.online` call `show("pause")` without changing `state`, with the title "Menu", and let `resume` call `show(null)`. Smaller option: when `M.online`, make the Pause button read "Sound on / Sound off" and call `setSound(!soundOn)`.

### 2. [high] The battle tune repeats every 9.6 seconds
`MARCH` is 48 steps at 300 a minute (0.2 s each) = 9.6 s. A full 4:00 round plays it 25 times with the same notes, drums and volume. The only changes are after time runs out (15% faster, a horn, a cymbal). The menu tune `HALL` repeats every 24 s.
Fix in `music()`: `const pass=(mStep/48|0)%4` for battle. Pass 0: as now. Pass 1: `recorder` an octave up instead of `fiddle`. Pass 2: no tune, only drums, bass and drone. Pass 3: fiddle plus the existing horn line, not only in overtime. The loop becomes 38 s with a rest in it, and no new notes are needed.

### 3. [high] Nest hits almost vanish on a phone speaker
Peak levels, full range then phone level: nest hit -19 then -39 dB; plain bite -26 then -28 dB. So the most important sound in the game drops 20 dB and ends 11 dB below a common bite. Card drop (-24 then -36), quake (-15 then -29) and thunder (-20 then -32) suffer too. The causes are low notes (nest 95 to 42 Hz, quake 48 to 30 Hz). Your nest and the enemy nest also use one sound; only left/right differs.
Fix in `sfx` case "nest": keep the thump and add `tone(620,.14,{type:"square",to:300,vol:.3,pan,cut:2600})` and `hiss(.09,{f:1500,q:1.2,vol:.3,pan})`. Pass `team` from `hurtBase` and use 440 instead of 620 for your own nest. Add a 500 to 900 Hz layer to "hatch", "quake" and "thunder" the same way.

### 4. [medium] The whole game is quiet, with no limiter to let it be louder
Busy 30 s windows peak at only -10 to -12 dBFS and average about -30 to -35 dB RMS; at phone level the average is about -42 to -46. No sample clipped. There is no compressor in the file, so simply raising the volume risks harsh clipping on stacked rallies and disasters.
Fix in `audioInit`: put a `createDynamicsCompressor()` between `OUT` and `AC.destination` (threshold -14, knee 6, ratio 12, attack .003, release .15) and raise `OUT.gain` from .75 to 1.8, in both `audioInit` and `setSound`. Check by ear on one phone.

### 5. [medium] Specials sound like any other hit, and can be dropped
Every 4th swing is a special, with gold flash and a shouted word, but `sfx("hit")` never reads the `sp:true` flag set on line 1165. It only gets the "big" volume, which any hit of 18+ damage also gets (+4 dB measured). The 0.035 s gap keeps whichever hit comes first, so a special landing just after a bite is silent. Measured with about 13 units on the field: 13.5 hits a second, and 46 frames in 30 s with two or more hits at once. A "cast" sound exists on line 3784 but nothing calls it.
Fix: in `cosmetics()` sort new hits with `sp` first. In `sfx`, for hits with `o.sp`, use a separate gap key ("sp", .15 s) and add `tone(760,.18,{type:"triangle",to:380,vol:.3,pan})`. Raise the ordinary hit gap from .035 to .07 to thin the crowd. Sound only, no combat numbers.

### 6. [medium] One switch for music and effects
All three buttons call `setSound`, which turns everything off. A player tired of the tune, or playing their own music, must also lose the countdown, disaster warning and nest hits.
Fix: a "Music on/off" button beside `sndPause` and `sndMenu`, saved as `anthold-music`. In `music()` treat it as mode "off" when false. `MUS` and `FX` are already separate channels.

### 7. [low] Sound can stay off after a call or app switch, or with the mute switch on
`audioInit` wakes sound on `pointerdown`, `keydown` and button clicks. For touch, browsers count the finger lifting as permission, not the finger landing. Menus are safe because buttons click, but an online match does not pause, so dragging cards onto the field may never wake it. Separately, an iPhone on silent normally mutes this kind of sound while the button still says "Sound on".
Fix: `addEventListener("pointerup",audioInit)` and the same for `touchend`. Set `if(navigator.audioSession)navigator.audioSession.type="ambient"` so silent mode and the player's own music are respected on purpose, and add "Phone on silent? Turn it up to hear the game" to the pause screen. Not tested on a device.

## Working well
- Everything is synthesized: nothing to download, and no late-loading sounds.
- Sound is suspended when the app is hidden, music stops on pause, and the choice is remembered.
- Hits are pitched at random, differ by weapon, and enemy hits are quieter. The mix never clipped, with at most 27 voices at once.

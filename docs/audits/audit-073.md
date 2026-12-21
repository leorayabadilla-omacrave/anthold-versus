# Audit 073: the installed app (manifest, icons, theme colours, start-up look, name, categories)

## What I looked at
- `app/manifest.webmanifest`, `app/sw.js`, `build-app.py`, the head of `app/index.html`, and git history of the manifest.
- `app/icon-180.png`, `icon-192.png`, `icon-512.png`. I measured the 512 icon against the maskable safe circle (radius 204.8 px of 512), and viewed it cropped to that circle and at 48 px.
- `knights/final/ants-knight.jpg`; shots `menu.png` and `size-390x844-menu.png`.
- code.html lines 1-20, 493-495, 1526-1540, 2851, 3490-3495.
- One headless run of the built app at 844x390, 4x slower CPU: font stylesheet blocked, then delayed 3 s (KIT\tmp\audit-073.js).
- Not tested: a real phone install. Android and iOS behaviour below is from how those systems work, not a device test.

## Problems, worst first

### 1. [high] The app no longer opens or locks sideways
- **Player sees:** open the app upright, get an upright menu, press Start, then get the "Turn your phone sideways" screen. With auto-rotate off, turning the phone does nothing and the match cannot be seen.
- **Evidence:** the manifest says `"orientation": "any"`. Commit 1967257 changed it from `landscape` for the portrait-play layout; that layout was reverted in 372831f, but this value was not. The backup is also dead: `goLandscape()` (3490) is only called from `draftScreen()` (3495). Start, `quickStart()` (2851), goes straight to `startRound()`. `endRound` hard-codes `done=true` (1529), so the only live route to `draftScreen()` is online play (3614), which the app hides.
- **Fix:** in `build-app.py` set `"orientation": "landscape"`. In `quickStart()` call `goLandscape();` right after the `if(!pickCls)return;` check, while the tap still counts. Keep the turn-sideways screen for iPhones, which ignore both. Rebuild, then test on Android with auto-rotate off.

### 2. [high] The icon is a different game
- **Player sees:** a realistic six-legged ant on a green-grey mound. Nothing says knights, and it does not match the menu that opens.
- **Evidence:** `icon-512.png` against `ants-knight.jpg` and `menu.png`. The icon corner is rgb(119,127,106), drab green; the game is paper #ebe2c0, ink #17110e and ember #cf3d26. All three icon sizes use the old picture. At 48 px the ant is a small dark smudge with thin legs.
- **Fix:** redraw all three from existing approved art: the ant knight's helmet and shoulders cropped from `ants-knight.jpg`, or `sigils/ants-sigil.png` (220x270) if the helmet is too soft when enlarged. Use a flat #ebe2c0 or #cf3d26 background. No new art needed.

### 3. [medium] The one "any maskable" icon does neither job well
- **Player sees:** on round Android icons, one antenna and the feet are cut off.
- **Evidence:** 534 dark ant pixels fall outside the safe circle. The antenna runs to x=0; the front foot reaches y=486 (safe limit 461). The body and head stay inside, so it is untidy, not broken. The 192 icon has no maskable version.
- **Fix:** export a separate `icon-maskable-512.png` with the whole subject inside the centre 80% circle (410 px) and a flat background to every edge. In `build-app.py` list it with `"purpose": "maskable"`, and give the current 512 entry `"purpose": "any"`. Add the new file to the `addAll` list in the `sw.js` template.

### 4. [medium] A slow font server leaves an empty screen at first launch
- **Player sees:** nothing drawn after the splash until Google's font stylesheet answers or fails.
- **Evidence:** first paint was 168 ms with the font request blocked, and 3,100 ms with it delayed 3 s. The cause is the plain `<link rel="stylesheet">` to fonts.googleapis.com on line 7 of `versus.html`. `sw.js` does not pre-cache it, and each new build deletes the old cache, so it can return after an update.
- **Fix:** add `media="print" onload="this.media='all'"` to that link. `display=swap` is already in the URL, so the text changes to the real font when it arrives. Then check canvas text drawn before the swap. Bundling the fonts in the file would also work, but is a bigger change.

### 5. [low] The manifest is only the bare minimum
- **Player sees:** a plain Android install prompt with no description or pictures.
- **Evidence:** the file has no `id`, `description`, `lang`, `categories` or `screenshots`. Without `id`, identity comes from `start_url`, so changing that later could create a second app.
- **Fix:** in `build-app.py` add `"id": "./"`, `"lang": "en"`, `"categories": ["games"]`, `"description": "Pick a colony of insect knights and break the enemy nest in a four-minute battle."`, and two landscape `screenshots` (844x390 at dpr 2 = 1688x780, `"form_factor": "narrow"`), a menu and a battle. Leave screenshots out of the offline cache.

### 6. [low] iPhone status text is likely to be hard to read when upright
- **Player sees:** white clock and battery on cream at the top of the upright menu. iPhones hide the bar when sideways.
- **Evidence:** `build-app.py` sets `black-translucent`, which draws white text over the page. White on #ebe2c0 is about 1.3:1. Not checked on a device.
- **Fix:** change `content="black-translucent"` to `content="default"` in `build-app.py`. Check on an iPhone that the sideways layout still fills the screen; if it does not, keep the current value.

## Working well
- The splash background, theme colour and page colour are all #ebe2c0, so there is no colour flash between splash and menu.
- The short name "Anthold" is 7 letters and fits under an icon. `display: fullscreen` suits the game.
- The icons are opaque, square and the right sizes, including 180 px for iPhones.

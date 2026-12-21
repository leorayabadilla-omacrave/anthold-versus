# Audit 074: Service worker and offline (updates, caching, first load, new version mid-match)

## What I looked at
- `build-app.py` (whole file), `app/sw.js`, `app/manifest.webmanifest`, the head and tail of `app/index.html`, `code.html` 1-12, 553-600, 3738-3742, 3836-3878.
- Three headless runs at 844x390 with the real `app/` files served to a pretend https site inside the page tool: first visit, offline after one visit, offline after two, a new build arriving during a match, next launch with a slow font server, and a half-downloaded page.
- Limit: the tool could not intercept the browser's own update check, so I delivered "build 2" by registering `sw.js?b=2`. Install, activate and claim then ran the real code. No live address for the app is given in the repo, so hosting headers are not measured.

## Problems, worst first
1. **[high] After every update, a slow connection gives a blank screen even though the game is already on the phone.**
   Evidence: `code.html:7` loads Google Fonts with a render-blocking stylesheet, and `sw.js` line 3 deletes the old cache, fonts included. With build 2 installed and the font host stalled for 8 s, first paint came at 8,356 ms. With the fonts still cached it was 232 ms. On a train or weak Wi-Fi the wait lasts until the request fails.
   Fix: in `build-app.py`, save the four Latin woff2 files into `app/` (Barlow Condensed 500/600/700 about 15 KB each, Rubik Dirt 310 KB), replace the Google `<link>` in `src` with `@font-face` rules using `font-display:swap`, and add the four files to the `addAll` list. This also fixes problem 2. Keep `versus.html` as it is.

2. **[medium] Offline after a single visit, or after an update, the game loses its fonts.**
   Evidence: after one online visit the cache held only 4 files and no fonts, because the page asks for them before the service worker is in control. The offline relaunch loaded 0 web fonts: the title, buttons and names fell back to Impact and Arial Narrow and the menu buttons changed width. After a second online visit all 3 fonts in use loaded offline.
   Caveat: a real phone may still have them in its ordinary browser cache; the game does not guarantee it.
   Fix: same as problem 1.

3. **[medium] Players keep playing the old version and nobody can tell.**
   Evidence: build 2 was fully installed during a match, yet the page stayed on build 1 until the next full launch. Nothing listens for `controllerchange`, nothing calls `registration.update()`, and no screen shows a build number. An installed app that is only sent to the background can stay old for days, so testers may report bugs already fixed.
   Fix: in the `tail` string of `build-app.py`: (a) if the page already had a controller, on `controllerchange` add an "Update ready" button to `#menu .foot` that calls `location.reload()`; (b) on `visibilitychange` to visible while `state==="menu"`, call `reg.update()`; (c) add a small build label (date and time, 12 px) to the pause screen's rules. Do not use `toast()`: it sits inside `#hud`, which is hidden on the menu. Never reload by itself during a match.

4. **[medium] An update can store the OLD game under the NEW cache name and stay stuck until the next build.**
   Evidence: `sw.js` line 2 uses `addAll(["index.html",...])` with plain names, which is allowed to answer from the browser's ordinary cache. The later fetch rule is cache-first, so a stale copy is never rechecked. Builds here are close together (commits at 23:10 and 23:43 on 20 Dec), so a host that caches pages for a while can trigger it. Found by reading the code; not reproduced.
   Fix: `c.addAll([...].map(u=>new Request(u,{cache:"no-cache"})))`. Unchanged files then cost only a quick check on hosts that send ETags.

5. **[medium] The first visit looks broken while the art downloads.**
   Evidence: the page is 7,476,605 bytes, 5,453,470 gzipped: about 4 s at 10 Mbit/s, 15 s at 3 Mbit/s. Only the first 73 KB comes before the script. Cut there, the screen shows the title, a dead "Sound on", greyed "My deck" and "Start the match", and no colonies or loading message.
   Fix: put `<p id="boot">Loading the knights...</p>` inside `#classes` in the HTML (`menu()` at line 2870 already clears that grid), styled `grid-column:1/-1;font:600 16px var(--body)`. No progress bar needed.

6. **[low] Rebuilding without a change makes every phone download 5.4 MB again.**
   Evidence: `C="anthold-{int(time.time())}"` changes on every run of `build-app.py`, even with identical content.
   Fix: name the cache from the content: `hashlib.sha1((head+src+tail).encode()).hexdigest()[:10]`, adding the bytes of the manifest, icons and fonts to the hash. A stamp from problem 3 must then use this hash, or the commit date, not the clock.

7. **[low] Cleaning up can delete another site's offline files.**
   Evidence: `sw.js` line 3 deletes every cache whose name is not `C`. Caches are shared across one web address, so another project on the same host would lose its files.
   Fix: `ks.filter(k=>k.startsWith("anthold-")&&k!==C)`.

## Working well
- A new version mid-match is safe: build 2 installed and took control while the match clock ran on to 4.4 s, with no reload and no error. The art is all in the one page, so old and new files cannot mix.
- Offline play works after one visit: the menu and all 8 colony pictures appear with no network.
- The page is stored once as `index.html`, so the 7.5 MB is not kept twice. Keep the single-file, cache-first approach.

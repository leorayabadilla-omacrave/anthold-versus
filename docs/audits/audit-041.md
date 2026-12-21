# Audit 041: Pause, end and dossier screen layout on phones

## What I looked at
- Images: pause, end-win, dossier. Code: code.html 123-160, 179-265, 489, 521, 564-586, 1526-1541, 2762, 2870-2896, 3551-3557.
- Run 1 (touch): measured all three screens at 568x320, 667x375, 740x360, 844x390, 932x430. Run 2: real taps on a card while a match ended, a tap on Quit, and a trial of the CSS below at 568, 667 and 844 wide. Emulated phone, not a real one.

## Problems, worst first
### 1. [high] The end card appears under the player's thumb and starts a new match
- Player sees: they are tapping cards as the nest falls, and suddenly a new match is running. The result is never read.
- Evidence: Rematch sits at x142-338, y298-350 at 844x390, on top of card 1 (x116-284, y285-385) and part of card 2. Menu sits on card 2. The same overlap exists at 667 and 568. I tapped card 1 about every 0.13 s through a win: the end card came up after 1.2 s, and by my next check a new match was at 0:00.
- Fix: in endRound() (line 1540) replace the timeout body with `if(state!=="rend")return;const b=[$("rAgain"),$("rGo")];b.forEach(x=>x.disabled=true);show("rend");setTimeout(()=>b.forEach(x=>x.disabled=false),700);`. Keep the buttons looking normal while they are locked: `#rend button:disabled{opacity:1}`.

### 2. [high] The dossier's main buttons are off the screen on every phone
- Player sees: a page of art and stats, with no sign that they can choose or start from here.
- Evidence: "Choose" and "Choose and start" show 0 px on opening at all five sizes. They start at y=503 on a 390 px screen and y=783 on a 375 px one. Reaching them takes 262 px of scrolling at 844 wide, 597 px at 667 and 710 px at 568. Previous/Next jumps back to the top, so comparing colonies means scrolling again each time.
- Fix, in the max-height:520px block at line 489: `#clsInfo .dr>.row{position:sticky;bottom:-8px;z-index:2;background:var(--bone);padding:8px 0}#clsInfo .dr>.row button{min-height:44px;white-space:nowrap}#clsInfo .nav{position:sticky;top:-8px;z-index:3;background:var(--bone);padding:4px 0}#clsInfo .nav .tag{display:none}#clsInfo .nav button{min-height:40px}`. Needs fix 3 to work on narrow phones. Tried together: both buttons fully visible on opening at 844, 667 and 568.

### 3. [high] On phones 760 px wide or less, the dossier opens with no knights in view, then scrolls inside a scroll
- Player sees: "Meet the knights" opens one huge, cropped picture. The knights are a screen lower, in a small box that scrolls separately.
- Evidence: line 228 drops to one column at max-width 760. The roster then starts at y=547 on 360 and 375 px screens, so 0 of 5 knights show. Line 259 also caps the roster at 230 px while it holds 358-385 px, so even at 844 only 3 of 5 show and a swipe there moves the inner list, not the page.
- Fix, same block: `#clsInfo .dz{grid-template-columns:minmax(0,1fr) minmax(0,1.2fr)}#clsInfo .roster{max-height:none;overflow:visible}`. Tried: roster beside the art at 667 and 568, one scroll only. Text is tight at 568 but readable.

### 4. [medium] The dossier highlights the wrong button and repeats the menu's
- Player sees: a big red "Chosen" that only goes back, beside a small black "Choose and start". Scrolled down, a second big red "Start the match" and a "Meet the knights" button (which reopens this page) also appear.
- Evidence: line 2893 always gives class `go` to ciPick. "Meet the knights" always opens the chosen colony, so the first state is always "Chosen". Image: tmp/a041-667-dosb.png.
- Fix: in dossier() move `class="go"` from ciPick to ciStart and label it "Start battle"; show "Keep" or "Choose <name>" on ciPick. Add `#menu .page:has(#clsInfo:not([hidden])) :is(.sum,.foot){display:none}`.

### 5. [medium] One tap on Quit throws the match away, and it sits next to Sound
- Player sees: a slip while muting ends the match, with no way back.
- Evidence: Sound on is 97x34 px and Quit match 109x34 px, 10 px apart. One tap on Quit went straight to the menu with the match gone (line 3557 calls menu()).
- Fix: `#pause .row button{min-height:44px}#pQuit{margin-left:auto}`. Make pQuit take two taps: the first sets the text to "Tap again to quit" for 2.5 s, the second calls menu(). Reset the text in pause(). Leave the desktop quitBtn alone.

### 6. [medium] Resume can scroll away, and the pause screen reopens where it was left
- Player sees: after reading the help, the next pause opens on rules with Resume cut or missing.
- Evidence: pause content is 435-450 px tall on 320-430 px screens. After scrolling down, resuming and pausing again, Resume showed 0 of 52 px at 568x320 and 44 of 52 at 740x360. At 844 and 667 it stayed whole.
- Fix: in show() (line 2762) add `if(id)$(id).scrollTop=0;`. In the 520px block: `#pause .page{max-width:820px}#pause .rules{columns:2;column-gap:22px}#pause .rules h2{column-span:all}#pause .rules p{break-inside:avoid;line-height:1.3;margin-bottom:6px}#pause .row{position:sticky;top:-8px;z-index:1;background:var(--bone);padding:4px 0}`. Tried: the whole pause screen fits at 844x390 and 667x375 with no scrolling and the same 14 px text.

### 7. [low] The dossier's back button can sit under the notch
- Player sees: on a notched phone held sideways, the left end of "All classes" may be hidden.
- Evidence: the page asks to draw under the notch (viewport-fit=cover, line 4). The dock uses the side insets (line 154) but .overlay (line 159) has a flat 8 px. The back button starts at x=38; side insets on notched iPhones are about 47-59 px. Worked out from the code, not seen on a device.
- Fix: line 159 `.overlay{padding:8px max(8px,env(safe-area-inset-right,0px)) 8px max(8px,env(safe-area-inset-left,0px))}`. Do this before widening the pause card.

## Working well
- The end card fits with no scrolling at all five sizes, and result, score, then Rematch is the right order.
- Resume (180x52) and Rematch (196x52) are big, red and clearly first on their screens.
- Pause comes on by itself when the player leaves the app, and first opens with Resume at the top.

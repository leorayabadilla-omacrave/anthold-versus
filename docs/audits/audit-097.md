# Audit 097: UI motion (card deal, press, merge, banner, overlays, menus)

## What I looked at
- code.html: 17-19, 67, 97-99, 120, 171-187, 232, 252-253, 319, 409-442, 483-485 (motion CSS); 814-818, 838-849 (deal, refresh, play); 1498-1530 (cosmetics, update, endRound); 2494-2504 (nest draw); 2732 (countdown); 2762-2900 (show, toast, hand, deck, hud, menu, dossier); 3850-3880 (frame).
- Images: win-moment, battle-merge-hand, plus my own shot 0.7 s after a nest broke (KIT\tmp\a097-end600.png).
- Two live runs at 844x390 (KIT\tmp\audit-097.js, audit-097b.js) that listed every running UI animation on each screen and the real card position on hover, press and drag. Mouse input only, on this PC, not on a real phone.

## Problems, worst first

### 1. [high] The winning moment freezes on a broken-looking frame
- Sees: the last hit lands, then for 1.2 s the rubble stays washed-out white and trembling, dust hangs in the air, falling bodies stop, and the beaten nest's health bar still looks almost full.
- Evidence: endRound() (1527) sets state="rend", but update() and hud() only run in "play". In my shot the enemy nest is rubble while the bar reads 1843 of 1900. Match time stayed at 12.27 s for over 2 s. 20 dust puffs with a 30-tick life (0.5 s) were all still there after 0.9 s. b.flash only counts down in stepBases (1259), so it stays above 5 and lines 2497 and 2504 keep shaking and whitening the nest. Any screen shake left over would never end either.
- Fix: in frame() (3854), let the leftovers play out. After the "play" line add `else if(state==="rend"&&R){let n=0;while(acc>=DT&&n++<4){cosmetics();for(const b of R.bases)if(b.flash>0)b.flash--;if(R.shakeT>0)R.shakeT--;acc-=DT;}}`. In hud() change the guard to also allow state "rend". In endRound() add `R.shakeT=20` and about 24 dust puffs at the broken nest (same R.puffs shape as playCard, life 40). No combat numbers change.

### 2. [medium] The result card and the pause card snap in with no motion
- Sees: "Your colony wins the war!" is suddenly just there, with the same weight as any menu. Pause also cuts in and out.
- Evidence: the live list showed no animation on #rend .page or #pause .page. The deck page has pop .3s and the dossier .28s. Only `#draft .page` (232) is given one.
- Fix (CSS): `#pause .page{animation:pop .16s cubic-bezier(.2,.8,.2,1)}` and `#rend .page{animation:pop .3s cubic-bezier(.2,.8,.2,1)}`. Add both to the reduced-motion rule at 253. Leave closing instant so Resume stays quick. Adding pop to pause was tested and it runs.

### 3. [medium] Merging has no moment of its own
- Sees: the game's special move (two cards into one stronger knight) looks like playing one card. The knight is simply there, 15% bigger, with a line of text.
- Evidence: a live merge sent from the nest added 0 effects, 0 dust puffs, 0 callout words and 0 shake. Dropped on the field it gets the same 12 puffs and shake 4 as a single card (844). In the hand both cards vanish at once. The sound is the ordinary "hatch".
- Fix: in playCard(), when n>1, after spawn use the spawned knight u: `R.waves.push({x:u.x,team,t:0})` (the ring already in drawOver, about 0.7 s) and `R.pops.push({n:"Merged!",word:1,x:u.x,y:posY(u)-70,t:R.t,team})` (the gold callout specials use). Also play sfx("vet",{x:u.x,team}), which exists. Do it for both sides so an enemy merge is readable. Looks only.

### 4. [medium] The food and rule messages appear without motion, and repeats show nothing
- Sees: tap an action you can't afford twice and the second tap changes nothing on screen.
- Evidence: toast() (2764) only sets text and unhides; the live list showed no toast animation. A repeated message within 2.6 s is identical text, so only the hidden timer restarts.
- Fix: add `@keyframes toastIn{from{opacity:0;transform:translate(-50%,-8px)}}` and `#toast{animation:toastIn .16s cubic-bezier(.2,.8,.2,1)}`, off for reduced motion. In toast(), restart it the way disIntro does: `el.style.animation="none";void el.offsetWidth;el.style.animation="";`.

### 5. [medium] A slot refilled with the same knight doesn't deal in
- Sees: you play a Worker and the slot looks as if the card never left. For 0.25 s another tap is ignored with no message.
- Evidence: renderHand() (2775) adds "deal" only if the card's name changed. Forcing the same refill left the class as plain "card hc". A second play was refused and no toast showed (lockT, 841). Over 4,000 random single plays per colony with default decks this happened 3.4% (ants) to 10.7% (bees) of the time.
- Fix: in playCard(), before renderHand(), clear the dealt slots: `if(team===0)for(const j of dealt)(renderHand.prev||[])[j]=null;` (inside the block where `dealt` exists). In refreshHand(), for team 0, set `renderHand.prev=[]` before renderHand().

### 6. [low] Freshly dealt cards don't move when pressed or hovered
- Sees: a new card feels dead under the finger; after any redraw the same card presses normally.
- Evidence: .hc.deal (427) uses fill mode "both", so the finished animation keeps holding `transform:none`. Measured: dealt card 0 px on hover and on press; older card -3 px and +1 px.
- Fix: delete the word `both` from line 427. Tested: hover -3 px and press +1 px come back.

### 7. [low] Refresh swaps all three cards in one block
- Sees: paying a food for a new hand reads as a flicker, not a deal.
- Evidence: all changed cards start the same .24 s animation with no delay.
- Fix: `#dock #units .hc.deal:nth-child(2){animation-delay:.05s}` and `:nth-child(3){animation-delay:.1s}`, with fill mode `backwards` in place of `both` (this also keeps fix 6). Total .34 s; cards stay tappable throughout.

## Working well
- The disaster banner: a 1.6 s slash and slam that clears itself, coloured by side, and still under reduced motion.
- Speeds and curves are sensible: press .08-.12 s, deal .24 s, pages .28-.30 s, mostly ease-out. Nothing makes the player wait.
- Dragging a card only switches a class instead of rebuilding the hand, so the finger never loses it.

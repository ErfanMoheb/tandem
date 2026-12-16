# Tandem's overlay, second version: every state

Boards: not published. Where a board and this file differ,
this file wins. Everything not mentioned here stays as in `spec.md` (tokens, pointer, outline, tag,
drawings, words). All sizes are points, all times seconds.

## Why a second version

The owner used it for real on 16 Dec and said the overlay "covers the window: I can't see what is
behind it". The session log shows why, and none of it was in the boards of the first version:

1. **It hangs where the work is.** The strip is 440 wide, opaque, up to 3 lines plus a step row
   (about 120 tall), at the top centre. With four windows tiled in the corners the front window does
   not span the strip, so the rail falls back to the menu bar and the strip lies across the tab bars
   and address bars of both top windows. The QA rule "no state covers a tab" fails by design.
2. **It is up most of the time.** Long rambling sentences keep three lines open for as long as the
   person talks; answers came every few seconds, were 100 to 170 characters long (five lines,
   up to 15 s), and arrived while the next sentence was already being spoken.
   The examples on the boards are invented; none is taken from the log.
3. **It sits on Tandem's own drawings.** The planner put its countdown at the top centre and the
   scoreboard at the top right: exactly where the strip hangs. Name tags go above heads, near the
   top of the camera picture.
4. **Voice-played games flash it.** 2048 by voice is one word a second; each word opened the strip
   and each move came back as an answer ("done (moves)").
5. **The first version only moved for the mouse.** Folding when the pointer comes within 20 helps
   the hand, not the eye: while you talk you are looking, not pointing.
6. **Nothing reaches a recording.** The whole overlay is left out of captures, including the
   scoreboard and name tags that were drawn on purpose for someone else to see.
7. **A yes was lost to an unrelated sentence.** A request that arrived two seconds after the yes
   card was taken as a "no". That is a conductor bug, but the card must also show what it heard and
   keep waiting.

## What we learned elsewhere

| Product | What it does about not covering your work | Taken |
| --- | --- | --- |
| Freefall (open source Skydive alternative, github.com/walidboulanouar/freefall) | No fixed panel. A 28 pt companion follows your pointer and flies to targets. Speech and replies go in a bubble beside it: 240 wide, 4 lines, 13.5 pt, flips side at screen edges, fades 3 s + 0.04 s a word after it finishes. Words on the overlay are capped at 40 characters; the full text lives in the menu-bar popover. Confirm is a small countdown pill under the companion; hovering pauses it. The overlay ignores the mouse except over the pill and is left out of captures unless switched on. | Cap what is on the screen and keep the long text one deliberate step away. Pause on hover. Not taken: a companion moving beside your pointer all the time, a countdown on a yes. |
| OpenAI Skydive (launch coverage; I did not watch the video) | A small floating orb labelled Listening / Working, its own cursor, drawings on the screen (a circle where to click, a scoreboard over Photo Booth), a stop button on screen and Esc twice, a few seconds' pause before sending or deleting, it yields when you move the mouse. No transcript panel was reported. | Very little standing furniture; the pointer and the drawings are the status. A visible way to stop. |
| Clicky / HeyClicky (github.com/farzaa/clicky) | A 16 pt triangle that follows the pointer 35 right, 25 down; short 11 pt bubbles at the pointer; answers are spoken, not written. | Long answers do not need to be on the screen when they are spoken. |
| Live Activities and the Dynamic Island (Apple HIG) | Compact view hugs both sides of the camera: "Keep content as narrow as possible and ensure it's snug against the TrueDepth camera. Try not to obscure key information in the status bar." It expands only when held or for an essential alert, grows only as tall as it needs, animates at most 2 s, updates only when something changed. On a Mac, Live Activities live in the menu bar. | **The band**: your words left of the camera, Tandem's right of it, in the menu bar. Expanded only on hover or for the yes. |
| Siri on recent macOS | Since 15.1 a small floating lozenge that shows voice input or takes typing (TidBITS). I could not confirm its exact position; the edge glow is the iPhone and iPad. | One line is enough for input. |

## The model: three places

| Place | What goes there | Where |
| --- | --- | --- |
| **The band** | Your newest words (left) and Tandem's step or short reply (right). One line, always. | **In** the menu bar, either side of the camera on a notch display, in the free middle of the menu bar elsewhere. |
| **The card** | Anything to read (over 48 characters) or decide: long answer, question, yes, trouble, needs a fix. | At the **sill** (bottom centre, on the Dock) unless something that matters is there; then the next free home. |
| **The hand** | Tandem's pointer, outline, tag, drawings, name tags, canvas widgets. | On the work, as in `spec.md`. |

The rule that follows: **live things in the menu bar, things to read at the sill, things to point
at on the work.** Nothing of Tandem's hangs over the top of a window any more.

The first version's "strip" (440 wide, hanging from the rail) is gone, and so is the rail. The
seat (caret and pointer in the menu bar) stays; the band is the seat grown wider.

## 1. The band

### Notch display

- Height = `NSScreen.safeAreaInsets.top` (the menu bar on these displays, 32 to 38). Top flush with
  the screen edge.
- Two parts, joined to the camera housing like the Dynamic Island: **lead** ends at the left edge
  of the housing (`auxiliaryTopLeftArea` max x), **trail** starts at its right edge
  (`auxiliaryTopRightArea` min x). Inner ends square, outer bottom corner 10.
- Colour **#000000 in light and dark**, so it reads as part of the camera housing. Text `#F4F3EE`,
  second text `#A8A59B`.
- Lead: caret (2 wide, 8 to 16 tall from the voice level, 16 when no level) 10 from the housing,
  words right-aligned 6 left of the caret, 12 padding at the outer end.
- Trail: pointer 14 tall, its tip 10 from the housing, text 8 after it, 12 padding at the outer end.
- Width of each part = what it holds, at most `min(380, room)`. Room for the lead = housing left
  edge − (right edge of the front app's last menu + 16). Room for the trail = (left edge of the
  first status item − 16) − housing right edge.
- Both rooms 140 or more: **split** as above.
- Otherwise **one piece** on the side with room (right first, then left), joined to the housing:
  words, caret, 10, pointer, step, the same order as a display without a notch. Needs 280. On a
  13-inch MacBook Air, Chrome's menus reach the camera, so this is the common case: draw it first.
- Neither side has 280: the **drop** (below).
- Each part overlaps the housing by 10 (drawn over its rounded corner), so band and camera read as
  one black shape.

### Display without a notch

- Height = the menu bar (24). Top flush. One piece: lead and trail meet in the middle where the
  caret and pointer sit 7 apart (the seat of the first version).
- The middle is the middle of the **free gap** between the last app menu + 16 and the first status
  item − 16, not the middle of the screen, so it never covers a menu or a status item.
- Colour `stripBg` and `text` by the **menu bar's** appearance (the effective appearance of
  Tandem's own status item button), border 1 `border` on left, right and bottom, bottom corners 6.
- Each side at most `min(360, half the gap − 12)`. Either side under 120: the drop.

### Text in the band

| | Notch | No notch |
| --- | --- | --- |
| Your words | Atkinson 14/18, 500 | 13/16, 500 |
| Step, reply | 14/18, 600 | 13/16, 600 |
| Elapsed, hints | 14/18, 500, second text | 13/16, 500, second text |
| Marked words | yellow behind, ink text, radius 3, 1 up and down, 2 left and right | same |
| Done words | yellow underline 2 thick, 2 below the baseline | same |

Older words leave from the outer end with "… " in front. The newest word always touches the caret.
The mark sweep and drop are as in `spec.md`, on one line. Marks on words that have scrolled off
are not shown; the trail already says what is being done.

### The drop (no room in the menu bar, or no menu bar)

Used when the menu bar is too full, or hidden on a display without a notch (full screen, auto-hide).

- A tab hanging from the bottom of the menu bar, or from the screen's top edge when there is none,
  centred on the seat point. Height 30, `stripBg`, border 1 except the top, bottom corners 10,
  shadow as `spec.md`. Text 14/18 as the notch band, colours by system appearance.
- Lead at most 300, trail at most 260, total at most 560.
- The only band that covers content, so: your pointer within 20 folds it into the edge (0.16), back
  0.6 after you leave.
- 2 s after you stop speaking it shrinks to a **30 x 30 tab** holding only Tandem's pointer (16
  tall, centred), same colours, bottom corners 10, 0.16 `settle`. It stays that size while Tandem
  works. Rest the pointer on the tab for 0.35 and the full drop opens with the text; it shrinks
  again 0.6 after the pointer leaves. Needs-you states (question, yes, trouble) open it full.

On a notch display in full screen the strip beside the camera is black and empty, so the normal
band is used there: it covers nothing.

### Motion

- Opening: each part grows outward from the camera (or from the seat) 0 → width in 0.18 `settle`,
  text fades in over 0.12 starting at 0.06.
- While you speak the lead only grows; it never shrinks between words. Width change 0.12 `settle`.
- Closing: shrinks back into the camera or seat in 0.16.
- Text in the trail changes in place, each text shown at least 0.4; faster steps are skipped to the
  newest.
- Reduce Motion: no growing; fade 0.1 in and out. The caret does not blink while Listening.

### Mouse

- Pointer **resting 0.35** on the band (it has not left the band's rectangle in that time):
  **expanded**. A pointer passing over on its way to a menu opens nothing. A panel drops from the
  band (Dynamic Island's expanded view): 440 wide, `stripBg`, corners 12, shadow as `spec.md`, 8
  below the menu bar, centred on the camera or seat, at most 420 tall, scrolls.
- It is the **history**: the last 10 exchanges, newest at the top. Each exchange: what you said
  (16/23, marks and underlines as they ended), then Tandem's answer in full (14/20, 400, second text)
  or its last step (14/20, 600); a hairline between exchanges. The request under way is first, with
  its live step. Stays while the pointer is over the band or the panel, closes 0.6 after it leaves.
  Kept in memory only, cleared when Tandem is switched off.
- Click the trail **while Tandem works**: Stop. On hover the trail's text becomes "Stop" with a 9 x 9
  square (radius 2) in place of the pointer.
- Click anywhere else on the band: opens Tandem's menu (as clicking the menu-bar icon).

### Window

One borderless, non-activating panel per display, the size of the menu bar, at
`NSStatusWindowLevel + 1`, so it is over the menu bar and under open menus. Collection behaviour:
all spaces, stationary, ignores cycle, full-screen auxiliary. It ignores the mouse except over the
band's own rectangle.

Room is measured **in the background and cached**, never while the band opens:
- App menus: `AXMenuBar` items of the front app, read when the front app changes.
- Status items: they are not layer-25 windows on macOS 27, and reading every app's
  `AXExtrasMenuBar` took 43 s cold on the owner's Mac. So read each running app's extras menu bar
  through Accessibility with a **0.05 s timeout per app** (`AXUIElementSetMessagingTimeout`), on a
  background queue, once at launch and again for an app when it opens or quits
  (`NSWorkspace` notifications). An app that times out keeps its last value (none: ignored until
  the next pass).
- **Tandem's own menu-bar icon** is always a limit (its frame is known without Accessibility).
- The band uses the cache when it opens; if the cache is empty it uses Tandem's icon as the first
  status item.

## 2. The card

### Sizes

| Card | Width | Text |
| --- | --- | --- |
| Long answer | 400 | 16/23, 500, at most 4 lines; longer: the 4th line ends "… more" (14/20, 600, second text). The full text is in the history (section 1, Mouse). No button: a card under hover-through cannot be clicked |
| Question | 400 | title 16/23 500, rows as `spec.md` |
| Trouble, needs a fix | 400 | title 16/23 600, second line 14/20 400, buttons as `spec.md` |
| Yes (no timer) | 440 | as `spec.md`; the address, number or amount always in full. Only for what section 2b leaves out of the countdown |

Corners 12 on all four (it no longer hangs from anything). Border 1, shadow as `spec.md`. Padding
14 top, 16 sides, 14 bottom. Pointer glyph 18 on the left as in the first version.

### Homes, in order

All on the display of the front window, inside its `visibleFrame`:

1. **Sill**: centred, bottom edge 16 above the bottom of `visibleFrame` (the Dock's top, or the
   screen's bottom when the Dock is hidden or at a side).
2. **Top**: centred, top edge 10 below the **bottom of the front window's toolbar or tab group**
   (`AXToolbar`, `AXTabGroup`, a browser's address bar; Accessibility, 50 ms budget) when the card
   overlaps that window from side to side; otherwise, or on timeout, 10 below the menu bar (or below
   the drop, if it is open).
3. **Bottom right**: 16 from the right and bottom. 4. **Bottom left**. 5. **Top right**: 16 from the
   right, top edge as Top. 6. **Top left**.

**Sticky home.** The next card goes to the home the last card used if that was less than 30 s ago
and the home is still free; only then is the list walked from the top. Cards do not hop between
corners in one conversation.

Centre first because people learn one place; bottom before top because tab bars, toolbars and
address bars are at the top.

### A home is blocked when the card, grown by 24 on every side, touches

| | What | How it is known |
| --- | --- | --- |
| a | Tandem's current target, the next target if known, an outline, a tag | the overlay draws them |
| b | Tandem's drawings, name tags and canvas widgets | their rectangles; canvas pages report the box of each top-level element after they render |
| c | Your mouse pointer (a 24 x 24 box at it) | only when choosing a home, never afterwards |
| d | The focused text field or text area of the front app | `AXFocusedUIElement` |
| e | Faces found this session, and 60 above each (where name tags go) | the face finder |
| g | The bottom 22% of a full-screen front window (player controls, subtitles) | window frame equals screen frame |

There is no rule for the front window's buttons in general: in real apps it blocked almost every
home and sent cards jumping between corners. Hover-through and the short life of a card cover that
case instead.

The card goes to the sticky home, else the first home that is not blocked. If all are blocked: the
home with the smallest blocked area, ties to the earlier one. A **yes card is never placed under
your pointer**, even then: it takes the next home that does not contain the pointer.

### Moving

- Once shown, a card moves only when (a) or (b) newly touches it: Tandem is about to act or draw
  under it. Then it goes to the next free home: opacity to 0 in 0.12 where it was, in at the new
  home in 0.16 rising 6 (Reduce Motion: a cross-fade only, no rise). A card with buttons that moves
  has its buttons dead for 0.4 again, as when it first appeared. This starts at `ActionStarted`; the pointer's flight waits until the card
  is out of the way (at most 0.12 extra). No free home: it fades out while Tandem acts and comes back
  0.3 after the press.
- It never moves because of your mouse. Your mouse gets **hover-through** instead.

### Mouse

- Card **without buttons** (answer, trouble without buttons): pointer inside it → opacity 0.12 in
  0.12, clicks go through to the app beneath, its clock stops. Pointer out → back to 1 in 0.2, after
  0.3.
- Card **with buttons** (question, yes, needs a fix): stays solid and clickable. Buttons do nothing
  for the first 0.4 (as `spec.md`).

### Keyboard

- **Esc closes a card without buttons** (answer, trouble). Seen with a listen-only event monitor,
  so the key still reaches the app in front. Esc never closes a question, a needs-a-fix card or a
  **yes card**: those need an answer.

### How long

| Card | Stays | Goes early when |
| --- | --- | --- |
| Long answer | 3 + 1 per 14 characters, at most 12 | you start speaking (closes in 0.16), or Esc |
| Long answer, spoken aloud | not shown at all (the trail shows the first words while it speaks) | |
| Question | until answered, or until you ask for something else | |
| Yes | until yes or no. Never by itself, never by an unrelated sentence | |
| Trouble without buttons | 10 | you start speaking, or Esc |
| Needs a fix | until a button or a new request | |

### Window

One non-activating panel per card at `NSPopUpMenuWindowLevel − 1`: over every app window, under
open menus and popovers. Clickable only where it has buttons, never the key window.

## 2b. Sending: a countdown on the Send button (owner's request, 16 Dec)

**This changes a safety rule.** `CLAUDE.md` says a spoken yes is required before sending, deleting or
buying. The owner asked for a countdown instead for messages. The scope below is the lead's
recommendation; it needs the owner's explicit approval before it is built, and until then the yes
card stays for everything.

### When the countdown is used, and when the yes card is

| Countdown on Send, 10 s | Yes card, no timer |
| --- | --- |
| A message or email to **one** person **the user named**, when the recipient shown on screen matches that name (one contact, the name or the address the user said) | Buying, paying, deleting, posting publicly |
| | A recipient Tandem had to **guess** (two "Sam"s, a nickname, a contact picked by the planner) |
| | Several recipients or a group (my addition: a group is not "the person the user named") |
| | VoiceOver is running (a timer is unfair to someone listening to the screen) |

One line for the board: *A countdown only when Tandem is sure who it is sending to; anything that
costs money, can't be undone or goes to a guessed person still waits for your yes.*

### What it looks like

- **Tandem's pointer rests on the real Send button**: tip at the button's centre, solid pose, the
  waiting dip of `spec.md` switched off.
- **Ring** round the button: a circle, diameter = the button's larger side + 16, at least 40.
  Accent stroke 4, with an ink edge of 1.25 on each side and a white edge of 1 outside (it must show
  on a green, blue or white Send button: orange on green is 1.0:1, ink on green 4.2:1). Under it a
  track: ink 18% (light) or white 22% (dark). It **drains clockwise from 12 o'clock, linear, over
  10 s**.
- **Label**, a small card above the ring, right edge aligned with the ring's right edge, 12 above
  it (below when there is no room above; never over the focused text field, so the message being
  sent stays readable). `stripBg`, border 1, corners 10, shadow as `spec.md`, padding 10 / 12,
  width ≤ 340.
  - Line 1, 14/20, 600: **Sending to maya.chen@example.com** (the address, number or name exactly as
    the app shows it; wraps, never cut).
  - Line 2, 13/18, 400, second text: say "send now" or "cancel" · 7 (the whole seconds left).
  - Buttons, 28 tall, radius 7, 8 apart, right-aligned under the lines: outlined **Cancel**, ink
    **Send now**. They live in a non-activating panel and never take focus or the keyboard; dead for
    the first 0.4.
- **Band**: the trail shows the accent pointer and "Sending in 7 · say cancel", the number counting.

### States

| State | Ring | Label | Band trail | Then |
| --- | --- | --- | --- | --- |
| Counting | drains over 10 s | Sending to … / say "send now" or "cancel" · 7 | Sending in 7 · say cancel | at 0: Sent |
| Paused | stops where it is; stroke turns ink (light) / paper (dark), track unchanged | **Paused. Send it?** / I heard "…" (if speech paused it) · buttons Send / Cancel | Paused · say send or cancel | waits with no timer |
| Sent | closes to full in 0.12, the pointer presses (0.84, as `spec.md`) | Sent to maya.chen@example.com, 1.5 s | Sent, 2 s | pointer goes home |
| Cancelled | fades 0.16 | Not sent. It's still in the message box. 3 s | Not sent, 2 s | pointer goes home; nothing is typed or deleted |

### What the person can do

| Heard or done | Result |
| --- | --- |
| "send now", "send it", "send", "yes", "yes send", "go ahead"; Hindi "haan", "bhej do", "haan bhejo" | Sends at once |
| "no", "cancel", "wait", "don't", "stop", "not yet"; Hindi "nahi", "mat bhejo", "ruko", "rehne do" | Cancels |
| **Any other speech** (a stray sentence, someone else talking, a cough the recogniser turns into words) | **Pauses**, and shows what it heard |
| The mouse moves more than 4 pt (towards the button or anywhere), a click anywhere, a key typed, the front window changes, the message text changes | **Pauses** |
| The recipient on screen changes | Cancels |
| Send now / Cancel buttons | Send / cancel |

**Paused never runs out.** From Paused, only "send" (any of the send words) or the Send button
sends, at once; it does not restart the ring. Cancel words or the button cancel. Nothing else does
anything. So a stray sentence can never let the countdown finish.

### Reduce Motion

No draining ring: the ring is drawn full and still, and a **number** sits in a 22 circle at the
ring's top right (accent fill, ink text 13, 700): 10, 9, … 1, changing once a second with no
animation. Paused: the number stays and the circle turns ink.

### Accessibility

Announced at once with high priority: "Sending to Maya Chen in 10 seconds. Say send now or cancel."
With VoiceOver running there is no countdown at all (see the scope table).

## 3. The hand

As in `spec.md`, with three changes:

- **Window levels.** Pointer and outline at `NSScreenSaverWindowLevel` (they must show over open
  menus when Tandem is choosing a menu item). Tags, drawings and canvas at
  `NSPopUpMenuWindowLevel − 1`.
- **Canvas widgets report where they are** (the box of each top-level element, after each render and
  every 1 s while they animate) so cards keep off them.
- **The planner is told where Tandem's own things go** (prompt change, not overlay): "The menu bar
  and the bottom centre, 480 wide and 200 tall above the Dock, are Tandem's. Put widgets in the top
  corners or along the top, under the menu bar." Today it put the countdown at top centre and the
  scoreboard at top right: both fine under this rule.

## 4. Recordings and screen sharing

| | Left out of captures (default) | In captures |
| --- | --- | --- |
| Band, card, pointer, outline, teaching tag | yes | with the setting on |
| Drawings, name tags, canvas widgets | no | always: they were asked for, often for someone else to see |

Setting in General: "Show Tandem in recordings and screen sharing" (off). With it on, everything is
captured. Drawings and canvas therefore need their own window (`NSWindowSharingReadOnly`), apart
from the band, cards and pointer (`NSWindowSharingNone` unless the setting is on).

What a viewer of a recording sees with the default: apps changing with no visible cause, plus any
scoreboard, tags or drawings. Whether the system pointer is seen to move depends on how the
platform posts clicks; not checked.

## 5. Every state

L = lead (your words), T = trail (Tandem). "Seat" = caret and pointer drawn in the menu bar with no
background, as in the first version.

| State | Band | Card | Stays / leaves |
| --- | --- | --- | --- |
| Off | nothing; no seat | | |
| Getting ready | T: "Getting ready" | | until ready |
| Listening | seat only; caret blinks 0.53 on, 0.53 off (Reduce Motion: steady) | | |
| Hearing | L: newest words, caret | | L leaves 1.5 after your last word |
| Hearing while working | L: words with marks; T: pointer + step | | L as above; if a step it started is still running, L stays until its words are done or 4 after the last word |
| Working, you are quiet | T: step | | T leaves 1.2 after the last action |
| No step for 1.2 | T: "Thinking" | | |
| Long-running (same request over 10) | T: step · elapsed "0:42" (second text) | | after 20, T adds " · say stop" |
| Quick moves (one-word commands, keys) | L: the words, each underlined as its key goes; T: "Pressing →" | never ("done (moves)" is not an answer) | band stays open while words keep coming within 3 |
| Short answer | T: pointer + text, **only if its measured width fits the trail's room now** (48 characters are about 400 at 14 pt; this Mac has 318 free); otherwise a card | | 3 + 1 per 14 characters, at most 6.5 |
| Long answer | T: first words cut at 28 + "…" | at a home | see card table |
| Question | T: pointer + question cut at 40 | at a home | until answered |
| Sending, countdown (2b) | T: accent pointer, "Sending in 7 · say cancel" | ring on Send + label | 10 s, or paused with no end |
| Needs your yes (no timer) | T: **yellow**, ink text "Waiting for your yes" | yellow, at a home | until yes or no |
| Yes, something else heard | T as above | adds under the title, 14/20 ink 72%: I heard "…". Say yes or no. (cut at 48 inside the quotes) | line goes after 6; card stays |
| You took over | T: hollow pointer + "You've got it" + " · say carry on" (second text) | | T 6, then seat pointer stays hollow until "carry on" or a new request |
| Trouble | T: fallen pointer + short line (≤ 40) | 10, at a home | T until the next request, at most 30 |
| Needs a fix | T: fallen pointer + short line | with buttons | until a button or a new request |
| Stopped | T: "Stopped" | | 2 |
| Switched off | T: "Off · ⌃⌥Space" | | 1.6, then nothing |
| Teaching step | T: "Step 2 · your turn" | | until your click; outline and tag as `spec.md` |
| Drawings, tags, canvas | unchanged | cards keep off them | |

Only one card at a time. A new card replaces an old one in place (cross-fade at most 0.1), except
that a yes card is never replaced by anything but its answer.

## 6. When the thing under it matters

| Situation | What happens |
| --- | --- |
| Tandem is about to click a menu or a status item under the band | The part over it shrinks to the seat in 0.12 before the pointer leaves; back 0.3 after the press |
| Tandem is about to click under a card | The card goes to the next free home before the pointer lands (see Moving) |
| You move your mouse onto a card without buttons | Hover-through: 12% and clicks pass |
| You move your mouse onto the drop | It folds into the edge |
| You rest your mouse on the band for 0.35 | Expanded panel with the history (it is in the menu bar, so nothing of yours is under it) |
| A menu or popover opens | It is drawn over cards, tags and drawings (window levels); the band sits under menus |
| The front window is full screen (video) | Bottom 22% counts as blocked; cards go to the top |
| The camera shows faces | Faces and the 60 above them count as blocked |

## 7. Short lines for the trail and the cards

| Moment | Trail (≤ 40) | Card |
| --- | --- | --- |
| Waiting for a yes | Waiting for your yes | as `spec.md` |
| Something else heard | Waiting for your yes | I heard "open the other window too". Say yes or no. |
| Long work | Pressing ← · 0:42 · say stop | |
| Hover while working | ■ Stop | |
| Teaching | Step 2 · your turn | |
| Took over | You've got it · say carry on | |
| Can't find it | Couldn't find Save | I couldn't find a Save button here. / Point at it, or tell me another way to do this. |
| AI limit | Claude stopped answering | as `spec.md` |
| Offline | No internet | No internet. / I'll carry on when it's back. |
| Speech lost | Can't hear you | as `spec.md` |
| Stopped | Stopped | |
| Off | Off · ⌃⌥Space | |

## 8. What the bridge must send that it does not today

- Never send internal results as answers ("done (moves)", "done").
- For an answer: `spoken: true` when voice out will read it.
- For the yes card: keep waiting through speech that is not a yes or a no, and send
  `{"state": "yes", "heard": "<the words>"}` so the card can show it. (Conductor change.)
- Canvas: the overlay reports each widget's box back; the bridge keeps it for the planner too.
- Long-running: the task's start time, so the trail can show the elapsed time.

## 9. Accessibility

- As `spec.md`. The band's step text is not announced; "Waiting for your yes", questions, answers
  and trouble are.
- The band and cards are reachable by VoiceOver; the band's Stop is a button labelled "Stop Tandem".
- Increase Contrast: drop and no-notch band border 1.5 in `text`; the notch band gets a 1 border of
  white 40% on its outer edges.
- Hover-through never applies to VoiceOver focus: a card focused by VoiceOver stays solid.

## 9b. Colour: why yellow, and the alternatives (owner's question, 16 Dec)

**Honest reason for yellow:** it was chosen because a highlighter yellow with an ink edge stands
out on almost any app, in light and dark, and almost no Mac app uses it for its own controls, so it
can only mean Tandem; it did not come from a brand study, and on white it is invisible without its
ink edge (1.6:1).

| | Accent | Where it is used | Contrast |
| --- | --- | --- | --- |
| A. Yellow (as now) | `#FFC700` | pointer, marks, underline, tags, yes card fill, ring | ink on it 11.3; on white 1.6 (needs the ink edge); on #1E1D1A 10.8 |
| B. International orange | `#FF4F00` | everything yellow was | ink on it 5.4; white on it 3.3 (fails for text, so ink text); on white 3.3; on #1E1D1A 5.1 |
| C. Paper and ink, orange only on the hand | `#FF4F00` | pointer, outline, countdown ring, words being worked on. Everything else ink and paper: done = ink underline, tags ink with paper text, yes card paper with a 2 ink border | ink 17.7 on paper; orange as in B |

International orange is the signal colour of aviation and skydiving (flight recorders, high-
visibility canopies), which fits the name and sits beside Skydive and Freefall; it shows on white
without an edge, where yellow does not. Against it: it is close to red, so it must never be used for
trouble (the pose already carries that).

**Recommendation: C.** One colour meaning "Tandem is acting" and nothing else; the band, cards and
tags recede into ink and paper, which is the point of this version; and the orange is visible on
white. The tokens in `spec.md` stay yellow until the owner chooses.

## 10. For QA

Pictures of each, light and dark, notch and no notch:
- Four windows tiled in the corners, talk for 15 s: no tab, address bar or menu is covered at any time.
- Talk over a full-screen video on a display without a notch: only a 30 tall tab at the top centre,
  gone 1.5 after you stop.
- Photo Booth with two faces, name tags and a scoreboard: the answer card does not touch a face,
  a tag, the scoreboard, the countdown or the shutter button.
- 2048 by voice, 20 moves: the band never closes between moves, no card appears.
- Yes card, then say something unrelated: the card stays and shows what it heard.
- Countdown, then say something unrelated: it pauses, shows what it heard, and never sends by itself.
- Countdown to a guessed recipient, a group, a payment or a deletion: it must be the yes card instead.
- Tandem clicks a menu-bar menu: the band is out of the way before the pointer gets there.
- Screen recording with the default setting: the scoreboard and tags are in it, the band and cards
  are not.

## 11. Build order

1. The band in the menu bar (notch and no notch), lead and trail, the drop. Retire the strip and
   the rail.
2. Cards at homes with the blocked test (a, b, c, g first; d, e after), the sticky home, Esc.
3. Hover-through, the expanded panel, Stop on the trail.
4. Window split: drawings and canvas capturable; levels.
5. Bridge changes in section 8.

Can wait: the expanded panel's last answer, the elapsed time, Increase Contrast details.

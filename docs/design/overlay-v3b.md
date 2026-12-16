# Tandem's overlay, third version: the Island (second, parallel run)

Two designer runs did this task at the same time. `overlay-v3.md` is the one in the team log. This file is the
other run; both chose direction D, the Island. Superseded on 16 Dec evening: the owner chose A with our own theme; see
`overlay-v3.md` section 0. Kept for the record.

Boards (not published; four pages: Overview, Four
directions, Island: every state, Whole product). Where a board and this file differ, this file wins.

**This file replaces every visual rule of `overlay-v2.md` and `spec.md`** (colours, type, the
yellow highlighter, the black strip, the drawings, the wording). **The behaviour of `overlay-v2.md`
stays** (three places, homes and the blocked test, sticky home, hover-through, Esc, history on
hover, countdown on Send and its scope table, the no-timer yes card, capture rules, bridge changes,
build order), except where section 11 says otherwise. All sizes are points, all times seconds.

## 1. Why

The owner rejected the v2 look on 16 Dec: "update the design to look like a big corporate company:
see Skydive, it is so beautiful and easy to understand; our design looks funky." The highlighter
yellow, the black band with Atkinson type, the bicycle drawings and the playful words go.

## 2. What we learned

**Skydive** (OpenAI, 14 Dec 2026), from the launch film (x.com/OpenAI, 2:19), MacStories'
screenshots, OpenAI's "Meet Skydive" images and the help centre article "Using Skydive on your Mac":

- A blue glass orb, about 36 across, with its own dark pointer inside, floats 8 below the camera,
  top centre (MacStories still; film 0:05). It can be dragged to either top corner (help centre).
- Under it one capsule: two or three words, verb first, sentence case, and a black stop button
  (20 circle, white rounded square): "Listening", "Animate shader", "Create shader grid",
  "Screenshot hike profile", "Editing video" (film 1:35 to 2:00; product image).
- No transcript, no panel. What it draws is large grey type on frosted white, beside the window
  rather than over it (Mail summaries; a recipe list over a calendar).
- Its own pointer: a navy rounded triangle. Your mouse takes over. Stop: the button, Esc twice,
  or the shortcut.
- One hue family (sky blue to navy), only on the orb and the icon. Everything else is neutral
  glass and system type.
- Not found: any picture of the pause before sending or deleting. The help centre only says the
  prompt has a Continue button and Return presses it.

**Apple**: macOS 27 Siri is a dark glass capsule with large white type; its only colour is in the
caret (Engadget first look, Apple image). Visual Intelligence on the Mac puts light glass capsules
with symbols beside a selection outline. Liquid Glass (Apple newsroom, June 2025): translucent,
refracts, specular edges, shapes concentric with the hardware's corners, transparent menu bar.
Dynamic Island (HIG, already in v2): grows out of the camera, expands only when it needs you.
Gemini's Mac bar ("Ask Gemini" Liquid Glass pill) and Copilot Vision's window glow: text only, no
image found.

**What reads as a big company**: one accent with one meaning; system type at system sizes; glass or
solid surfaces with a hairline rim, no outlines; generous padding and corners that follow the
windows; one to three words, verb first; motion that grows from where the thing lives.

## 3. Four directions (all on the boards, light and dark, same seven moments)

| | Direction | One line | Verdict |
| --- | --- | --- | --- |
| A | Companion | Close to Skydive: orb and frosted capsule under the camera, frosted white cards, sky blue | Floats over tab and address bars (the owner's first complaint); blue ring vanishes on blue Send buttons; looks copied |
| B | Native glass | Liquid Glass capsules beside the camera, glass cards, the user's accent colour | Most "macOS"; glass loses contrast on busy windows; with the default blue, Tandem's hand looks like the app's own buttons |
| C | Quiet | Words straight in the menu bar, solid cards, orange only on Tandem's hand | Calmest; orange reads as a warning; plain menu-bar words can be taken for app menus |
| **D** | **Island** | The camera grows Tandem: black like the hardware, black glass cards, indigo only on Tandem's hand | **Recommended** |

**Why D.** It keeps every v2 rule that solved the owner's real problems and says them in the most
familiar shape Apple has: a black island growing out of the camera, which iPhone users already
read without learning. On a notch Mac the band costs no screen at all. Black glass always means
"Tandem is talking", so a card that asks you to pay can never be mistaken for the shop's own
dialog. One accent, indigo, means only "Tandem's hand is acting". Its weak spot: on a display
without a notch the band is a black capsule in a light menu bar, heavier than B or C there.

## 4. Tokens (D, Island)

### Colour

| Token | Value | Use |
| --- | --- | --- |
| `island` | `#000000` | The band beside the camera, the history panel, the drop. Light and dark alike |
| `islandFlat` | `#0B0B0C` + inner rim 0.5 white 12% | The band capsule on a display without a notch |
| `glass` | `rgba(18,18,20,0.88)`, background blur 30, saturate 1.5 | Every card, tag, teaching tag, scoreboard |
| `glassRim` | inner 0.5 line, white 14% (light appearance), white 20% (dark) | Cards' edge |
| `glassShadow` | `0 14 40 rgba(0,0,0,0.30)` | Cards |
| `text` | `#F5F5F7` | Text on island and glass |
| `text2` | `rgba(235,235,245,0.62)`; on the island `rgba(235,235,245,0.55)` | Second lines, hints, words not yet understood |
| `hand` | `#5E5CE6` (indigo) | Tandem's pointer, outline, ring, name-tag dot, menu-bar working dot. Nothing else |
| `handText` | `#A9A7FF` | Your words while Tandem acts on them (text on black needs the lighter indigo) |
| `buttonMain` | `#F5F5F7` with `#000000` text | The one main button of a card |
| `buttonOther` | white 14% with `text` | Other buttons |
| `destructive` | text `#D70015` on `buttonMain` | Delete, the only red in Tandem |
| `fill` | white 14% | Symbol circle, number chips in questions, the "heard" box |

Contrast (computed): `text` on glass over a white window (#2E2E30) 12.4:1; `text2` 5.4:1;
`handText` 6.2:1; `#D70015` on `buttonMain` above 5:1; on the island `text` 19.3:1, `handText`
9.7:1. Indigo is a glyph colour only (4.1:1 on black, 5.1:1 on white, always with a 1.6 white
edge).

Tandem's own windows (setup, settings) use the **system accent** (`controlAccentColor`) like any Mac
app. Indigo stays on the screen overlay.

### Type

SF Pro (system font), never a bundled font. Numbers in SF Pro Rounded, tabular.

| Role | Size / line | Weight |
| --- | --- | --- |
| Band words and step | 13 / 16 | medium (510) |
| Card title | 15 / 20 | semibold |
| Answer text | 15 / 21 | regular |
| Card second line | 13 / 18 | regular, 86% `text` |
| Hint ("Say yes or no.") | 12.5 / 17 | regular, `text2` |
| Buttons | 13 | medium |
| Question rows | name 14 medium, detail 12.5 `text2` | |
| Countdown number | 26, SF Pro Rounded, tabular | semibold |
| Name tag | 14 | semibold |
| Scoreboard | title 12 `text2`; names 13 medium; scores 40 Rounded semibold | |

### Symbols (SF Symbols names)

Pointer: Tandem's own glyph (below), not an SF Symbol. Cards: `creditcard`, `trash`,
`person.crop.circle.badge.questionmark`, `pause.fill`, `checkmark`, `xmark`,
`exclamationmark.triangle` (only in the trouble card title row if needed), `lock` (history).
Size 19 in a 36 circle of `fill`; 16 inline.

### Tandem's pointer

A classic arrow with a tail, corners rounded (line join round), filled `hand`, edge 1.6 white,
shadow `0 1 1.5 rgba(0,0,0,0.35)`, plus a 6 glow of `hand` at 40% on screen. Sizes: 26 on the
screen, 16 in cards, 13 in the band, 12 on a display without a notch. Poses as v2 (solid, hollow
when you took over: 1.8 `hand` outline and no fill, lying down for trouble: rotated −38°).

## 5. The band

Behaviour, rooms, the drop and window levels as `overlay-v2.md` section 1. Look:

### Notch display

- Height = the menu bar (`NSScreen.safeAreaInsets.top`, 32 to 38). Top flush with the screen.
- Colour `island` in light and dark.
- **Lead** (your words) ends under the housing's left edge, **trail** (Tandem) starts under its
  right edge. Each tucks 12 under the housing; inner ends square; **outer bottom corner 18**; top
  corners 0.
- Padding: outer end 16, inner end 24 (12 visible beside the housing).
- Lead content: words, then the caret. Caret 2 × 15, radius 1, white, 6 after the last word, a 6
  glow of `hand`; its height follows the voice level from 8 to 15 (15 when no level).
- Words: understood `text`; not yet understood `text2`; being acted on `handText`. When the action
  for those words is done they return to `text`. (Replaces v2's yellow marks and underlines.)
- Older words leave from the outer end under a 34-wide fade from `island` to clear.
- Trail content: pointer 13, 7, step text. Elapsed time and hints in `text2`, 6 after the step,
  joined with " · ".
- Width of each part: what it holds, at most `min(380, room)`; room as v2.
- **Listening** (v2's "seat"): the trail only, 50 wide, holding the pointer 13 tall, 13 from the
  outer end. It breathes: opacity 1 → 0.6 → 1 over 4 s, ease in-out (Reduce Motion: still).
- Rest the pointer on the trail while Tandem works: it reads **Stop** with a 10 × 10 white square
  (radius 2.5), 8 before the word, 13 semibold.

### Display without a notch

One capsule, 22 tall, top 1, radius 11, colour `islandFlat`, centred in the free gap of the menu bar
(as v2). Padding 12. Contents: words + caret (2 × 12), 10, pointer 12 + step. Listening: a 30 × 22
capsule with the pointer only. Each side at most `min(360, half the gap − 12)`; under 120: the drop.

### The drop (no menu bar room, full screen)

A tab hanging from the top edge or the menu bar: 32 tall, bottom corners 16, `rgba(0,0,0,0.86)` with
blur 20, inner bottom line white 12%. Padding 16. Lead at most 300, trail at most 260. After 2 s
of quiet it shrinks to a **32 × 30** tab holding only the pointer (13). Pointer within 20: it folds
into the edge (0.16), back 0.6 after you leave. Hover 0.35 opens it again.

### History on hover

The island grows down from the camera into a panel: 480 wide, centred on the camera, top flush with
the screen, bottom corners 28, colour `island`, padding 44 top (under the menu bar) 20 sides 10
bottom, shadow `0 18 50 rgba(0,0,0,0.35)`, at most 420 tall, scrolls. Header row: "Today" (12
semibold `text2`) and, right, `lock` 12 + "Kept on this Mac until you switch off" (12 `text2`).
Rows: what you said 14/20 `text`; under it Tandem's answer 13/18 `text2`, or the live step 13
medium `handText` with the pointer 12. Hairline `white 10%` between rows. Newest first; the request
under way first. Last 10 exchanges, memory only, as v2.

## 6. Cards

Homes, blocked test, sticky home, moving, hover-through, Esc and lifetimes exactly as v2 section 2.

| Card | Width |
| --- | --- |
| Answer, yes card (pay, delete, guessed recipient) | 420 |
| Question, trouble, needs a fix | 400 |
| Countdown label | 340 |

- Surface `glass`, rim `glassRim`, shadow `glassShadow`, **corner 22** (window corner 16 + gap 6).
- Padding 16 top and bottom, 18 sides (countdown label 14 / 16).
- Answer: pointer 16 at the top left, 12 gap, text 15/21 `text`, at most 4 lines; longer: the
  4th line ends with "… More in history" (`text2`, medium). No buttons.
- Question: title row pointer 16 + title 15 semibold, 10 below it the rows: number chip 22 circle
  `fill` with 12 semibold digit, 12 gap, name 14 medium over detail 12.5 `text2`; row padding 9/10,
  row hover white 8%, radius 12, hairline between rows; hint 12.5 `text2`, 8 below.
- Yes card: symbol circle 36 `fill` with the SF Symbol 19, 12 gap, title 15 semibold (the amount,
  address or number always in full, wraps), detail 13/18 at 86%, hint 12.5 `text2` 6 below.
  Something else heard: a box 10 below, padding 8/10, radius 10, `fill`, 12.5 `text2`:
  Heard “…”. Say yes or no. (cut at 48 inside the quotes; goes after 6 s).
- Buttons: capsule 30 tall, padding 0 16, at least 74 wide, 8 apart, right-aligned, 14 below the
  text. Order: other, then main on the right. Dead for 0.4 after the card appears or moves.
- Trouble: the lying pointer 16, title 15 semibold, detail 13/18 `text2`. Needs a fix adds
  buttons.
- Reduce Transparency: `glass` becomes solid `#1C1C1E`, blur off. Increase Contrast: rim 1, white
  40%; `text2` becomes white 80%.

## 7. Countdown on Send

Scope, what pauses it, what sends or cancels: exactly `overlay-v2.md` section 2b (still waiting for
the owner's approval of the scope; until then every send uses the yes card).

- **Pointer** rests on the real Send button, tip at its centre, solid.
- **Ring**: diameter = the button's larger side + 22, at least 52. Under it a 7 white halo at 95%,
  then a 4 track black 16%, then the 4 stroke `hand`, round cap, draining clockwise from 12 o'clock,
  linear, 10 s. Visible on blue, green and white Send buttons because of the halo.
- **Label** (countdown card, 340): right edge on the ring's right edge, 12 above the ring (below if
  no room; never over the focused text field).
  - Counting: pointer 16 · **Sending to Maya Chen** (15 semibold) / maya.chen@example.com (13
    `text2`, exactly as the app shows it, wraps) / Say “cancel” to stop (12.5 `text2`). The
    seconds left on the right of the title row: 26 Rounded semibold tabular. Buttons: Cancel,
    **Send Now**.
  - Paused: `pause.fill` · **Paused. Send it?** / Heard “what time is it” (or the address) /
    Say “send” or “cancel”. Buttons: Cancel, **Send**. The ring stops and turns `text` (dark
    appearance) or `#1D1D1F` (light).
  - Sent: `checkmark` · **Sent to Maya Chen** / the address. 1.5 s.
  - Not sent: `xmark` · **Not sent** / It's still in the message. 3 s.
- **Band trail**: "Sending in 7 · say cancel", "Paused · say send or cancel", "Sent", "Not sent".
- Reduce Motion: the ring full and still; a 24 badge at its top right, `hand` fill, white 13
  bold Rounded number, 2 white edge, changing once a second.

## 8. The hand on the screen

- **Outline**: 2 `hand`, 4 outside the control, corner = the control's corner + 4, plus a 4 halo
  of `hand` at 15%.
- **Teaching tag**: glass capsule, radius 14, padding 8/12: "Step 2 of 4" (12 medium `text2`), 10,
  "Click Share" (14 semibold). Beside the outlined control on the same row, never on it.
- **Name tag**: glass capsule 30 tall, padding 0 14 0 11, a 7 `hand` dot, 8, the name 14 semibold
  white; 52 above the top of the head.
- **Canvas widgets** the planner draws (scoreboards, timers) get these defaults in the canvas
  stylesheet: `glass` surface, radius 22, SF Pro, scores in SF Pro Rounded 40 semibold tabular,
  `hand` only for the active element (the countdown circle).
- Window levels and capture rules as v2 sections 3 and 4.

## 9. Motion

All springs are critically damped (no bounce). Reduce Motion: cross-fades of 0.1 only.

| What | How |
| --- | --- |
| Band opens | each side grows out of the camera, width 0 → content, spring response 0.35; text fades in 0.12 from 0.06 |
| Band widens as you speak | 0.12 ease-out; never shrinks between words |
| Band closes | back into the camera, 0.2 ease-in |
| Step text changes | cross-fade 0.15, each text shown at least 0.4 |
| Thinking | a light sweep across the word, 1.2 s, repeating (Reduce Motion: none) |
| History panel | grows down from the camera, spring 0.4; closes 0.25 |
| Card appears | from 0.96 scale and 0 opacity, rising 6, spring 0.3 |
| Card leaves | opacity 0 in 0.16 |
| Card moves (Tandem acts under it) | out 0.12 where it was, in 0.16 at the new home, rising 6 |
| Hover-through | opacity → 0.12 in 0.12; back to 1 in 0.2 after 0.3 |
| Pointer flight | as `spec.md` (curve and timing unchanged) |
| Ring | linear drain 10 s; on send it closes to full in 0.12 |

## 10. Words

Short, sentence case, verb first in the band; Title Case on buttons. Tandem says "I" only inside
cards, never in the band.

| Moment | Band | Card |
| --- | --- | --- |
| Getting ready | Getting ready | |
| Working | Opening Mail / Writing the reply / Pressing → | |
| Thinking | Thinking | |
| Long task | Pressing ← · 0:42 · say stop | |
| Short answer | It's 18° and sunny | |
| Long answer | Your next meeting is… | the answer |
| Question | Which Maya? | Which Maya? / rows / Say “one” or “two”, or click. |
| Pay | Waiting for your yes | Pay ₹1,240.00 to FreshCart? / Visa ending 4242 · … / Say “yes” or “no”. / Don't Pay, **Pay** |
| Delete | Waiting for your yes | Delete 6 files permanently? / … They won't go to the Bin. / Keep, **Delete** |
| Guessed recipient | Waiting for your yes | Send to Maya Rao? / I picked Maya Rao, +1 415 555 0142. You said “Maya”. / Say “yes” or “no”, or say a full name. / Don't Send, **Send** |
| Took over | You're in control · say carry on | |
| Trouble | Couldn't find Save | Couldn't find Save / Point at it, or tell me another way to do this. |
| Needs a fix | Claude stopped answering | … / Not Now, **Open Settings** |
| Hover while working | Stop | |
| Stopped | Stopped | |
| Off | Off · ⌃⌥Space | |
| Teaching | Step 2 of 4 · your turn | tag: Step 2 of 4 · Click Share |
| Offline | No internet | No internet. / I'll carry on when it's back. |
| Speech lost | Can't hear you | |

## 11. Changes to v2 behaviour

1. The listening "seat" (caret and pointer drawn in the menu bar with no background) becomes the 50
   wide trail with the pointer (section 5).
2. On a display without a notch the band is the black capsule, not `stripBg` by the menu bar's
   appearance.
3. Marks and underlines on your words are replaced by text colour (`handText` while acted on).
4. The history panel grows out of the camera (480 wide, flush with the top) instead of a 440 panel
   8 below the menu bar.
5. Card widths 420 / 400 / 340 instead of 400 / 400 / 440, corner 22 instead of 12.
6. The countdown number moves from line 2 to the right of the title.
7. The drop is 32 tall (was 30) and its quiet tab 32 × 30 (was 30 × 30).

Everything else in v2 sections 1 to 11 holds.

## 12. The whole product (later work, drawn on the "Whole product" page)

- **Menu-bar icon**: template image 18 × 18: two pointers, yours outlined behind, Tandem's filled in
  front. Off: 50% opacity. On: as drawn. Working: a 5 `hand` dot at the bottom right with a 1
  menu-bar-coloured edge (the only colour).
- **Menu**: Tandem is on (green 8 dot) · Stop Tandem ⌃⌥Space · — · Show history · Voice ›
  · Model › · — · Settings… ⌘, · Quit Tandem ⌘Q.
- **App icon**: Icon Composer, Liquid Glass layers: background white to `#E6E6EE`; back layer the
  outlined pointer `#1D1D1F` 2.2; front layer the pointer in indigo glass (`#8886FF` → `#4A47D8`)
  with a white edge. macOS derives dark, tinted and clear.
- **Setup window**: 640 wide, corner 22, icon 88, "Welcome to Tandem" 26 bold, "Talk to your Mac.
  Tandem does the clicking." 15 `secondaryLabelColor`; a grouped list (radius 12) of Microphone,
  Accessibility, Screen & System Audio Recording with a 32 symbol tile, title 13.5 semibold,
  reason 12.5, and on the right "Allowed" with a green check or an **Allow…** button in the system
  accent; "You can change these later in System Settings."; bottom row "Start and stop with ⌃ ⌥
  Space" and **Continue** (enabled when all three are allowed).
- The yellow icon, the bicycle drawings and the wordmark in `docs/design/svg` and
  `docs/design/images` are retired when this is built; not deleted by this change.

## 13. For QA (added to v2's list)

- Every state above, light and dark, notch and no notch: band text never over a menu or status
  item; cards readable over a white window and over a dark one.
- The ring is visible on a blue, a green and a white Send button.
- Reduce Transparency, Increase Contrast and Reduce Motion each change what section 6, 7 and 9 say.
- Nothing yellow, no Atkinson Hyperlegible, no drawings anywhere in the overlay.

## 14. Not checked

- Skydive's own review pause before sending: no picture found, only the help centre's words.
- Gemini's Mac bar and Copilot Vision on Windows: descriptions only, no images seen.
- The boards were checked as rendered HTML in a browser at real size; nothing was drawn in AppKit,
  so blur, vibrancy and the real notch shape on each Mac model are not yet seen in the app.

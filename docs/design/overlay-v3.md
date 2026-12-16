# Tandem's overlay, third version: A in Coral

Boards: not published. Where a board and this file
differ, this file wins.

This version changes how the overlay **looks and reads**. It keeps every **behaviour** rule of
`overlay-v2.md` (the three places, room measuring, card homes and the blocked test, sticky home,
moving, hover-through, Esc, how long things stay, the countdown on Send and its scope, the no-timer
yes card, recordings, window levels, bridge changes, QA list, build order) unless a section below
says otherwise. It supersedes the visual parts of `spec.md` and `overlay-v2.md`: the yellow, the
ink-and-paper palette, the hand-drawn bicycle, Atkinson Hyperlegible, the marks drawn as highlighter.

All sizes are points, all times seconds.

## 0. Final decision, 16 Dec: A in Coral (this section wins over everything below)

The owner chose: **direction A** (light glass), **theme Coral** (two pointers riding together:
yours outlined behind, Tandem's in front), the **two-pointer app icon in Coral**, and **the
countdown on the real button for every risky action**. Boards (not
published): page "Final: Coral (chosen)". **Not chosen**:
themes Jade and Ink, directions B, C and D (D's island, black glass and indigo below are kept only
as history; `overlay-v3b.md` too). Behaviour rules of `overlay-v2.md` stay except where 0.5 changes
them. Sizes in points, times in seconds.

### 0.1 Colour

| Token | Light | Dark | Use |
| --- | --- | --- | --- |
| `coral` | `#E8603C` | `#FF7A5A` | Tandem's pointer, the rear outline, the orb's pointer, outline round a control, countdown ring, tag dots, the scoreboard's countdown circle, the main button fill. Nothing else |
| `coralText` | `#B8401F` (5.5:1 on white) | `#FF7A5A` (on dark glass) | Coral used as text: words being acted on |
| `onCoral` | `#1D1D1F` (4.9:1 on `#E8603C`) | `#2A0C04` (7.1:1 on `#FF7A5A`) | Text on a coral fill. **Never white on coral** (white on `#E8603C` is 3.4:1) |
| `glass` | `rgba(252,250,249,0.80)`, blur 30, saturate 1.8 | `rgba(44,41,40,0.78)`, same | Capsule, orb, cards, tags, scoreboard |
| `glassEdge` | inner 0.5 white 80%, outer 0.5 black 7% | inner 0.5 white 14% | |
| `glassShadow` | `0 10 30 rgba(0,0,0,0.13)` | `0 10 30 rgba(0,0,0,0.38)` | |
| `text` | `#1D1D1F` | `#F5F5F7` | |
| `text2` | `rgba(60,60,67,0.66)` | `rgba(235,235,245,0.62)` | second lines, hints, words not yet understood |
| `buttonOther` | black 6%, text `#1D1D1F` | white 12%, text `#F5F5F7` | Cancel and other buttons |
| `stop` | `#1D1D1F` circle, white square | `#F5F5F7` circle, `#1D1D1F` square | 18 in the menu bar, 20 floating |
| `halo` | white 95%, 7 wide | same | under every ring and capsule ring |

Trouble is never red: the pointer pose and the words say it. Reduce Transparency: `glass` becomes
`#FAF8F7` / `#2C2928` solid. Increase Contrast: edges 1 black 30% / white 40%, `text2` 80%.

### 0.2 The signature: two pointers, and the rule for small sizes

Tandem's pointer is the arrow with a tail (path `M5 3.2 L5 19.2 L9.3 15.2 L12.2 21.4 L15 20.1
L12.2 14.1 L18.2 14.1 Z` on a 24 grid), `coral` fill, 1.5 white edge, round joins, shadow
`0 1 1.5 rgba(0,0,0,0.3)`. Behind it, **your pointer as an outline**: the same path moved −3.2, −2.6
grid units, `coral` stroke 1.4 at 60%, no fill.

**At small sizes the outline is dropped so it never looks like a glitch**: draw the rear outline
only when the pointer is **18 pt or taller** (the pointer on the screen, 28; the app icon; boards).
Below 18 (the 13 pointer in the orb, the 16 in card headers, tags) only Tandem's front pointer is
drawn. In motion the outline trails by 60 ms and settles with a spring (response 0.25, no bounce);
Reduce Motion: fixed.

The **orb**: a round chip of `glass` at 86%, inner edge white 70%, shadow `0 4 12 rgba(0,0,0,0.14)`,
Tandem's pointer inside at 56% of its size. Sizes: 23 in the menu-bar capsule, 34 floating, 18 in
card headers and on a display without a notch.

### 0.3 Words: Coral's friendly tone, short

At most four words in the capsule; sentence case; "I" allowed, no jokes, no exclamation marks.

| Moment | Capsule | Card |
| --- | --- | --- |
| Listening | I'm listening | |
| Working | Opening Mail | |
| Answer short | It's 18° and sunny | |
| Answer long | Next meeting: 3:30 | the answer, header "Tandem" |
| Question | Which Sam? | Which Sam? / rows / Say “one” or “two”. Then I'll count down on Send. |
| Countdown | Sending in 7 · say cancel (Paying in 6, Deleting in 8, Posting in 5) | see 0.5 |
| Paused | Paused · say go or cancel | Paused. Go ahead? / Heard “…” |
| Done | Sent. All set / Paid / Deleted | |
| Cancelled | Didn't send | Didn't send. It's still in the message. |
| Trouble | Can't find Save | Can't find Save / Point at it, or tell me another way. |
| You took over | You've got it · say carry on | |

### 0.4 Where the capsule lives (A, fixed so it never covers a tab bar)

1. **Notch display, default**: inside the menu-bar height. Right of the camera: glass capsule 29
   tall, top 4, 8 from the housing, radius 14.5, padding 3 (the 23 orb), 8, step 13 medium, 10,
   stop 18, 6. Left of the camera while you speak: glass capsule 29 tall, 8 from the housing,
   padding 14, your words 13 medium (`text`; not yet understood `text2`; acted on `coralText`), a
   2 × 14 caret in `coral`. v2's room rules: never over an app menu or a status item; older words
   leave from the outer end.
2. **No notch**: one glass capsule 22 tall, radius 11, top 1, centred in the free gap: words,
   caret, 10, orb 18, 7, step 12.5 medium.
3. **Floating** (A's original look: orb 34 at 8 below the camera, a 30-tall capsule 6 under it
   with the step and the 20 stop): only while the 420 × 110 area under the camera holds no window;
   the moment a window enters it, back into the menu bar (cross-fade 0.16, orb travels 0.25).
   Never over a window, full-screen app or video (there v2's drop applies, in glass).
4. Listening: the bar capsule holds only the orb (29 × 29) and breathes (opacity 1 → 0.7 → 1 over
   4 s; Reduce Motion: still).

Cards: v2 homes and behaviour; `glass`, corner 18, padding 16 / 18; header row (orb 18, 7,
"Tandem" 12 semibold `text2`, 8 below); title 15 semibold, body 15/21 or 13/18, hint 12.5 `text2`;
buttons capsule 30, padding 0 16, min 74, 8 apart; main button `coral` with `onCoral` text,
600 weight. Name tags: glass capsule 30, 7 `coral` dot, name 14 semibold. Scoreboard (canvas
default): glass, radius 18, scores 40 SF Pro Rounded, countdown circle 2.5 `coral`.

### 0.5 The countdown on the button, for every risky action (replaces v2 §2b's scope and the yes card)

**Applies to**: sending a message or email, paying or buying, deleting for good, posting publicly.
**VoiceOver running**: no countdown; the explicit card with buttons (v2's yes card, in Coral) and a
spoken yes. **A recipient Tandem had to guess** (two Sams, a nickname, a contact it picked): first
the question card "Which Sam?"; only after you answer does the countdown start.

- **Pointer** rests on the real button (tip at its centre), rear outline shown.
- **Round button** (width ≤ 2 × height): ring diameter = larger side + 22, at least 52; under it the
  7 `halo` and a 4 black-16% track; stroke 4 `coral`, round cap, drains clockwise from 12 o'clock,
  linear, **10 s**.
- **Wide button** (Place order, Delete): a capsule ring 5 outside the button, same halo, track and
  stroke, draining clockwise from top centre.
- **Label card** (340 wide, 360 for pay, 380 for delete): right edge on the ring's right edge, 12
  above it (below when no room; never over the focused text field). Header row; title 15
  semibold; line 2 13/18 `text2` **in full, wrapping, never cut**: the address or number exactly as
  the app shows it, the amount with currency and the card, every file name and the total size;
  hint "Say “cancel” to stop" 12.5; the seconds left 26 SF Pro Rounded tabular at the right of
  the title; buttons Cancel and the main button (Send Now, Pay Now, Delete Now, Post Now).
  Titles: "Sending to Maya Chen", "Paying ₹1,240.00 to FreshCart", "Deleting 6 files for good",
  "Posting publicly to @tandem".
- **Capsule**: "Sending in 7 · say cancel" (Paying / Deleting / Posting).

| Heard or done | Result |
| --- | --- |
| "go", "go ahead", "send now", "send it", "pay now", "do it", "yes"; Hindi "haan", "bhej do", "kar do" | acts at once |
| "no", "cancel", "stop", "wait", "don't", "not yet"; Hindi "nahi", "mat bhejo", "ruko", "rehne do" | cancels; nothing is typed or deleted |
| any other speech, a mouse move over 4, a click, a key, the front window changes, the text changes | **pauses**; a paused countdown **never runs out** |
| from Paused: a go word or the main button | acts at once |
| the recipient, amount or file list on screen changes | cancels |
| the timer reaches 0 (never paused) | acts; the ring closes to full in 0.12, the pointer presses |

Paused look: the ring stops and turns `text`; the label reads "Paused. Go ahead?" / Heard “…” /
buttons Cancel and the main button. Sent / Paid / Deleted: label 1.5 s, capsule 2 s. Cancelled:
"Didn't send. It's still in the message." 3 s. Reduce Motion: the ring full and still, a 24 badge
(`coral` fill, `onCoral` 13 bold number) at its top right counting once a second. Accessibility
announcement at start: "Sending to Maya Chen in 10 seconds. Say go or cancel."

### 0.6 App icon and menu-bar glyph

Files: `docs/design/svg/v3/icon-pair-coral.svg` (1024) and `docs/design/svg/v3/menubar-pair.svg`
(18 × 18 template; checked at 16 and 18 pt on light and dark menu bars).

- Tile: 824 square at 100,100, radius 185, vertical gradient `#2E3033` → `#151618`, inner edge 4
  white 10%, drop shadow 0 14 blur 16 black 32%.
- Your pointer: the outline, stroke 1.6 grid units, `#F2ECE8`, scale 19, moved up-left (−118, −104
  px) from Tandem's.
- Tandem's pointer: same path, scale 19, gentle vertical gradient `#FF8A6A` → `#E8603C`, round
  joins, shadow 0 6 blur 8 black 35%.
- No glow, sparkles, orbs or colour gradients beyond that soft shading.
- Glyph: rear outline (scale 0.62, stroke 1.9) and front filled (scale 0.6), one colour.
- Build in Icon Composer as two layers over the tile so macOS derives dark, tinted and clear.
- Built (team/look): `app/macos/Tools/icons.swift` draws `AppIcon.icns` from icon-pair-coral.svg at
  16 to 512 pt, 1x and 2x (no Icon Composer file yet). The glyph is drawn in code (`Glyph` in
  `app/macos/Sources/Theme.swift`) as a template in seven states: off (both outlined, dimmed),
  listening (menubar-pair.svg), hearing (your pointer filled, a clear gap round Tandem's), working
  (a dot top right), both, needs-you (a ring top right), stuck (Tandem's pointer fallen, −38°).

## Why

The owner, 16 Dec: "update the design to look like a big corporate company: see Skydive, it is so
beautiful and easy to understand; our design looks funky."

### What Skydive actually looks like (seen, with where)

| What | Seen | Source |
| --- | --- | --- |
| A soft blue orb (8 lobes, glassy white rim) with Skydive's own navy pointer inside, about 36 across, centred 8 below the camera | yes | MacStories screenshot "Skydive's indicator floating on the Mac desktop"; OpenAI launch video 0:05 |
| Under it a capsule, about 28 tall, frosted warm white on a light screen, SF Pro about 13 medium, dark grey; black 18 stop button with a white rounded square on the right | yes | launch video 1:35 to 2:00; MacStories product image ("Editing video") |
| Labels are 1 to 3 words, sentence case, verb first: "Listening", "Animate shader", "Create shader grid", "Screenshot hike profile", "Editing video" | yes | launch video frames |
| No transcript on screen; your words are not shown | yes (none in any frame) | launch video |
| Drawings: frosted translucent white panels, small corner radius, large dark-grey SF type, no border, no colour, placed beside the window (summaries next to Mail) or over a quiet area (recipe over Calendar, about 30 pt type) | yes | MacStories captions; launch video 0:20 to 0:31 |
| Colour only in the orb and the icon (sky to navy). Everything else neutral glass and system type | yes | OpenAI title card, Dock icon on openai.com/index/meet-skydive |
| Opens at top centre, can be dragged to either top corner; hover shows an X; Stop button; Esc twice; review pause before sending or deleting has a Continue button (Return) | text only | help.openai.com article 20001745 |
| What the review pause looks like | **not found** | no frame, screenshot or description shows it |
| Motion of the orb and capsule | **not measured** | only stills and a compressed video were available |

What did not carry over: the capsule sits **below** the camera, over whatever window is there (the
v2 problem), and pale glass fades on white pages (their own Chrome frames: the "Listening" pill is
barely visible).

### Others

- Siri on macOS 27 (Engadget first look, Apple image): a dark glass capsule, large white type, the
  only colour is the caret. Apple moved its assistant to monochrome.
- Visual Intelligence on Mac: light Liquid Glass capsule chips with SF Symbols beside a selection
  outline.
- Liquid Glass (Apple newsroom, June 2025): translucent, refracts, specular highlights, corners
  concentric with the hardware, transparent menu bar.
- Gemini on Mac (9to5Google, text only, no image found): a Liquid Glass "Ask Gemini" capsule.
- Copilot Vision (Windows blog, text only): a glow round the shared window; Highlights for show-me.

### What makes these read as "big company"

Restraint (one thing on screen at a time), system type at system sizes, generous padding, soft
materials, one quiet accent with one meaning, short verb-first words, no jokes, nothing decorative.

## The four directions (boards A to D)

| | Look | Kept or dropped |
| --- | --- | --- |
| A · Companion | Light glass capsule under the camera, Tandem's own round orb, black buttons. Closest to Skydive. | Dropped: covers the tab bars under the camera, fades on white |
| B · System | Clear Liquid Glass capsules in the menu bar, glass cards, the user's accent colour | Dropped: Tandem looks like the system, and its blue pointer can be the same blue as the Send button it presses. Taken: Reduce Transparency fallbacks |
| C · Quiet | Words in the menu bar like menu items, plain white or graphite cards, signal orange only on the hand | Dropped: little to recognise; words in the menu bar look clickable. Taken: the plain words |
| D · Island | The camera housing grows into a black island; cards in the same dark glass; indigo only on the hand | Not chosen (section 0) |

**Why D (first recommendation, replaced by section 0).** Anyone with an iPhone already reads "live status hugging the camera". Black is hardware,
so it looks the same on any wallpaper and in light and dark, with no contrast to tune. It keeps v2's
main fix (words never over a window). Colour gets exactly one meaning: indigo is Tandem's hand.

## Tokens

### Colour

| Token | Light | Dark | Use |
| --- | --- | --- | --- |
| `island` | `#000000` | `#000000` | island, drop, no-notch capsule |
| `islandText` | `#F5F5F7` | same | island text |
| `islandOld` | `#F5F5F7` at 50% | same | older words, elapsed time, hints |
| `glass` | `rgba(24,24,27,0.86)` + blur 30, saturation 1.6 | same | cards, tags, scoreboard, history |
| `glassEdge` | inner 0.5 `rgba(255,255,255,0.14)`, outer 0.5 `rgba(0,0,0,0.5)` | same | card edge |
| `glassShadow` | `0 14 36 rgba(0,0,0,0.32)` | same | card shadow |
| `text` | `#F5F5F7` | same | card titles and body |
| `text2` | `rgba(235,235,245,0.62)` | same | second lines (9.0:1 on glass) |
| `hand` | `#5E5CE6` | `#7D7AFF` | Tandem's pointer, outline, countdown ring, tag dots. On black and on dark glass always `#7D7AFF` |
| `handHalo` | `hand` at 20% | same | outline's outer 4 |
| `btnPrimary` | `#F5F5F7`, text `#111111` | same | primary button |
| `btnSecondary` | `rgba(255,255,255,0.14)`, text `#F5F5F7` | same | secondary button |
| `rowSelected` | `rgba(255,255,255,0.09)` | same | likely choice in a question |

Cards are dark glass in light mode too (as Siri on macOS 27 and the Dynamic Island): everything
that is Tandem looks like one thing. No other colour is used anywhere. Trouble is said by the
pointer pose and the words, never by red.

Reduce Transparency: `glass` becomes `#1C1C1E` solid. Increase Contrast: `glassEdge` becomes 1
`rgba(255,255,255,0.4)`, `text2` becomes `rgba(235,235,245,0.8)`, the island gets a 1 outer edge of
white 40% (as v2).

### Type

SF Pro Text (system font), no other face. Tabular numbers for counts and scores.

| Role | Size / line | Weight |
| --- | --- | --- |
| Island: your words | 13 / 16 | Regular (400) |
| Island: step, reply | 13 / 16 | Semibold (600) |
| Island: elapsed, hints | 13 / 16 | Medium (500), `islandOld` |
| No-notch capsule, drop | 12 / 15 and 13 / 16 | as above |
| Card header ("Tandem") | 12 / 15 | Semibold, `text` at 75% |
| Card body, answer | 15 / 21 | Regular |
| Card title (question, yes) | 15 / 21 | Semibold |
| Card second line | 13 / 18 | Regular, `text2` |
| Choice row | 14 / 19, sub 12 / 16 at 65% | Regular |
| Buttons | 13 | Semibold |
| Name tag | 13 / 16 (15 on camera boards) | Semibold |
| Scoreboard numbers | 28 (40 on a full camera window) | Bold, tabular |

### Shapes and spacing

| Thing | Number |
| --- | --- |
| Card corner | 22 |
| Card padding | 16 top and bottom, 18 sides |
| Card widths | answer 360, question 340, yes 380, trouble 340, countdown label 300, history 440 |
| Button | 28 tall, capsule (radius 14), 14 sides, 8 apart, right-aligned, 14 above |
| Choice row | 9 / 10 padding, radius 10, number badge 20 × 20 radius 6 |
| Name tag | capsule, 4 / 10 padding (6 / 13 on camera boards), 6 dot in `hand` |
| Scoreboard | radius 18, 10 / 14 padding |
| Island outer bottom corner | 13 (inner ends square, overlapping the housing by 12) |
| Island side padding | 14 outer, 22 inner (from the housing) |
| Outline | 2 `hand` + 4 `handHalo` outside, radius 10 (8 on tabs) |

### Glyphs

SF Symbols in the app; the boards draw look-alikes.

| Use | Symbol |
| --- | --- |
| Tandem's pointer | Tandem's own: a rounded arrow with tail, fill `hand`, stroke 1.6 white, shadow `0 1.5 3 rgba(0,0,0,0.3)`. 22 on the work, 14 in the island and card headers |
| Hollow pointer (you took over) | same outline, no fill |
| Fallen pointer (trouble) | the white pointer rotated −38° |
| Hearing | `waveform` (five bars, 2.2 wide, 4 apart), white |
| Stop | `stop.circle.fill`, 16, white circle, black square |
| Mic hint | `mic.fill` 12 |
| Sent | `checkmark.circle.fill` 16 in `hand` |

## 1. The island (replaces v2's band visuals; v2's room rules stand)

- Height = the menu bar (`safeAreaInsets.top`, 32 to 38). Fill `island`, top flush.
- **Left part** (your words) ends 12 inside the housing's left edge; **right part** (Tandem) starts
  12 inside its right edge, so island and camera are one black shape. Outer bottom corner 13.
- Left: words right-aligned, then a 2 × 15 white caret 22 from the housing. Older words leave from
  the outer end behind "… " in `islandOld`. Words being worked on: 2 underline in `hand`, 1 below the
  baseline. Done words: `islandText` at 100%; words not yet picked up: 85%.
- Right: 14 glyph 22 from the housing, 8 gap, step text, then hints in `islandOld`.
- Widths and the split / one-piece / drop choice exactly as v2 §1 (room, 140 and 280 thresholds,
  `min(380, room)`). One piece: words, caret, 6 gap, pointer, step, all on the right.
- **Listening** (nothing said yet): two ears, each 28 visible beyond the housing: the caret on the
  left, the hand pointer on the right. The caret blinks 0.53 / 0.53 (Reduce Motion: steady).
- **No notch**: a black capsule hanging in the middle of the free gap of the menu bar, height 24,
  bottom corners 10, both parts in one piece (words, caret, 4, pointer, step), 12 / 15 type.
- **The drop** (no menu bar): black, 30 tall, bottom corners 12, from the screen's top edge; folds
  to a 30 × 30 tab with only the pointer, as v2.

### State table (words and glyphs)

| State | Left | Right |
| --- | --- | --- |
| Off | nothing | nothing |
| Getting ready | | "Getting ready" (no glyph) |
| Listening | caret ear | pointer ear |
| Hearing | newest words, caret | waveform "Listening" |
| Hearing while working | words with underlines | pointer + step |
| Working, quiet | | pointer + step ("Opening TP 1351") |
| Thinking (no step 1.2) | | pointer + "Thinking" |
| Long-running | | pointer + "Pressing ←" + " 0:42 · say stop" (hint after 20) |
| Quick moves | each word underlined as its key goes | pointer + "Pressing ←" |
| Short answer (fits) | | the answer, no glyph |
| Long answer | | first words cut at 28 + "…" |
| Question | | pointer + question cut at 40 |
| Countdown | | 16 ring in `hand` + "Sending in 7" + " · say cancel" |
| Needs your yes | | 8 dot in `hand` + "Waiting for your yes" |
| You took over | | hollow pointer + "You've got it" + " · say carry on" |
| Trouble | | fallen pointer + ≤ 40 characters |
| Teaching | | pointer + "Step 2 of 3" + " · your turn" |
| Hover while working | | stop glyph + "Stop" |
| Stopped / Off | | "Stopped" 2 / "Off" + " · ⌃⌥Space" 1.6 |

### Motion

- Opening: each part grows out of the housing 0 → width in 0.28, spring (response 0.28, damping
  0.86); text fades in over 0.12 starting at 0.08. Reduce Motion: fade 0.1, no growth.
- Width changes while words arrive: 0.18 spring, never shrinking between words.
- Closing: back into the housing in 0.2 ease-in.
- Step text changes by cross-fade 0.12 with 2 upward drift; each text shown at least 0.4.
- Waveform bars follow the voice level at 30 Hz, height 4 to 12. Reduce Motion: still bars.
- Thinking: the word "Thinking" has a soft highlight sweeping left to right every 1.6 (opacity 0.5
  to 1). Reduce Motion: none.

## 2. Cards (homes, blocked test, moving, hover-through, timing: v2 §2 unchanged)

| Card | Layout |
| --- | --- |
| Answer | header (14 pointer + "Tandem"), 7 gap, body 15/21, at most 4 lines; 4th line ends "… more" (14, semibold, `text2`) |
| Question | header, title semibold, 8 gap, choice rows numbered 1, 2, 3; likely row has `rowSelected`; last line "Say a name, or click one." `text2` |
| Yes (no timer) | header, title "Pay €48.20 to Casa Lisboa?", second line "From Visa ending 4242. Nothing is paid until you say yes.", footer row: left mic glyph + "Say yes or no" (`text2`), right "Don't Pay" (secondary) and "Pay €48.20" (primary). Amount, address or number always in full |
| Yes, something else heard | adds a 10 / 8 padded box, radius 10, `rgba(255,255,255,0.08)`, 13/18: I heard “…”. Say yes or no. Goes after 6 |
| Trouble | header with the fallen pointer, title semibold, second line; no buttons |
| Needs a fix | as trouble plus buttons ("Try Again", "Open Settings") |
| Hover-through | opacity 0.12 in 0.12, back to 1 in 0.2 after 0.3 (v2) |

Appear: opacity 0 → 1 and 6 rise in 0.22, spring (response 0.3, damping 0.9). Leave: opacity to 0
in 0.16. Reduce Motion: fade only.

## 3. Countdown on Send (v2 §2b behaviour and scope unchanged; still needs the owner's yes)

- Ring: diameter = button's larger side + 16, at least 40. Stroke 3.5 `hand` (light `#5E5CE6`, dark
  `#7D7AFF`), round cap, drains clockwise from 12 o'clock, linear, 10. Track 3.5 black 14% (light) or
  white 22% (dark). Halo: 6.5 white at 90% under both, so it shows on blue, green or white buttons.
- Tandem's pointer rests with its tip on the button's centre, 22.
- Label: a 300 card, right edge on the ring's right edge, 12 above it (below if no room; never over
  the focused text field). Title "Sending to Maya Chen in 7" (the name exactly as the app shows it),
  second line Say “cancel” to stop, or “send now”. Buttons "Cancel" (secondary), "Send Now"
  (primary).
- Paused: ring stops and turns white 85% (light: `#D1D1D6`); title "Paused. Send it?"; second line
  I heard “…”. or You moved the mouse.; no timer.
- Sent: ring closes in 0.12, pointer presses, a 240 card "Sent to Maya Chen" with the check, 1.5.
- Cancelled: "Not sent." / "It's still in the message box." 3.
- Reduce Motion: full still ring, and a 22 badge at the ring's top right, `hand` fill, white 12
  bold number, 2 white edge, changing once a second.

## 4. The hand, tags and canvas

- Outline: 2 `hand` + 4 `handHalo`, radius 10, grows from 0.96 scale in 0.18.
- Pointer flight: as `spec.md` timings; shape and colour as above.
- Teaching tag: dark glass capsule, radius 12, 7 / 11 padding, 13 medium with the control name
  semibold: "Click **Calendar** to see Friday". 8 below the outline.
- Name tags: dark glass capsules above heads with a 6 `hand` dot. Scoreboard and countdown digit:
  dark glass, numbers bold tabular. Canvas widgets the planner draws use the same tokens (prompt
  change: give the planner the token list).

## 5. History on hover

Rest 0.35 on the island: a 440 dark glass card drops 8 below the menu bar, centred on the camera.
Header "Today" with the 14 pointer. Each exchange: your words 14/19 `text`, Tandem's answer or last
step 13/18 `text2`, 10 padding, 0.5 hairline white 10% between. At most 420 tall, scrolls.

## 6. Words

- Buttons in title case ("Send Now", "Don't Pay", "Open Settings"). Everything else sentence case.
- Steps: two to four words, verb first ("Opening TP 1351", "Pressing ←"). No "I'm", no "Let me".
- Cards say "I" ("I couldn't find a Save button here."). The island never does.
- No exclamation marks, no jokes, no "Oops", no "Hmm".
- Numbers, names and addresses exactly as the app shows them.

## 7. Menu-bar icon, setup, app icon (later; shown on the Product board)

- App icon: graphite squircle (`#2B2B30` → `#0E0E10` top to bottom, 0.5 inner white 12% edge), an
  outline white pointer behind and a filled indigo (`#9D9BFF` → `#5856D6`) pointer in front, offset
  down-right: you and Tandem, one following the other. The bicycle is retired.
- Menu-bar icon: 18 template glyph, the same two pointers in line; Working adds a 5 `hand` dot top
  right (the only non-template pixel); Off draws the front pointer hollow.
- Setup: 760 × 500 window, 200 sidebar of steps (Welcome, Permissions, AI service, Voice, Try it),
  one question per page, 26 bold title, 15 / 21 `#6E6E73` body, primary button in `#5856D6`.

## 8. What changes from v2 for the build

1. New tokens above; delete yellow, ink and paper tokens and the Atkinson font from the app.
2. Band drawing → island drawing (same panel, same room logic).
3. Cards: dark glass everywhere; new type sizes; buttons capsules.
4. Pointer: new shape and indigo; outline colour.
5. Countdown ring colour and halo.
6. Tags and canvas tokens; planner prompt gets the token list.
Nothing else in v2's build order changes.

## Not checked

- Skydive's review pause, its motion and its dark-mode look: not found in any public image.
- How the dark glass reads over a busy photo wallpaper on a real display: the boards use soft
  gradients.
- The exact spring values feel right only on the device; they are starting points.
- The boards were judged from local renders of the same markup (headless Chrome, SF Pro); the
  live canvas page itself was not opened. Viewers without SF Pro see Inter.

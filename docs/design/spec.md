# Tandem: how it looks, moves and speaks

The boards as pictures: `boards/`. Vectors: `svg/`. Typeface: `fonts/` (SIL Open Font License).
All sizes are points. Where a picture and this file differ, this file wins.

## The idea

A tandem bicycle: two riders, one direction. You steer, Tandem pedals. On a Mac that is **two
pointers**: the ink one is yours, the yellow one is Tandem's.

Four rules follow, and they settle most questions:

1. **Yellow is Tandem's hand.** Its pointer, the words it is acting on, the line round a control, a
   tick, the moment it needs your yes. Never decoration, never a background for anything else.
2. **Words turn into work.** What you say is marked yellow when Tandem picks it up and underlined
   when that part is done. Your sentence is the progress bar.
3. **Pose, not colour, says how it's going.** Solid, hollow, or lying on its side. No red boxes.
4. **Quiet means nothing is covering your work.**

What the well-made Mac apps have in common, and what we take from it: one memorable object instead
of effects; text set like someone meant it; motion only when something moved; they get out of the
way; plain words. What we avoid: orbs, glow, gradients, glass, sparkles, floating dark capsules.

## Tokens

| Name | Light | Dark | Used for |
| --- | --- | --- | --- |
| `yellow` | `#FFC700` | `#FFC700` | see rule 1 |
| `ink` | `#1A1814` | `#1A1814` | text on yellow (always ink, both modes), pointer edge |
| `stripBg` | `#FFFFFF` | `#1E1D1A` | strip. Opaque: no blur, no transparency |
| `text` | `#1A1814` | `#F4F3EE` | main text |
| `text2` | `#66635A` | `#A8A59B` | second line |
| `hairline` | ink 14% | white 14% | dividers, 1 |
| `border` | ink 16% | white 18% | strip edge, buttons, 1 |
| `windowBg` | `#FFFFFF` | `#2A2926` | setup, settings |
| `windowBg2` | `#F3F3F1` | `#343330` | sidebar, quiet button |
| `fill` | `#E4E5E2` | `#45443F` | selected sidebar row, switch off |
| `error` | `#A8261B` | `#FF9B8C` | one line of text and the field edge in setup. Never on the strip |

Contrast, measured: ink on yellow 11.3; text2 on strip 6.0 light, 6.8 dark; error 7.1 both.
Yellow on white is 1.6, so **yellow never carries meaning by itself on white**: it always has ink
text on it, an ink edge round it, or words saying the same thing.

On a yellow ground (icon, README header, social image) Tandem's pointer turns **white** with an ink
edge.

**Type.** Atkinson Hyperlegible Next (variable, weights 200 to 800) for everything Tandem hears or
says: strip, tags, setup titles and sentences, settings titles. SF Pro (system) for controls, lists,
fields, menus. Register the file at launch with `CTFontManagerRegisterFontsForURL`, in the app and in
the overlay process; if it fails, use the system font at the same sizes.

| Use | Size / line | Weight |
| --- | --- | --- |
| Heard words, answers, questions | 16 / 23 | 500 |
| Strip title (pause, trouble) | 16 / 23 | 600 |
| "Send this email?" | 17 / 23 | 700 |
| Step under way | 14 / 20 | 600 |
| Second line on the strip | 14 / 20 | 400 |
| Tag beside the pointer | 14 / 19 | 600 |
| Setup title | 27 / 29, tracking -2% | 700 |
| Setup body | 17 / 26 | 400 |
| Setup subtitle | 15 / 22 | 400 |
| Settings title | 22 / 24, tracking -2% | 700 |
| Controls and rows | 13 or 14 (system) | 400 to 600 |

**Easing.** `settle` = cubic-bezier(.2, .8, .2, 1) for anything that arrives or resizes.
`ride` = cubic-bezier(.3, .1, .2, 1) for the pointer. Nothing bounces, pulses, glows or loops, except
the caret's blink.

## 1. The strip

### Two parts

**The seat** is in the menu bar whenever Tandem is on: a caret (2.5 x 13, radius 1, `text`) and the
pointer (15 tall).
- No notch (`NSScreen.safeAreaInsets.top == 0`): both centred in the menu bar, 7 apart.
- Notch: caret 12 left of the camera housing, pointer 12 right of it (edges from
  `auxiliaryTopLeftArea` / `auxiliaryTopRightArea`).
- If a menu or status item is within 8 of where it would go, or the menu bar is hidden: no seat. The
  menu-bar icon is enough.
- While the pointer is out working the seat shows it hollow at 55%. The flying pointer starts from
  the seat, or from the step row if the strip is open, and returns there.

**The strip** hangs below only when there is something to say.

### Geometry

- Width 440 for words, answers, questions and the yes card. One-line states hug: min 200, max 440.
- While someone speaks the width is fixed at 440. It never twitches between words.
- Corners: top 0, bottom 14. Border 1, none on the top edge.
- Shadow light: 0 8 24 ink 18% + 0 1 3 ink 12%. Dark: 0 8 24 black 45% + 0 1 3 black 40%.
- Padding: words 11 top, 16 sides, 12 bottom. Step row 34 tall, 16 sides, 1 hairline above it when
  words are showing. Pointer glyph 16 tall in the step row, 18 elsewhere; gap 10 / 11.
- Small glyphs on the dark strip use a yellow edge, not ink (ink vanishes there).

### Where it hangs

Centred on the display that has the front window. Its top edge (the **rail**) is the lowest of:
- the bottom of the menu bar, and
- the bottom of the front window's tab bar or toolbar (`AXTabGroup`, `AXToolbar`; for browsers the
  address bar), **if** that bottom edge is within 160 of the top of the screen and the window spans
  the strip's width.

Read it once when the strip opens and when the front window changes. If it can't be read within
50 ms, use the menu bar. When the rail moves while the strip is open: slide, 0.2 s `settle`.
Full screen: no menu bar, same rule. Setting "The strip hangs from: Bottom" mirrors it: sits on the
Dock's top edge (or the screen's), corners swapped.

### Getting out of the way

| When | Then |
| --- | --- |
| Your pointer within 20 of it, in *hearing*, *working*, *stopped* | Folds up into the rail, 0.16 s. Back 0.6 s after you leave. |
| Same, in *answer*, *question*, *yes*, *took over*, *trouble* | Stays. Hovering an answer stops its clock. |
| Tandem is about to act on, or outlines, something under it | Slides along the rail to the nearer side until 24 clear, 0.2 s, **before** the pointer lands. No room: folds. |
| You share or record your screen | Already left out of captures (`NSWindowSharingNone`). Keep. |

Click-through in *hearing*, *working* and *stopped*. States with buttons need their own small
non-activating `NSPanel` the size of the strip: never make the full-screen overlay window clickable,
and never take the keyboard from the app in front.

### States

| State | Shows | Leaves |
| --- | --- | --- |
| Off | Nothing at all | |
| Getting ready | Step row: "Getting ready" | when ready |
| Listening | Seat only. Caret blinks, 0.53 s on, 0.53 off | |
| Hearing | Your words, newest three lines, caret after the last word | 0.4 s after Tandem has it all and the step row remains |
| Hearing + working | Words with marks, step row under them | |
| Working, quiet | Step row only | |
| No step for 1.2 s | Step row: "Thinking" | |
| Answer | Pointer + text, up to 5 lines; longer ends with "…" and a "Show all" text button (grows to 320 tall, scrolls) | after 3 s + 1 s per 14 characters, 15 s at most |
| Question | Text, 2 to 4 rows | when answered |
| Yes card | Whole strip yellow | **only** on yes or no |
| Took over | Hollow pointer, "You've got it." | on "carry on", or the next request |
| Trouble | Fallen pointer, what happened, what next | 10 s; with a button: stays |
| Stopped | Step row | 2 s |
| Switched off | Step row, hollow pointer | 1.6 s |

Opening: height 0 to full from the rail with the words fading in, 0.2 s `settle`. Height change 0.2 s
`settle`. Closing 0.16 s. Never cross-fade two texts in the same place for longer than 0.1 s.

**The caret follows the voice**: height 8 to 20 from the microphone level, eased over 80 ms, centred
on the text line. No level available: 16, steady.

### Words turn into work (the important one)

Each stretch of the transcript is in one of three states:

| | Look | Means |
| --- | --- | --- |
| plain | `text` | heard, not picked up yet |
| marked | yellow behind, ink text, radius 3, 1 up and down, 2 left and right | being done now |
| done | `text`, yellow underline 3 thick, 4 below the baseline | done |

- The mark sweeps left to right, 0.28 s `settle`, across all its lines in reading order. When done it
  drops to the underline in 0.22 s.
- The step row is always visible at the same time as the words. Today `_card` in
  `tandem/overlay/bridge.py` **drops** steps for 1.2 s after a heard word; that rule has to go.
- What the overlay needs: the text, plus spans `[start, end, "now" | "done"]` in characters. If the
  core can't tell which words a step came from, send two numbers instead: everything up to `taken` is
  marked, everything up to `done` is underlined. That is still right, only coarser.
- The recogniser may change words already marked. Keep the mark on the same word positions and never
  un-mark. If a step is cancelled its words go back to plain.
- More than three lines: drop whole words from the start, put "… " in front, keep the marks on what
  remains. The newest word is always visible.
- A step that fails: its words go back to plain, the step row says what happened.

### The yes card

- Title 17/23 bold; rule of 1, ink 35%; rows with a 52 wide label at 72% ink; the address or amount in
  bold. 13 above the buttons; buttons 32 tall, radius 8, right-aligned: outlined "no" first, ink
  "yes" last. Left of them: "or say yes or no".
- **The full address, number, file name or amount is always shown**, wrapped if long, never cut. The
  message body is cut after 3 lines.
- No timer, no countdown, no default on Return. After 60 s it stays as it is.
- Buttons are dead for the first 0.4 s, so a click meant for the app beneath can't send.

### Words on the strip

Steps are written as doing, not as orders. `describe()` in `bridge.py`:

| Action | Text |
| --- | --- |
| open | Opening Chrome |
| open a page | Going to YouTube |
| click | Clicking Share. No label: Clicking |
| double / right click | Double-clicking X / Right-clicking X |
| type | Typing "fixing a flat tyre" (cut at 48) |
| password field | Typing in the password field (never the text) |
| key | Pressing ⌘T |
| scroll | Scrolling down |
| drag | Dragging X |
| find | Looking for "Saturday" |
| window | Moving the window / Minimising the window |
| wait | Waiting for the page |
| remember | I'll remember that |
| faces | Looking for faces |

| Moment | Words |
| --- | --- |
| Starting | Getting ready |
| First time on | I'm listening. Just talk. |
| Thinking | Thinking |
| Question hint | Say it, or click one. |
| Send | Send this email? / Send this message? · Send it · Don't send |
| Delete | Delete "Trip notes"? · Delete it · Keep it |
| Buy | Pay £24.00 to Ride Shop? · Pay · Don't pay |
| Anything else risky | OK to {do it}? · Go ahead · Don't |
| Took over | You've got it. / Say "carry on" when you want me back. · Carry on |
| Stopped | Stopped. Nothing else will happen. |
| Switched off | Off. Press ⌃⌥Space when you need me. |
| Can't find it | I couldn't find a Save button here. / Point at it, or tell me another way to do this. |
| Gave up | I got stuck after opening Notes. / Want me to try again? · Try again |
| AI limit | Claude stopped answering. / Your plan's limit resets at 3:00. I can use another AI until then. · Choose another AI · Wait |
| AI key | Claude won't accept my key any more. · Open Settings |
| Offline | No internet. / I'll carry on when it's back. |
| Speech lost | I can't hear you right now. / The speech service dropped out. Trying again. |
| Mic blocked | I can't hear: the microphone is blocked. · Open Settings |
| Permission gone | macOS stopped letting me click. · Open Settings |

Voice: "I" is Tandem, "you" is the person. Short sentences. Say what happened, then what to do. No
"Oops", no "successfully", no exclamation marks. British spelling follows the repo.

## 2. The second pointer

- `svg/pointer.svg`, a 24 x 24 grid drawn at 1.09 (26.2 square). Three layers of one path: white 4.3
  wide, ink 2.4, yellow fill. Tip of the path at (4.9, 3.3) on the grid: that point goes on the target.
- **Going**: duration 0.18 s + 0.1 ms per point, at most 0.32. `ride`. Path is a quadratic curve whose
  middle is pushed sideways by 8% of the distance, at most 40, always to the left of travel.
- **Pressing**: scale to 0.84 about the tip, 0.09 s down, 0.11 back. No ring.
- **Waiting** (teaching): beside the control, never on it. After 4 s dips 6 towards it and back, 0.4 s;
  again every 6 s.
- **You've got it**: fill none, white inside, where it stopped; 40% after 3 s.
- **Fallen**: turns -90 degrees about its middle, 0.25 s.
- **Reduce Motion**: no flight, dip or fall. It fades out (0.1) and in (0.1) at the new place; strip
  and marks fade in place; the caret keeps one height; the bicycle stays put.

**Outline.** Rounded rectangle 4 outside the control; corner = control's corner + 4 (10 if unknown, at
most half the height). Ink 5.5 wide, yellow 3 on top. Acting: shown 0.24 s, gone in 0.15. Teaching:
draws itself round (stroke end 0 to 1) in 0.26 s from the corner nearest the pointer, then holds
still. No pulsing, no glow.

**Tag.** Yellow, 1 ink edge, padding 6 / 11 / 7, max 260 wide, shadow 0 3 10 ink 20%. Corners 10,
except the one nearest the pointer: 3. Sits 12 below the control; flips left or up at screen edges.
"Step 2" above in 12 bold at 70% (we don't know the total, so never "2 of 5"). One thing to do, ten
words at most: "Click Share. I'll wait." Last one: "That's it."

**Drawings.** Default colour yellow (today orange). Line 5, round ends, ink edge 1.25 each side (an ink
line of 7.5 underneath). Circle: one stroke that starts and ends at the top and overlaps by about 30
degrees, the end 10 inside the start. Arrow: bends by 12% of its length, open head with 24 long arms.
Highlight: yellow 55%, multiply on light, radius 3. Labels use the tag. Draws in 0.3 s, fades 0.2.
Named colours keep working; they keep the ink edge.

## 3. First run

One window, 600 x 620, not resizable, transparent title bar, centred on the display. Content from 36
in, 50 down. Road: a 2 line across the whole width, 22 from the bottom. Buttons 32 tall, 28 from the
right, 44 from the bottom: quiet "Back", then the main one (`text` on `windowBg`, reversed). Return
presses the main one. Closing the window keeps progress; next launch opens at the same step.

**The bicycle is the progress bar** and stands on the road at left 30. Widths: 390 on Hello and at the
end, 300 on shortcut and try, 190 between. `svg/bicycle-parts.svg` has each part as a group with an
id; `svg/bicycle-parts-missing.svg` has the ghosts (`#B4B6B0`, dark `#5A5953`).

| Part (`id`) | Arrives when |
| --- | --- |
| `frame`, `you` | there from the start |
| `tandem` | an AI is connected |
| `bell` | Microphone allowed: it hears |
| `pedals` | Accessibility allowed: it clicks and types |
| `lamp` | Screen Recording allowed: it sees |
| `brake` | Input Monitoring allowed: it stops when you take over |
| `wheels` | the shortcut is set |

A part arrives in 0.4 s `settle`: ghost out, part in from 12 above.

**Rows** (AI and speech): radio list, 2 to 6 rows of 52, group corner 10. Choosing one opens it; the
others shrink to 38 and lose their second line. Everything about a choice happens **inside its row**:
signing in, key field, waiting, error, tick. Continue is off until one works.

| Step | Words |
| --- | --- |
| 1 | **Hello, I'm Tandem.** You say what you want. I do the clicking and typing in your own apps, and I start while you're still talking. Move the mouse and I stop. Before I send, delete or buy anything, I ask. · Let's go |
| 2 | **Who does the thinking?** Tandem needs an AI behind it. Pick one you already have. |
| | Claude: Sign in with your Claude account |
| | ChatGPT: Sign in with your ChatGPT account |
| | OpenRouter: One key for most models |
| | My own key: Anthropic, OpenAI or Google |
| | On this Mac: Ollama. Private and free, slower |
| | Already signed in: "Found on this Mac" |
| 3 | **How should I hear you?** You can change this later. |
| | On this Mac: Private and free. Best in English |
| | Soniox: Quicker, better with names. Your voice goes to Soniox |
| 4 | **A few things only you can allow** macOS asks about each one. You can change your mind in System Settings. |
| | Microphone: So I can hear you. Only while I'm listening. · Let me hear you |
| | Accessibility: So I can see the buttons in your apps, and click and type for you. · Let me click and type |
| | Screen Recording: So I can look when an app can't be read. I look only while I'm working. · Let me look |
| | Input Monitoring (optional): So I notice your hand on the mouse, and stop. You can skip this one. · Let me notice you |
| 5 | **How will you call me?** Press it once and I listen. Press it again and I'm off. / Press it now to check, or press another one to use that. |
| 6 | **Let's go round the block** Press ⌃⌥Space and say / Open Notes and write "hello from the back seat". / Waiting for the shortcut · Skip this · Finish |
| end | **That was you and me.** You talked for 3 seconds. I had Notes open after 1. / I'm in the menu bar when you need me / Next time, try "show me how to…" and I'll point instead of clicking. · Finish |

The two numbers at the end are measured, never made up. If the first action came after the last word:
"Notes was open half a second after you stopped."

The sign-in rows depend on what the providers allow. A row that can't be offered honestly is left
out, not greyed. Two rows look fine.

| Trouble | Words |
| --- | --- |
| Waiting for the browser | Finish signing in in your browser. I'll notice when you're done. · Open the browser again · Cancel |
| Checking | Checking… (spinner in the row, the field stays) |
| Works | Claude answered. The key is saved on this Mac. |
| Wrong key | Anthropic says this key isn't valid. Copy it again, all of it? |
| Unknown key | I don't recognise this key. Whose is it? · Anthropic · OpenAI · Google |
| No credit | The key works, but the account has no credit left. · Open billing |
| No internet | No internet right now. · Try again |
| Provider down | Anthropic isn't answering. It may be them, not you. · Try again |
| Ollama missing | Ollama isn't on this Mac. · Get Ollama |
| Ollama stopped | Ollama isn't running. · Open Ollama · Try again |
| Speech model | Downloading the speech model, 60 of 140 MB. You can carry on meanwhile. |
| Download failed | The download stopped. · Try again |
| Speech key | Soniox didn't accept that key. Try copying it again, or use On this Mac for now. |
| macOS said no | macOS only asks once, so now it's a switch in System Settings. Find Tandem in the list and turn it on. · Open System Settings |
| Reopen | macOS wants me to close and open again for this one. We'll come back to this page. · Reopen Tandem |
| Shortcut taken | Another app already uses this one. · Use ⌃⌥T · Tap right ⌥ twice |
| Hears nothing (6 s) | I'm listening, but no sound is coming in. Microphone: {list} · Try again |
| Didn't work | **Not quite** I heard "…", but Notes didn't open. · Try again · See what happened |

Permissions: one row open at a time, others 42 tall. Check every second. On a tick: 20 circle, yellow,
ink tick, "Allowed" in `text2`, next row opens after 0.5 s. The switch drawn in "macOS said no" is a
picture, not a control. During "try it" the window moves to the left edge so the strip and Notes are
in view.

## 4. Menu bar, menu, settings, memory

**Icon**: `svg/menubar/`, 22 x 18 template images. **Solid means busy: front is you, back is Tandem.**

| File | When |
| --- | --- |
| `off` | off, starting, stopped. Use at 40% (`appearsDisabled`) |
| `listening` | on, nobody doing anything |
| `hearing` | you are speaking |
| `working` | it is working |
| `both` | both |
| `needs-you` | question or yes card |
| `stuck` | can't hear, no AI, permission missing, crashed |

Change at most every 0.3 s. No animation.

**Menu**: grey status line; Stop Listening / Start Listening ⌃⌥Space; —; Pace › (Fast, Balanced,
Deliberate); What Tandem Remembers…; Settings… ⌘,; —; Help › (Words I get wrong…, Set up again…,
Open the log, Restart Tandem); Quit Tandem ⌘Q.
Status line: Getting ready… / Listening / {the step} / Waiting for your yes / You've got it. Say
"carry on" / Off / Can't hear: the microphone is blocked / No AI connected / Stopped. Choose Start
Listening to try again.

**Settings**: 640 wide, 160 sidebar, system controls, groups with corner 10 and hairlines. General, AI,
Hearing, Memory, Permissions. Changes apply at once; if the core must restart, do it quietly.
"Before sending, deleting or buying, I always ask." is text, not a switch.

**Memory** reads `memory.json`. Groups: About you (`fact`), Your usuals (`usual`), Ways that worked
(`skill`), About your apps (`tip`); empty groups are hidden. "Forget" shows on hover and on keyboard
focus, removes at once, and the row reads "Forgotten. Undo" for 5 s. "Forget everything…" asks:
**Forget everything?** All 4 things I've learned about you. This can't be undone. · Forget everything ·
Keep (default). Empty: **Nothing yet.** Tell me something, like "always use Chrome" or "Sam means Sam
Okafor", and it shows up here.

## 5. Icon, wordmark, pictures

- `svg/icon-macos.svg` is on Apple's grid (824 in 1024) for the `.icns`; `icon-macos-small.svg` for
  32 and 16. `icon.svg`, `icon-dark.svg`, `icon-clear.svg` fill the square.
- `svg/wordmark.svg`, `-dark`, `-on-yellow`: outlines, no font needed. Lower case only here. Clear
  space: one pointer's width.
- `images/readme-header@2x.png` (1280 x 640 at 2x): use at full width at the top of the README. Alt
  text: "Two mouse pointers riding a tandem bicycle. You steer, Tandem pedals."
- `images/social-1200x627.png`: for the post. It claims "It starts before you finish"; check that this
  is true of the build being shown.

## 6. Accessibility

- Every strip text is also posted as an accessibility announcement: answers and questions at once, the
  yes card with high priority, steps not at all.
- Strip buttons and rows: reachable by VoiceOver, 32 tall at least, labels as written.
- Increase Contrast: strip border 1.5 in `text`; done underline in `text` instead of yellow.
- Reduce Transparency: nothing changes; nothing is transparent.
- No state depends on colour alone: each has its own pose or words.
- Sound: none is part of this design.

## 7. Build order

1. Strip geometry, rail, three word states, step row together with the words.
2. Pointer, outline, tag. 3. Yes card and questions in their own panel. 4. Menu-bar icon, app icon.
5. Setup. 6. Settings and memory.

Can wait without spoiling the idea: strip at the bottom, "Show all", Undo in memory, the curve of the
flight, the bicycle riding away.

## 8. For QA

Compare with `boards/`. These must hold:
- Speak for 10 s while it works: words **and** step are readable the whole time.
- No state covers a browser tab, the address bar or a menu-bar item.
- The yes card never goes away by itself, and the whole address is on it.
- Light, dark, notch, external display, full screen, Reduce Motion: one picture of each.
- Three-line transcript: newest word visible, nothing cut through the middle of a line.

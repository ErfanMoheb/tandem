# Tandem.app

A small app that owns what a terminal can't give reliably: the four macOS permissions, a global
shortcut, and a button on the screen, in the Dock and in the menu bar. It runs the Tandem core (`tandem live --control`) as a
child process, so macOS counts the core's microphone, accessibility and screen use as Tandem's own.

- **Control window** (`ControlPanel.swift`): a small window over everything: Start or Pause (the
  microphone), Stop (what is being done, only while something is), and what Tandem is doing. It never
  makes Tandem the app in front. Drag it anywhere; the cross hides it, and clicking Tandem in the Dock
  (or opening it again) brings it back.
- **The box in it** (`WriteBox.swift`): a request in writing; Return sends, Shift-Return is a new line,
  Escape gives the keyboard back. Control-Option-W puts the cursor there from any app. It has the
  keyboard only while you write: it is given back before the request runs, so that what Tandem types
  lands in the app in front. A pasted text of more than 280 characters or three lines is put aside and
  goes with the next request, written or spoken; pasted files become their paths.
- **Shortcut:** Control-Option-Space turns listening on and off.
- **Turning itself off:** after a minute in which nothing was asked of it, the microphone is closed.
  Talk that is not for Tandem does not count. Settings > General: 1 minute, 5 minutes, or never. (The
  core's `TANDEM_REST_S`; without the app the default is never.)
- **Permissions:** on first start a window lists Microphone, Accessibility, Screen Recording and
  Input Monitoring (optional), each with an Allow button. Screen Recording needs one restart of
  the app after it is granted.
- **Menu:** the current state, Start/Pause Listening, Pace, what Tandem remembers, Settings, the
  control window, Update (it is also offered by itself), Help (with the log, `~/Library/Logs/Tandem/tandem.log`), Quit.
- **Models:** `defaults write dev.tandem.Tandem planner anthropic:claude-sonnet-5-5` (also `talker`,
  `whisper`, and `speech`: `apple`, `soniox` or `whisper`; not set: the core chooses).
- **API keys** are kept in the login keychain (service `dev.tandem.Tandem`) and given to the core
  through its environment, never as arguments or in the log. On the first launch, keys found in
  `~/.config/tandem/secrets.env` are copied there. The file is left alone and still supplies any key
  the keychain does not have; when both have one, the keychain's is used.

## Continue with ChatGPT

The user's ChatGPT plan can be the AI, under OpenAI's Sign in with ChatGPT for open-source apps
(developers.openai.com/siwc/token-sharing-open-source). `ChatGPTSignIn.swift` does it: OAuth with PKCE
in the browser, answered on `http://127.0.0.1:1455/auth/callback` (any free port when 1455 is taken),
each sign-in registering Tandem with OpenAI (`client_id=dynamic_agent_client`) and using the client id
the answer brings. Ported from the owner's Mode app (same endpoints, scopes and PKCE flow). The tokens are one keychain item, `CHATGPT_ACCOUNT`;
the refresh token never leaves the app. The core gets only the access token, through its environment
(`TANDEM_CHATGPT_TOKEN`), with `planner` set to `chatgpt:<model>` (the model the plan lists, checked
with `tandem check-key chatgpt`). An access token lasts an hour and the core can't renew it, so the app
gives an idle core a new one before it runs short (a quiet restart), and before listening starts.
Signing out clears the tokens here and revokes the session at OpenAI; this Mac's host id stays, and a
saved key takes over as the AI. The core also picks the ChatGPT plan by itself when it has a token and
no planner was named (`TANDEM_CHATGPT_MODEL`, default `gpt-6.1-terra`).

Claude has no such sign-in: Anthropic doesn't allow other apps to offer Claude.ai login. After the Claude
key row, a second row, "Use Tandem from Claude Code" ("Let Claude Code drive your Mac with your Claude
plan · typed, not spoken"): its button copies the `claude mcp add ...` line for this app (its own Python
in a release build, the project's `.venv` in a development one) and shows the steps. Claude Code is then
the brain and Tandem needs no key (`docs/mcp-setup.md`, first section).

## First run

Six steps with a labelled stepper (Welcome, AI, Hearing, Permissions, Shortcut, Try it) and "Step N of
6". The AI step lists Continue with ChatGPT first, then the Claude key (and the Claude Code row), then
OpenAI and OpenRouter keys. Each permission has its own screen with a tick that follows System
Settings (checked once a second). Quit midway and setup opens on the same step and permission.
`Tandem --pictures DIR` draws every screen, light and dark.

## Build for this Mac (development)

    app/macos/build.sh               # builds, signs, installs /Applications/Tandem.app and quits a running one
    app/macos/build.sh --no-install  # only builds app/macos/build/Tandem.app
    open /Applications/Tandem.app

This build runs the core from this checkout's `.venv` (`defaults write dev.tandem.Tandem projectDir
/path` points it elsewhere), so Python changes need only "Restart Tandem".

### Updating, and keeping the permissions

"Update Tandem…" in the menu, or Update in Settings > General, runs `update.sh`: it brings this checkout
up to date with its branch, builds, puts the new app in the old one's place and opens it. Files changed
by hand are left alone (it stops and says so). The log is `~/Library/Logs/Tandem/update.log`.

A few seconds after the start, and every four hours while it runs, `newer.sh` looks whether the branch has
something newer than the installed app (`git fetch`; nothing else changes). If so, a small window in the
middle of the screen says it, with Update and Later. It comes only while the microphone is off and Tandem
does nothing, never takes the keyboard or the front, and stays away from full-screen apps. Later holds
until Tandem is opened again. Commits that change only notes or tests are not mentioned. Raise `version`
in `pyproject.toml` and `tandem/__init__.py` with a change people will notice: the window shows it.

macOS ties the permissions to the signature. An ad-hoc signature is new with every build, so without a
Developer ID run this once:

    app/macos/local-signing.sh            # --remove takes it away again

It makes a self-signed certificate in a keychain of its own, for this Mac only, and `build.sh` signs with
it from then on. Its password is in `~/.config/tandem/signing-password`: whoever can read your files
could sign another program as Tandem, which would then have Tandem's permissions.

## Build for other Macs (release)

Needs Xcode's command line tools, [uv](https://docs.astral.sh/uv/) and the network.

    app/macos/build.sh --release     # -> app/macos/build/release/Tandem.app (about 170 MB, not installed)
    app/macos/dmg.sh                 # -> app/macos/build/release/Tandem-<version>.dmg (about 45 MB)

Apple silicon, macOS 14 or later. The app carries its own Python (`Contents/Resources/python`, made
by `bundle-python.sh`): uv's standalone CPython, the packages in `requirements.lock`, and Tandem
without its evals. Nothing is written inside the app when it runs; that would break its signature.
The version comes from `pyproject.toml`; set `TANDEM_BUILD_NUMBER` to a higher number for each
release. To change or update the packages (read the diff before committing it):

    MACOSX_DEPLOYMENT_TARGET=14.0 uv pip compile pyproject.toml --extra macos --extra live --extra llm --extra mcp \
      --python-version 3.12 --python-platform aarch64-apple-darwin --only-binary :all: --generate-hashes \
      --no-annotate --custom-compile-command "see app/macos/README.md" --upgrade -o app/macos/requirements.lock

## Signing

Both builds sign with the "Developer ID Application" certificate when the keychain has one, which
keeps the permissions across rebuilds. Without one they are ad-hoc signed: macOS asks for the
permissions, and for access to the saved keys, again after every rebuild, and a release will not
open on other Macs without a warning.

A release is signed from the inside out with the hardened runtime and Apple's time stamp. The only
entitlement is the microphone (`Entitlements/microphone.entitlements`), on the app, its helpers and
Python. PyObjC, ctypes and cffi callbacks were checked to work without any other.

## Notarizing (the owner's step; nothing here sends anything to Apple)

Until this is done, Gatekeeper refuses the app on other Macs ("Unnotarized Developer ID").

    # once: an app-specific password from account.apple.com; the team id is the code in brackets shown by
    #   security find-identity -v -p codesigning      (the "Developer ID Application" line)
    xcrun notarytool store-credentials tandem --apple-id <your Apple ID> --team-id <team id>

    # for each release, after build.sh --release and dmg.sh
    DMG="$(ls app/macos/build/release/Tandem-*.dmg)"
    xcrun notarytool submit "$DMG" --keychain-profile tandem --wait
    xcrun stapler staple "$DMG"
    spctl -a -vv -t open --context context:primary-signature "$DMG"    # should say: accepted

If it is refused, `xcrun notarytool log <submission id> --keychain-profile tandem` names the files.

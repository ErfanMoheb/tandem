import AppKit
import Carbon.HIToolbox

final class AppDelegate: NSObject, NSApplicationDelegate, NSMenuDelegate {
    private let item = NSStatusBar.system.statusItem(withLength: NSStatusItem.variableLength)
    private let core = Core()
    private let setup = SetupWindow()
    private lazy var settings = SettingsWindow()
    private let panel = ControlPanel()
    private let updatePanel = UpdatePanel()
    private let menu = NSMenu()
    private var lastInFront = NSWorkspace.shared.frontmostApplication  // the last app in front that isn't Tandem
    private var steppingAside = false
    private var hotKey: HotKey?
    private var writeKey: HotKey?
    private var shortcut = Shortcut.saved(in: .standard)
    private var shortcutTaken = false

    private var state = "starting"     // the core's own word, or: starting, stopped, setup
    private var mic: Bool?             // whether it listens, once the core has said
    private var orders: [String] = []  // written before the core was ready
    private var step = ""              // what it is doing now
    private var trouble: String?       // why it can't go on; cleared when it can
    private var hearing = false
    private var wantsListening = false  // a toggle asked for before the core was ready
    private var switching: Bool?       // on or off, asked of the core and not answered yet
    private var presses = 0

    private let statusLine = NSMenuItem(title: "", action: nil, keyEquivalent: "")
    private let toggleItem = NSMenuItem(title: "Start Listening", action: #selector(toggle), keyEquivalent: "")
    private let paceMenu = NSMenu()
    private let languageMenu = NSMenu()
    private let languageItem = NSMenuItem(title: "I Speak", action: nil, keyEquivalent: "")
    private let stopItem = NSMenuItem(title: "Stop This", action: #selector(stopTask), keyEquivalent: "")
    private let panelItem = NSMenuItem(title: "Show the Start Button", action: #selector(togglePanel), keyEquivalent: "")

    func applicationDidFinishLaunching(_ notification: Notification) {
        buildMenu()
        NSApp.mainMenu = mainMenu()
        shortcutTaken = !register(shortcut)
        registerWriteKey()
        core.shortcut = shortcut
        connectPanel()

        core.onMessage = { [weak self] in self?.handle($0) }
        core.onExit = { [weak self] in self?.coreStopped($0) }
        let center = NSWorkspace.shared.notificationCenter
        for name in [NSWorkspace.didLaunchApplicationNotification, NSWorkspace.didActivateApplicationNotification] {
            center.addObserver(forName: name, object: nil, queue: .main) { [weak self] note in
                let app = note.userInfo?[NSWorkspace.applicationUserInfoKey] as? NSRunningApplication
                if app?.bundleIdentifier == "com.apple.Notes" { self?.setup.model?.notesIsOpen() }
                if note.name == NSWorkspace.didActivateApplicationNotification, app != .current { self?.lastInFront = app }
            }
        }
        setup.prepare = { [weak self] in self?.connect($0) }
        setup.onClosed = { [weak self] in self?.setupClosed() }
        settings.model.onCoreChange = { [weak self] in self?.restart() }
        settings.model.onMenuChange = { [weak self] in self?.render() }
        settings.model.onEditWords = { [weak self] in self?.editVocabulary() }
        settings.model.setShortcut = { [weak self] in self?.change(to: $0) ?? false }
        settings.onClosed = { [weak self] in self?.stepAsideSoon() }
        Updater.shared.onChange = { [weak self] in self?.updateChanged() }
        Updater.shared.watch()

        Timer.scheduledTimer(withTimeInterval: 60, repeats: true) { [weak self] _ in self?.renewToken() }
        // a plugin's sign-in (key, OAuth or none) is in its manifest: read the list before deciding
        if Choices(defaults: .standard).pluginID != nil {
            render()
            PluginCatalogStore.shared.reload { [weak self] _ in self?.decideAtLaunch() }
        } else if usesClaudeCode, ClaudeCLI.saved() == nil {
            render()
            ClaudeCLI.locate { [weak self] _ in self?.decideAtLaunch() }  // it may have moved
        } else {
            decideAtLaunch()
            PluginCatalogStore.shared.reload()
        }
    }

    private func decideAtLaunch() {
        if isReady { UserDefaults.standard.set(true, forKey: "setupDone") }  // it worked before there was a setup
        if !UserDefaults.standard.bool(forKey: "setupDone") {
            state = "setup"
            render()
            setup.show()
        } else if isReady {
            startCore()
        } else {
            state = "stopped"
            render()
            showWhatIsMissing()
        }
    }

    // MARK: the control window and the Dock

    private func connectPanel() {
        panel.model.onToggle = { [weak self] in self?.toggle() }
        panel.model.onMenu = { [weak self] in
            // (after the click has ended: the menu runs its own loop)
            DispatchQueue.main.async { self?.menu.popUp(positioning: nil, at: NSEvent.mouseLocation, in: nil) }
        }
        panel.model.onHide = { [weak self] in self?.showPanel(false) }
        panel.model.onStop = { [weak self] in self?.stopTask() }
        let write = panel.model.write
        write.onSend = { [weak self] in self?.order($0) }
        write.onPasted = { [weak self] in self?.core.send("pasted", $0) }
        write.onLeave = { [weak self] in self?.panel.leaveKeyboard() }
        if !UserDefaults.standard.bool(forKey: "panelHidden") { panel.show() }
    }

    private func showPanel(_ on: Bool) {
        UserDefaults.standard.set(!on, forKey: "panelHidden")
        if on { panel.show() } else { panel.hide() }
        render()
    }

    @objc private func togglePanel() { showPanel(!panel.isVisible) }

    /// Clicked in the Dock, or opened again from Applications.
    func applicationShouldHandleReopen(_ sender: NSApplication, hasVisibleWindows: Bool) -> Bool {
        showPanel(true)
        return true
    }

    /// Without a window of its own open, Tandem must never be the app in front: "open a new tab"
    /// would be meant for Tandem.
    func applicationDidBecomeActive(_ notification: Notification) { stepAsideSoon() }

    private func stepAsideSoon() {
        DispatchQueue.main.async { [weak self] in
            guard let self, NSApp.isActive, !self.setup.isOpen, !self.settings.isOpen else { return }
            if let app = self.lastInFront, app != .current, !app.isTerminated {
                NSApp.yieldActivation(to: app)
                if app.activate(from: .current) { return }
            }
            self.steppingAside = true  // no app to go back to: macOS chooses one when this one hides
            NSApp.hide(nil)
        }
    }

    func applicationDidHide(_ notification: Notification) {
        guard steppingAside else { return }
        steppingAside = false
        NSApp.unhideWithoutActivation()  // so that VoiceOver still finds the control window
    }

    func applicationDockMenu(_ sender: NSApplication) -> NSMenu? {
        let menu = NSMenu()
        add(toggleItem.title, #selector(toggle), to: menu)
        add("Settings…", #selector(openSettings), to: menu)
        return menu
    }

    private func updateChanged() {
        if case .failed(let why) = Updater.shared.phase { NSLog("Tandem: %@", why) }
        render()
    }

    @objc private func update() {
        Updater.shared.start()
        settings.show(.general)  // it says there how it went
    }

    func applicationWillTerminate(_ notification: Notification) {
        core.stop()
    }

    // MARK: written requests

    /// The keyboard goes back to the app in front first: what Tandem types must land there. The core
    /// watches for your hands, so it hears of the request once the key or the click is over.
    private func order(_ text: String) {
        panel.leaveKeyboard()
        guard isReady else {
            panel.model.write.text = text
            return toggle()  // says and shows what is missing
        }
        if !core.isRunning || (state == "off" && chatGPTTokenIsShort) {
            orders.append(text)
            startCore()
        } else if state == "starting" {
            orders.append(text)
        } else {
            DispatchQueue.main.asyncAfter(deadline: .now() + 0.15) { [weak self] in self?.core.send("say", text) }
        }
    }

    /// The core is ready: what was written and pasted meanwhile, or before a restart.
    private func catchUp() {
        if let pasted = panel.model.write.pasted { core.send("pasted", pasted) }
        for text in orders { core.send("say", text) }
        orders = []
    }

    @objc private func stopTask() { core.send("stop") }

    @objc private func startWriting() {
        if panel.isWriting { panel.leaveKeyboard() } else { showPanel(true); panel.write() }
    }

    // MARK: what is needed before it can work

    private var usesChatGPT: Bool { Choices(defaults: .standard).usesChatGPT }

    /// The provider plugin chosen as the AI, if it is still a valid one.
    private var plugin: PluginInfo? {
        Choices(defaults: .standard).pluginID.flatMap { PluginCatalogStore.shared.catalog.plugin($0) }
    }

    private var usesClaudeCode: Bool { Choices(defaults: .standard).usesClaudeCode }

    private var hasAI: Bool {
        if usesChatGPT { return ChatGPTAccount.shared.isSignedIn }
        if usesClaudeCode { return ClaudeCLI.saved() != nil }
        if Choices(defaults: .standard).pluginID != nil {
            guard let p = plugin else { return false }
            switch p.auth.kind {
            case "key": return !(Keychain.get(PluginAccounts.keychainName(p.id)) ?? "").isEmpty
            case "oauth": return PluginAccounts.shared.isSignedIn(p.id)
            default: return true
            }
        }
        let planner = UserDefaults.standard.string(forKey: "planner") ?? ""
        if !planner.isEmpty, !Provider.ais.contains(where: { planner.hasPrefix($0.rawValue + ":") }) { return true }  // set by hand
        return !(Keychain.get(Choices(defaults: .standard).ai.keyName) ?? "").isEmpty
    }

    private var isReady: Bool { hasAI && Permission.missingRequired.isEmpty }

    private func showWhatIsMissing() {
        if setup.isOpen || !UserDefaults.standard.bool(forKey: "setupDone") { setup.show() } else {
            settings.show(hasAI ? .permissions : .ai)
        }
    }

    // MARK: setup

    private func connect(_ model: SetupModel) {
        if shortcutTaken { model.shortcutIsTaken() }
        model.setShortcut = { [weak self] in self?.change(to: $0) ?? false }
        model.onStartCore = { [weak self] in self?.restart(listenAgain: false) }
        model.onToggle = { [weak self] in self?.toggle() }
        model.onReopen = { relaunch() }
        model.onOpenLog = { [weak self] in self?.openLog() }
    }

    private func setupClosed() {
        if isReady, !core.isRunning, UserDefaults.standard.bool(forKey: "setupDone") { startCore() }
        render()
        stepAsideSoon()
    }

    // MARK: the shortcut

    private func register(_ new: Shortcut) -> Bool {
        hotKey = nil  // let go of the old one first: registering the same keys twice fails
        if new.isDoubleTap { return true }  // the core listens for that one
        hotKey = HotKey(keyCode: new.keyCode, modifiers: new.modifiers) { [weak self] in self?.shortcutPressed() }
        return hotKey != nil
    }

    /// Without it when the keys are taken: a click in the box does the same.
    private func registerWriteKey() {
        writeKey = nil
        if shortcut != .write {
            writeKey = HotKey(keyCode: Shortcut.write.keyCode, modifiers: Shortcut.write.modifiers) { [weak self] in self?.startWriting() }
        }
        panel.model.writeShortcut = writeKey == nil ? "" : Shortcut.write.label
    }

    private func change(to new: Shortcut) -> Bool {
        writeKey = nil  // (it may be the one that is asked for)
        defer { registerWriteKey() }
        guard register(new) else {
            shortcutTaken = !register(shortcut)
            return false
        }
        let changed = new != shortcut
        (shortcut, shortcutTaken) = (new, false)
        core.shortcut = new
        if changed, core.isRunning { restart() }  // the core watches for two taps, and names the keys on screen
        render()
        return true
    }

    private func shortcutPressed() {
        if let model = setup.model, setup.isOpen, model.step.rawValue < SetupStep.tryIt.rawValue {
            if model.step == .shortcut { model.shortcutPressed() } else { setup.show() }
            return
        }
        toggle()
    }

    // MARK: menu

    private func buildMenu() {
        menu.delegate = self
        menu.autoenablesItems = false
        statusLine.isEnabled = false
        menu.addItem(statusLine)
        toggleItem.target = self
        menu.addItem(toggleItem)
        stopItem.target = self
        menu.addItem(stopItem)
        let write = add("Write to Tandem…", #selector(startWriting), Shortcut.write.menuKey, to: menu)
        write.keyEquivalentModifierMask = Shortcut.write.menuFlags
        menu.addItem(.separator())
        let pace = NSMenuItem(title: "Pace", action: nil, keyEquivalent: "")
        for (title, value) in [("Fast", "fast"), ("Balanced", "balanced"), ("Deliberate", "deliberate")] {
            let item = add(title, #selector(setPace(_:)), to: paceMenu)
            item.representedObject = value
        }
        pace.submenu = paceMenu
        menu.addItem(pace)
        for (title, value) in Core.languages {
            let item = add(title, #selector(setLanguages(_:)), to: languageMenu)
            item.representedObject = value
        }
        languageItem.submenu = languageMenu
        menu.addItem(languageItem)
        add("What Tandem Remembers…", #selector(openMemory), to: menu)
        add("Settings…", #selector(openSettings), ",", to: menu)
        panelItem.target = self
        menu.addItem(panelItem)
        if Updater.isOffered { add("Update Tandem…", #selector(update), to: menu) }
        menu.addItem(.separator())
        let help = NSMenuItem(title: "Help", action: nil, keyEquivalent: "")
        let helpMenu = NSMenu()
        add("Words I get wrong…", #selector(editVocabulary), to: helpMenu)
        add("Set up again…", #selector(setUpAgain), to: helpMenu)
        add("Open the log", #selector(openLog), to: helpMenu)
        add("Restart Tandem", #selector(restartFromMenu), to: helpMenu)
        help.submenu = helpMenu
        menu.addItem(help)
        menu.addItem(withTitle: "Quit Tandem", action: #selector(NSApplication.terminate(_:)), keyEquivalent: "q")
        item.menu = menu
    }

    @discardableResult private func add(_ title: String, _ action: Selector, _ key: String = "", to menu: NSMenu) -> NSMenuItem {
        let item = menu.addItem(withTitle: title, action: action, keyEquivalent: key)
        item.target = self
        return item
    }

    /// Seen only while Settings or the setup is open; without it ⌘V would not paste a key into a field.
    private func mainMenu() -> NSMenu {
        let main = NSMenu()
        let app = NSMenu(), edit = NSMenu(title: "Edit"), window = NSMenu(title: "Window")
        add("Settings…", #selector(openSettings), ",", to: app)
        app.addItem(withTitle: "Quit Tandem", action: #selector(NSApplication.terminate(_:)), keyEquivalent: "q")
        edit.addItem(withTitle: "Undo", action: Selector(("undo:")), keyEquivalent: "z")
        edit.addItem(withTitle: "Cut", action: #selector(NSText.cut(_:)), keyEquivalent: "x")
        edit.addItem(withTitle: "Copy", action: #selector(NSText.copy(_:)), keyEquivalent: "c")
        edit.addItem(withTitle: "Paste", action: #selector(NSText.paste(_:)), keyEquivalent: "v")
        edit.addItem(withTitle: "Select All", action: #selector(NSText.selectAll(_:)), keyEquivalent: "a")
        window.addItem(withTitle: "Minimise", action: #selector(NSWindow.performMiniaturize(_:)), keyEquivalent: "m")
        window.addItem(withTitle: "Close", action: #selector(NSWindow.performClose(_:)), keyEquivalent: "w")
        for menu in [app, edit, window] {
            let item = NSMenuItem(title: menu.title, action: nil, keyEquivalent: "")
            item.submenu = menu
            main.addItem(item)
        }
        return main
    }

    // MARK: what it shows

    private var isOn: Bool { ControlLook.isOn(state) && mic != false }

    /// The picture in the menu bar. Solid means busy: front is you, back is Tandem.
    private var glyph: String {
        if trouble != nil { return "stuck" }
        switch state {
        case "confirm": return "needs-you"
        case "working", "thinking", "acting": return hearing ? "both" : "working"
        case "off", "starting", "stopped", "setup": return "off"
        default: return hearing ? "hearing" : "listening"
        }
    }

    private var status: String {
        if let trouble { return trouble }
        switch state {
        case "setup": return "Not set up yet"
        case "starting": return "Getting ready…"
        case "stopped": return "Stopped. Start listening to try again."
        case "off": return "Off"
        case "confirm": return "Waiting for your yes"
        case "paused": return "You’ve got it · say “carry on”"
        case "working", "thinking", "acting":
            return step.isEmpty ? "Working" : step.count > 48 ? step.prefix(47) + "…" : step
        default: return "Listening"
        }
    }

    private var shown = ""
    private var lastChange = Date.distantPast
    private var waitingToDraw = false

    private func render() {
        let look = ControlLook.of(state: state, mic: mic, step: step, trouble: trouble, hearing: hearing, coming: wantsListening,
                                  updating: Updater.shared.phase == .working, switching: switching, shortcut: shortcut.label)
        if panel.model.look != look { panel.model.look = look }
        panelItem.state = panel.isVisible ? .on : .off
        toggleItem.title = look.isOn ? "Pause Listening" : "Start Listening"
        stopItem.isHidden = !look.canStop
        toggleItem.keyEquivalent = shortcut.menuKey
        toggleItem.keyEquivalentModifierMask = shortcut.menuFlags
        statusLine.title = status
        statusLine.image = dot(for: glyph)
        item.button?.toolTip = "Tandem: \(status)"
        item.button?.setAccessibilityLabel("Tandem: \(status)")
        let pace = Core.setting("speed", default: "balanced")
        for item in paceMenu.items { item.state = (item.representedObject as? String) == pace ? .on : .off }
        languageItem.isHidden = settings.model.speech != "soniox"
        for item in languageMenu.items { item.state = (item.representedObject as? String) == settings.model.languages ? .on : .off }
        drawGlyph()
        updatePanel.show(Updater.windowIsDue(newer: Updater.shared.newer, state: state, coming: wantsListening, switching: switching))
    }

    /// The small dot before the state in the menu: green when on, coral while Tandem acts or waits
    /// for you, orange when stuck, grey when off.
    private func dot(for glyph: String) -> NSImage {
        let colour: NSColor
        switch glyph {
        case "listening", "hearing": colour = .systemGreen
        case "working", "both", "needs-you": colour = NSColor(name: nil) {
            $0.bestMatch(from: [.aqua, .darkAqua]) == .darkAqua ? NSColor(hex: 0xFF7A5A) : NSColor(hex: 0xE8603C)
        }
        case "stuck": colour = .systemOrange
        default: colour = .tertiaryLabelColor
        }
        let image = NSImage(size: NSSize(width: 8, height: 8), flipped: false) { rect in
            colour.setFill()
            NSBezierPath(ovalIn: rect).fill()
            return true
        }
        image.accessibilityDescription = nil
        return image
    }

    /// At most one change every 0.3 s, always ending on the newest.
    private func drawGlyph() {
        let name = glyph
        guard name != shown, !waitingToDraw else { return }
        let wait = 0.3 - Date().timeIntervalSince(lastChange)
        if wait > 0 {
            waitingToDraw = true
            DispatchQueue.main.asyncAfter(deadline: .now() + wait) { [weak self] in
                self?.waitingToDraw = false
                self?.drawGlyph()
            }
            return
        }
        (shown, lastChange) = (name, Date())
        item.button?.image = Theme.glyph(name)
        item.button?.appearsDisabled = name == "off"
    }

    func menuWillOpen(_ menu: NSMenu) { render() }

    // MARK: the core

    private func handle(_ m: Core.Message) {
        switch m.type {
        case "state":
            let first = state == "starting"
            mic = m.mic ?? mic
            if let asked = switching, ControlLook.answers(m.state, mic: m.mic, to: asked) { switching = nil }
            if m.state == "hearing" { hearing = true } else {
                hearing = false  // (sent again with the next word)
                state = m.state
                step = m.text
            }
            if m.state == "listening" || m.state == "working" { trouble = nil }
            if first && wantsListening {  // the shortcut was pressed while it was loading
                wantsListening = false
                press()
            }
            if first { catchUp() }
            setup.model?.coreSays(m.state)
        case "pasted":
            panel.model.write.taken()
        case "log":
            if m.text.hasPrefix("NOT listening") || m.text.hasPrefix("microphone problem") {
                trouble = Permission.microphone.isGranted ? "Can’t hear: no sound from the microphone" : "Can’t hear: the microphone is blocked"
                setup.model?.cannotHear()
            } else if let said = SetupModel.heard(in: m.text) {
                setup.model?.heard(said)
            }
        case "timing":  // text: "<ms from first to last word> <ms from first word to the first action>"
            let ms = m.text.split(separator: " ").compactMap { Double($0) }
            if ms.count == 2 { setup.model?.measured(talked: ms[0], opened: ms[1]) }
        default:
            break
        }
        render()
    }

    /// With the ChatGPT plan, a token good for a while goes to the core first (it can't refresh one).
    private func startCore() {
        state = "starting"
        mic = nil
        switching = nil
        trouble = nil
        core.providerToken = nil
        core.claudeBin = nil
        if usesClaudeCode {
            core.chatGPTToken = nil
            guard let claude = ClaudeCLI.saved() else { return stopFor("Claude Code isn’t on this Mac any more. Install it, or choose another AI.") }
            core.claudeBin = claude
            return launchCore()
        }
        if Choices(defaults: .standard).pluginID != nil {
            core.chatGPTToken = nil
            return startWithPlugin()
        }
        guard usesChatGPT else {
            core.chatGPTToken = nil
            return launchCore()
        }
        render()
        ChatGPTAccount.shared.freshToken(minimumLife: 45 * 60) { [weak self] token, problem in
            guard let self else { return }
            guard let token else {
                self.core.stop()
                self.state = "stopped"
                self.trouble = problem ?? ChatGPTAuth.signInAgain
                self.setup.model?.coreSays("stopped")
                return self.render()
            }
            self.core.chatGPTToken = token
            self.launchCore()
        }
    }

    /// A plugin's credential goes to the core as TANDEM_PROVIDER_TOKEN_<ID>: its key, or an OAuth
    /// access token refreshed first when it is getting old; nothing for "none".
    private func startWithPlugin() {
        guard let p = plugin else { return stopFor("The AI plugin you chose can’t be used now. Choose another in Settings.") }
        switch p.auth.kind {
        case "key":
            guard let key = Keychain.get(PluginAccounts.keychainName(p.id)), !key.isEmpty else { return stopFor("No AI connected") }
            core.providerToken = (p.tokenEnv, key)
            launchCore()
        case "oauth":
            render()
            PluginAccounts.shared.freshToken(p, margin: 45 * 60) { [weak self] token, problem in
                guard let self else { return }
                guard let token else { return self.stopFor(problem ?? "\(p.title) needs you to sign in again.") }
                self.core.providerToken = (p.tokenEnv, token)
                self.launchCore()
            }
        default:
            launchCore()
        }
    }

    private func stopFor(_ problem: String) {
        core.stop()
        state = "stopped"
        trouble = problem
        setup.model?.coreSays("stopped")
        render()
    }

    /// ChatGPT's and OAuth plugins' access tokens run out and the core can't renew them: while the
    /// core is idle, give it a new one before the old one runs short (a quiet restart, as after a
    /// change in Settings).
    private func renewToken() {
        guard core.isRunning, state == "off", !wantsListening, tokenRunsShort(chatGPT: 20 * 60, plugin: 20 * 60) else { return }
        startCore()
    }

    private func tokenRunsShort(chatGPT: Double, plugin margin: Double) -> Bool {
        let now = Date().timeIntervalSince1970
        if usesChatGPT { return ChatGPTAccount.shared.expiresAt - now < chatGPT }
        // without a refresh token a restart wouldn't bring a newer one
        guard let p = plugin, p.auth.kind == "oauth", PluginAccounts.shared.canRefresh(p.id) else { return false }
        return PluginOAuth.refreshDue(expiresAt: PluginAccounts.shared.expiresAt(p.id), lifetime: PluginAccounts.shared.lifetime(p.id),
                                      now: now, margin: margin)
    }

    private var chatGPTTokenIsShort: Bool { tokenRunsShort(chatGPT: 15 * 60, plugin: 15 * 60) }

    private func launchCore() {
        if let problem = core.restart() {  // starts it when it isn’t running
            NSLog("Tandem: %@", problem)
            state = "stopped"
            trouble = "Part of Tandem is missing. Install it again."
            setup.model?.coreSays("stopped")
        }
        render()
    }

    private func coreStopped(_ code: Int32) {
        hearing = false
        switching = nil
        mic = nil
        state = "stopped"
        if code != 0 { trouble = "Stopped. Start listening to try again." }
        setup.model?.coreSays("stopped")
        render()
    }

    /// The core reads its keys and settings when it starts, so a change means a quiet restart.
    private func restart(listenAgain: Bool = true) {
        if listenAgain, isOn { wantsListening = true }
        guard isReady else {
            if core.isRunning { core.stop() }
            if !hasAI { trouble = "No AI connected" }
            return render()
        }
        startCore()
    }

    // MARK: actions

    @objc private func toggle() {
        if !isReady {
            if !hasAI { trouble = "No AI connected" } else { trouble = "\(Permission.missingRequired[0].title) is switched off" }
            render()
            return showWhatIsMissing()
        }
        if !core.isRunning || (state == "off" && chatGPTTokenIsShort) {
            wantsListening = true
            startCore()
        } else if state == "starting" {
            wantsListening.toggle()
            render()
        } else {
            press()
        }
    }

    /// Shown at once, and a second press before the core has answered does not undo the first.
    private func press() {
        guard switching == nil else { return }
        switching = !isOn
        presses += 1
        let this = presses
        render()
        core.send(isOn ? "off" : "on")
        DispatchQueue.main.asyncAfter(deadline: .now() + 6) { [weak self] in  // no answer: let it be pressed again
            guard let self, self.presses == this, self.switching != nil else { return }
            self.switching = nil
            self.render()
        }
    }

    @objc private func setPace(_ sender: NSMenuItem) { settings.model.pace = sender.representedObject as? String ?? "balanced" }
    @objc private func setLanguages(_ sender: NSMenuItem) { settings.model.languages = sender.representedObject as? String ?? Core.languagesDefault }
    @objc private func openMemory() { settings.show(.memory) }
    @objc private func openSettings() { settings.show() }
    @objc private func setUpAgain() { setup.show(at: .hello) }
    @objc private func restartFromMenu() { restart() }
    @objc private func openLog() { NSWorkspace.shared.open(URL(fileURLWithPath: core.logPath)) }

    /// Words the user wants recognised (their name, contacts, products): one per line.
    @objc private func editVocabulary() {
        let dir = FileManager.default.homeDirectoryForCurrentUser.appendingPathComponent(".config/tandem")
        let file = dir.appendingPathComponent("vocabulary.txt")
        if !FileManager.default.fileExists(atPath: file.path) {
            try? FileManager.default.createDirectory(at: dir, withIntermediateDirectories: true)
            let help = "# One word or name per line (your name, people you mention, product names).\n"
                + "# With Soniox as your ears, this list is sent to Soniox so the words are heard correctly.\n"
                + "# Choose Help > Restart Tandem after editing.\n"
            try? help.write(to: file, atomically: true, encoding: .utf8)
        }
        let editor = URL(fileURLWithPath: "/System/Applications/TextEdit.app")
        NSWorkspace.shared.open([file], withApplicationAt: editor, configuration: NSWorkspace.OpenConfiguration())
    }
}

// `Tandem --pictures <folder>`: every screen and state as PNGs, drawn off screen.
if let i = CommandLine.arguments.firstIndex(of: "--pictures"), CommandLine.arguments.count > i + 1 {
    Pictures.run(CommandLine.arguments[i + 1])
}

// `Tandem --mic-test <seconds> <file> [--raw]`: record the microphone helper to a file and exit.
// Lets the echo cancellation be measured with the app's own microphone permission.
if let i = CommandLine.arguments.firstIndex(of: "--mic-test"), CommandLine.arguments.count > i + 2 {
    let path = CommandLine.arguments[i + 2]
    FileManager.default.createFile(atPath: path, contents: nil)
    let helper = Process()
    helper.executableURL = URL(fileURLWithPath: Bundle.main.bundlePath + "/Contents/MacOS/tandem-mic")
    helper.arguments = CommandLine.arguments.contains("--raw") ? ["--raw"] : []
    helper.standardOutput = try? FileHandle(forWritingTo: URL(fileURLWithPath: path))
    try? helper.run()
    Thread.sleep(forTimeInterval: Double(CommandLine.arguments[i + 1]) ?? 5)
    helper.terminate()
    exit(0)
}

let app = NSApplication.shared
let delegate = AppDelegate()
app.delegate = delegate
app.setActivationPolicy(.regular)  // in the Dock, so it can be found when the menu bar has no room for it
app.run()

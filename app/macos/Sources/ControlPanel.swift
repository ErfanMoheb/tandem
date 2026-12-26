import AppKit
import Combine
import SwiftUI

/// What the control window says, worked out from the app's state. No drawing, so it can be tested.
struct ControlLook: Equatable {
    enum Light { case off, on, busy, stuck }
    var title = "Getting ready…"
    var detail = ""
    var light = Light.off
    /// The button pauses; otherwise it starts.
    var isOn = false
    /// Something is being done that Stop can end.
    var canStop = false

    static func isOn(_ state: String) -> Bool { !["off", "starting", "stopped", "setup"].contains(state) }

    /// `state` is the core's own word (or starting, stopped, setup); `coming`: listening was asked
    /// for while the core is still loading; `switching`: the button was pressed and the core has not
    /// answered yet (opening the microphone takes about a second); `mic`: whether it listens, when
    /// the core has said so (a written request runs with the microphone off).
    static func of(state: String, mic: Bool? = nil, step: String = "", trouble: String? = nil, hearing: Bool = false,
                   coming: Bool = false, updating: Bool = false, switching: Bool? = nil,
                   shortcut: String) -> ControlLook {
        var look = plain(state: state, mic: mic, step: step, trouble: trouble, hearing: hearing, coming: coming,
                         updating: updating, switching: switching, shortcut: shortcut)
        look.canStop = ["working", "thinking", "acting", "confirm"].contains(state)
        return look
    }

    private static func plain(state: String, mic: Bool?, step: String, trouble: String?, hearing: Bool, coming: Bool,
                              updating: Bool, switching: Bool?, shortcut: String) -> ControlLook {
        let on = isOn(state) && mic != false || (state == "starting" && coming)
        if updating { return ControlLook(title: "Updating…", detail: "It reopens by itself", light: .busy, isOn: on) }
        if let switching {
            return ControlLook(title: switching ? "Starting…" : "Pausing…", detail: "One moment",
                               light: switching ? .busy : .off, isOn: switching)
        }
        if let trouble { return ControlLook(title: on ? "Something is wrong" : "Off", detail: trouble, light: .stuck, isOn: on) }
        switch state {
        case "setup": return ControlLook(title: "Not set up yet", detail: "Start opens the setup")
        case "starting": return ControlLook(title: "Getting ready…", detail: coming ? "Then I listen" : "Microphone off", isOn: on)
        case "off", "stopped": return ControlLook(title: "Paused", detail: "Microphone off · \(shortcut)")
        case "confirm": return ControlLook(title: "Waiting for your yes", detail: on ? "Say or write yes or no" : "Write yes or no", light: .busy, isOn: on)
        case "paused": return ControlLook(title: "You’ve got it", detail: on ? "Say “carry on” and I go on" : "Write “carry on” and I go on", light: .on, isOn: on)
        case "working", "thinking", "acting":
            return ControlLook(title: "Working", detail: step.isEmpty ? "Stop ends it" : step, light: .busy, isOn: on)
        default: return ControlLook(title: hearing ? "Hearing you" : "Listening", detail: "Just talk", light: .on, isOn: on)
        }
    }
}

extension ControlLook {
    /// Whether the core's word answers the press: on, or off again when it could not start. While
    /// pausing, only "off" does (what it was doing may still end first).
    static func answers(_ state: String, mic: Bool? = nil, to switching: Bool) -> Bool {
        guard state != "hearing" else { return false }
        guard let mic else { return switching || !isOn(state) }
        return mic == switching || state == "off"
    }
}

final class ControlModel: ObservableObject {
    @Published var look = ControlLook()
    let write = WriteModel()
    @Published var writeShortcut = ""
    var onToggle: () -> Void = {}
    var onStop: () -> Void = {}
    var onMenu: () -> Void = {}
    var onHide: () -> Void = {}
}

struct ControlView: View {
    static let width: CGFloat = 350
    @ObservedObject var model: ControlModel
    @ObservedObject var write: WriteModel

    init(model: ControlModel) { (self.model, self.write) = (model, model.write) }

    static func height(_ write: WriteModel) -> CGFloat { 58 + WriteBox.height(lines: write.lines, pasted: write.pasted != nil) + 10 }

    var body: some View {
        VStack(spacing: 0) {
            controls.frame(height: 58)
            WriteBox(model: write, shortcut: model.writeShortcut).padding(.horizontal, 10).padding(.bottom, 10)
        }
        .frame(width: Self.width, height: Self.height(write), alignment: .top)
        .background(RoundedRectangle(cornerRadius: 18, style: .continuous).fill(Theme.windowBg))
        .overlay(RoundedRectangle(cornerRadius: 18, style: .continuous).strokeBorder(Theme.hairline, lineWidth: 1))
    }

    private var controls: some View {
        let look = model.look
        return HStack(spacing: 10) {
            Circle().fill(colour(look.light)).frame(width: 10, height: 10).accessibilityHidden(true)
            VStack(alignment: .leading, spacing: 1) {
                Text(look.title).font(.system(size: 13, weight: .semibold)).foregroundStyle(Theme.text).lineLimit(1)
                Text(look.detail).font(.system(size: 11)).foregroundStyle(Theme.text2).lineLimit(2)
            }
            .truncationMode(.tail)
            .frame(maxWidth: .infinity, alignment: .leading)
            .help(look.detail)
            .accessibilityElement(children: .combine)
            if look.canStop {
                Button(action: model.onStop) {
                    Image(systemName: "stop.fill").font(.system(size: 12, weight: .semibold)).foregroundStyle(Theme.text)
                        .frame(width: 32, height: 32).background(Circle().fill(Theme.group)).contentShape(Circle())
                }
                .accessibilityLabel("Stop").help("Stop this. The microphone stays as it is")
            }
            Button(action: model.onToggle) {
                Label(look.isOn ? "Pause" : "Start", systemImage: look.isOn ? "pause.fill" : "play.fill")
                    .font(.system(size: 13, weight: .semibold))
                    .foregroundStyle(look.isOn ? Color(hex: 0x1D1D1F) : .white)  // on coral never white
                    .frame(width: 86, height: 32)
                    .background(Capsule().fill(look.isOn ? Theme.coral : Color.accentColor))
                    .contentShape(Capsule())
            }
            .accessibilityHint(look.isOn ? "Closes the microphone and stops what Tandem is doing" : "Opens the microphone")
            VStack(spacing: 6) {
                small("xmark", "Hide this window", model.onHide)
                small("ellipsis", "More", model.onMenu)
            }
        }
        .buttonStyle(.plain)
        .padding(.leading, 16).padding(.trailing, 10)
    }

    private func small(_ symbol: String, _ words: String, _ action: @escaping () -> Void) -> some View {
        Button(action: action) {
            Image(systemName: symbol).font(.system(size: 10, weight: .bold)).foregroundStyle(Theme.text2)
                .frame(width: 22, height: 20).contentShape(Rectangle())
        }
        .help(words).accessibilityLabel(words)
    }

    private func colour(_ light: ControlLook.Light) -> Color {
        switch light {
        case .off: return Color(nsColor: .tertiaryLabelColor)
        case .on: return Color(nsColor: .systemGreen)
        case .busy: return Theme.coral
        case .stuck: return Color(nsColor: .systemOrange)
        }
    }
}

/// A small window over everything: Start or Pause, what Tandem is doing, and a box to write in. The
/// menu-bar icon can end up behind the camera or among too many others; this can't. It never makes
/// Tandem the app in front, so what is being worked on stays where it is, and it takes the keyboard
/// only while you write in the box.
final class ControlPanel {
    let model = ControlModel()
    private var panel: Floating?
    private var watching: [AnyCancellable] = []
    private static let place = "TandemControl"
    /// The mark on every event Tandem's own hands post (tandem/platforms/macos/constants.py).
    static let ownMark: Int64 = 0x5441_4E44

    var isVisible: Bool { panel?.isVisible ?? false }

    func show() {
        let panel = panel ?? make()
        self.panel = panel
        if !NSScreen.screens.contains(where: { $0.visibleFrame.intersects(panel.frame) }) { putInCorner(panel) }  // a screen has gone
        panel.orderFrontRegardless()
    }

    func hide() { panel?.orderOut(nil) }

    var isWriting: Bool { panel?.isKeyWindow ?? false }

    /// Put the cursor in the box, whatever app is in front.
    func write() {
        show()
        guard let panel, let text = Self.text(in: panel.contentView) else { return }
        panel.makeKey()
        panel.makeFirstResponder(text)
    }

    /// The keyboard goes back to the app in front: keys that Tandem presses must land there.
    func leaveKeyboard() {
        guard let panel, panel.isKeyWindow else { return }
        panel.makeFirstResponder(nil)
        panel.orderOut(nil)
        panel.orderFrontRegardless()
    }

    fileprivate static func text(in view: NSView?) -> BoxText? {
        guard let view else { return nil }
        if let text = view as? BoxText { return text }
        return view.subviews.lazy.compactMap { text(in: $0) }.first
    }

    private func make() -> Floating {
        let size = CGSize(width: ControlView.width, height: ControlView.height(model.write))
        let panel = Floating.make(ControlView(model: model), size: size)
        panel.takesKeyboard = true
        panel.becomesKeyOnlyIfNeeded = true  // a click on a button leaves the keyboard where it is
        panel.collectionBehavior.insert(.fullScreenAuxiliary)
        if !panel.setFrameUsingName(Self.place) { putInCorner(panel) }
        var frame = NSRect(origin: panel.frame.origin, size: size)  // (it may have been saved at another height)
        if let area = (panel.screen ?? NSScreen.main)?.visibleFrame { frame.origin.y = max(area.minY, min(frame.minY, area.maxY - size.height)) }
        panel.setFrame(frame, display: false)
        panel.setFrameAutosaveName(Self.place)
        model.write.$lines.combineLatest(model.write.$pasted).receive(on: RunLoop.main)
            .sink { [weak self] _ in self?.fit() }.store(in: &watching)
        return panel
    }

    /// As high as the box needs. It grows away from the nearer edge of the screen.
    private func fit() {
        guard let panel else { return }
        let height = ControlView.height(model.write)
        var frame = panel.frame
        guard abs(frame.height - height) > 0.5 else { return }
        let area = (panel.screen ?? NSScreen.main)?.visibleFrame ?? .zero
        if frame.midY > area.midY { frame.origin.y += frame.height - height }
        frame.size.height = height
        panel.setFrame(frame, display: true)
    }

    private func putInCorner(_ panel: NSPanel) {
        guard let area = (NSScreen.main ?? NSScreen.screens.first)?.visibleFrame else { return }
        panel.setFrameOrigin(NSPoint(x: area.maxX - ControlView.width - 20, y: area.minY + 20))
    }
}

/// A small window over the others that never takes the front, nor the keyboard unless it is told to.
final class Floating: NSPanel {
    var takesKeyboard = false

    static func make<V: View>(_ view: V, size: CGSize) -> Floating {
        let panel = Floating(contentRect: NSRect(origin: .zero, size: size),
                             styleMask: [.borderless, .nonactivatingPanel], backing: .buffered, defer: false)
        panel.title = "Tandem"
        panel.isOpaque = false
        panel.backgroundColor = .clear
        panel.hasShadow = true
        panel.level = .floating
        panel.collectionBehavior = [.canJoinAllSpaces]
        panel.hidesOnDeactivate = false
        panel.canHide = false  // Tandem hides itself to give the front back to the app being used
        panel.isMovableByWindowBackground = true
        panel.isReleasedWhenClosed = false
        let host = FirstClick(rootView: view)
        host.sizingOptions = []
        host.frame = NSRect(origin: .zero, size: size)
        host.autoresizingMask = [.width, .height]
        panel.contentView = host
        return panel
    }

    override var canBecomeKey: Bool { takesKeyboard }
    override var canBecomeMain: Bool { false }
    /// The box is the only thing here to type in.
    override func becomeKey() {
        super.becomeKey()
        if takesKeyboard, !(firstResponder is NSTextView), let text = ControlPanel.text(in: contentView) { makeFirstResponder(text) }
    }
    override func sendEvent(_ event: NSEvent) {
        // Tandem's own click, meant for what is under this window, must not press its button
        if [.leftMouseDown, .leftMouseUp].contains(event.type),
           event.cgEvent?.getIntegerValueField(.eventSourceUserData) == ControlPanel.ownMark { return }
        super.sendEvent(event)
    }

    /// The app is never in front, so the first click must already count.
    private final class FirstClick<V: View>: NSHostingView<V> {
        override func acceptsFirstMouse(for event: NSEvent?) -> Bool { true }
    }
}

/// Every look at once, for `Tandem --pictures`.
struct ControlSheet: View {
    static let looks: [ControlLook] = [
        .of(state: "off", shortcut: "⌃⌥Space"), .of(state: "listening", shortcut: "⌃⌥Space"),
        .of(state: "listening", hearing: true, shortcut: "⌃⌥Space"),
        .of(state: "working", step: "Opening YouTube in Google Chrome as the profile you use most", shortcut: "⌃⌥Space"),
        .of(state: "working", mic: false, shortcut: "⌃⌥Space"),
        .of(state: "confirm", shortcut: "⌃⌥Space"), .of(state: "starting", coming: true, shortcut: "⌃⌥Space"),
        .of(state: "off", trouble: "Can’t hear: the microphone is blocked", shortcut: "⌃⌥Space"),
        .of(state: "off", switching: true, shortcut: "⌃⌥Space"),
        .of(state: "off", updating: true, shortcut: "⌃⌥Space"), .of(state: "setup", shortcut: "⌃⌥Space"),
    ]
    var body: some View {
        VStack(spacing: 10) {
            ForEach(Self.looks.indices, id: \.self) { i in
                ControlView(model: { let m = ControlModel(); (m.look, m.writeShortcut) = (Self.looks[i], "⌃⌥W"); return m }())
            }
        }
        .padding(.top, 40)
        .frame(maxWidth: .infinity, maxHeight: .infinity, alignment: .top)
        .background(Theme.group)
    }
}

/// The box in use, for `Tandem --pictures`.
struct WriteSheet: View {
    static let long = String(repeating: "Dear Sara, the meeting moves to Thursday at ten. ", count: 30)
    static let texts: [(text: String, pasted: String?, lines: CGFloat)] = [
        ("Go to my Gmail and open the newest mail from Sara", nil, 2),
        ("برو توی گوگل من، تقویم رو باز کن و جلسه‌ی فردا رو بذار ساعت ۱۰", nil, 2), ("", long, 1), ("این رو به فارسی خلاصه کن", long, 1),
    ]
    var body: some View {
        VStack(spacing: 10) {
            ForEach(Self.texts.indices, id: \.self) { i in
                ControlView(model: {
                    let m = ControlModel(), t = Self.texts[i]
                    (m.look, m.writeShortcut) = (.of(state: i == 3 ? "listening" : "off", shortcut: "⌃⌥Space"), "⌃⌥W")
                    (m.write.text, m.write.lines) = (t.text, t.lines)
                    if let p = t.pasted { m.write.attach(p) }
                    return m
                }())
            }
        }
        .padding(.top, 40)
        .frame(maxWidth: .infinity, maxHeight: .infinity, alignment: .top)
        .background(Theme.group)
    }
}

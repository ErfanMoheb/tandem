import AppKit
import SwiftUI

/// What the control window says, worked out from the app's state. No drawing, so it can be tested.
struct ControlLook: Equatable {
    enum Light { case off, on, busy, stuck }
    var title = "Getting ready…"
    var detail = ""
    var light = Light.off
    /// The button pauses; otherwise it starts.
    var isOn = false

    static func isOn(_ state: String) -> Bool { !["off", "starting", "stopped", "setup"].contains(state) }

    /// `state` is the core's own word (or starting, stopped, setup); `coming`: listening was asked
    /// for while the core is still loading; `switching`: the button was pressed and the core has not
    /// answered yet (opening the microphone takes about a second).
    static func of(state: String, step: String = "", trouble: String? = nil, hearing: Bool = false,
                   coming: Bool = false, updating: Bool = false, switching: Bool? = nil,
                   shortcut: String) -> ControlLook {
        let on = isOn(state) || (state == "starting" && coming)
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
        case "confirm": return ControlLook(title: "Waiting for your yes", detail: "Say yes or no", light: .busy, isOn: on)
        case "paused": return ControlLook(title: "You’ve got it", detail: "Say “carry on” and I go on", light: .on, isOn: on)
        case "working", "thinking", "acting":
            return ControlLook(title: "Working", detail: step.isEmpty ? "Pause stops everything" : step, light: .busy, isOn: on)
        default: return ControlLook(title: hearing ? "Hearing you" : "Listening", detail: "Just talk", light: .on, isOn: on)
        }
    }
}

extension ControlLook {
    /// Whether the core's word answers the press: on, or off again when it could not start. While
    /// pausing, only "off" does (what it was doing may still end first).
    static func answers(_ state: String, to switching: Bool) -> Bool { state != "hearing" && (switching || !isOn(state)) }
}

final class ControlModel: ObservableObject {
    @Published var look = ControlLook()
    var onToggle: () -> Void = {}
    var onMenu: () -> Void = {}
    var onHide: () -> Void = {}
}

struct ControlView: View {
    static let size = CGSize(width: 350, height: 62)
    @ObservedObject var model: ControlModel

    var body: some View {
        let look = model.look
        HStack(spacing: 10) {
            Circle().fill(colour(look.light)).frame(width: 10, height: 10).accessibilityHidden(true)
            VStack(alignment: .leading, spacing: 1) {
                Text(look.title).font(.system(size: 13, weight: .semibold)).foregroundStyle(Theme.text).lineLimit(1)
                Text(look.detail).font(.system(size: 11)).foregroundStyle(Theme.text2).lineLimit(2)
            }
            .truncationMode(.tail)
            .frame(maxWidth: .infinity, alignment: .leading)
            .help(look.detail)
            .accessibilityElement(children: .combine)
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
        .frame(width: Self.size.width, height: Self.size.height)
        .background(RoundedRectangle(cornerRadius: 18, style: .continuous).fill(Theme.windowBg))
        .overlay(RoundedRectangle(cornerRadius: 18, style: .continuous).strokeBorder(Theme.hairline, lineWidth: 1))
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

/// A small window over everything with one button, Start or Pause. The menu-bar icon can end up
/// behind the camera or among too many others; this can't. It never takes the keyboard or makes
/// Tandem the app in front, so what is being worked on stays where it is.
final class ControlPanel {
    let model = ControlModel()
    private var panel: NSPanel?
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

    private func make() -> NSPanel {
        let panel = Floating.make(ControlView(model: model), size: ControlView.size)
        panel.collectionBehavior.insert(.fullScreenAuxiliary)
        if !panel.setFrameUsingName(Self.place) { putInCorner(panel) }
        panel.setFrameAutosaveName(Self.place)
        return panel
    }

    private func putInCorner(_ panel: NSPanel) {
        guard let area = (NSScreen.main ?? NSScreen.screens.first)?.visibleFrame else { return }
        panel.setFrameOrigin(NSPoint(x: area.maxX - ControlView.size.width - 20, y: area.minY + 20))
    }
}

/// A small window over the others that takes neither the keyboard nor the front.
final class Floating: NSPanel {
    static func make<V: View>(_ view: V, size: CGSize) -> NSPanel {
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
        panel.contentView = host
        return panel
    }

    override var canBecomeKey: Bool { false }
    override var canBecomeMain: Bool { false }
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
        .of(state: "confirm", shortcut: "⌃⌥Space"), .of(state: "starting", coming: true, shortcut: "⌃⌥Space"),
        .of(state: "off", trouble: "Can’t hear: the microphone is blocked", shortcut: "⌃⌥Space"),
        .of(state: "off", switching: true, shortcut: "⌃⌥Space"),
        .of(state: "off", updating: true, shortcut: "⌃⌥Space"), .of(state: "setup", shortcut: "⌃⌥Space"),
    ]
    var body: some View {
        VStack(spacing: 10) {
            ForEach(Self.looks.indices, id: \.self) { i in
                ControlView(model: { let m = ControlModel(); m.look = Self.looks[i]; return m }())
            }
        }
        .padding(.top, 40)
        .frame(maxWidth: .infinity, maxHeight: .infinity, alignment: .top)
        .background(Theme.group)
    }
}

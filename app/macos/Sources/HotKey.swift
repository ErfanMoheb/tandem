import AppKit
import Carbon.HIToolbox

/// A system-wide shortcut. Uses the Carbon hot-key API, which needs no permission and keeps the
/// key press away from the app in front.
final class HotKey {
    private var ref: EventHotKeyRef?
    private let id: UInt32
    private static var actions: [UInt32: () -> Void] = [:]
    private static var lastID: UInt32 = 0
    /// One handler for all of them: it is told which was pressed.
    private static let handler: EventHandlerRef? = {
        var spec = EventTypeSpec(eventClass: OSType(kEventClassKeyboard), eventKind: UInt32(kEventHotKeyPressed))
        var ref: EventHandlerRef?
        let callback: EventHandlerUPP = { _, event, _ in
            var pressed = EventHotKeyID()
            guard GetEventParameter(event, EventParamName(kEventParamDirectObject), EventParamType(typeEventHotKeyID), nil,
                                    MemoryLayout<EventHotKeyID>.size, nil, &pressed) == noErr,
                  let action = HotKey.actions[pressed.id] else { return OSStatus(eventNotHandledErr) }
            action()
            return noErr
        }
        return InstallEventHandler(GetApplicationEventTarget(), callback, 1, &spec, nil, &ref) == noErr ? ref : nil
    }()

    init?(keyCode: UInt32, modifiers: UInt32, action: @escaping () -> Void) {
        HotKey.lastID += 1
        id = HotKey.lastID
        guard HotKey.handler != nil else { return nil }
        let key = EventHotKeyID(signature: OSType(0x544E_444D), id: id)  // 'TNDM'
        guard RegisterEventHotKey(keyCode, modifiers, key, GetApplicationEventTarget(), 0, &ref) == noErr else {
            return nil  // another app already owns this shortcut
        }
        HotKey.actions[id] = action
    }

    deinit {
        if let ref { UnregisterEventHotKey(ref) }
        HotKey.actions[id] = nil
    }
}

/// The shortcut the user chose: a key with modifiers, or two taps of the right Option key (which
/// the core watches for by itself, so nothing is registered for it here).
struct Shortcut: Equatable {
    var keyCode: UInt32
    var modifiers: UInt32  // Carbon's: controlKey, optionKey, cmdKey, shiftKey
    var key: String        // as printed on the key: "Space", "T"

    static let standard = Shortcut(keyCode: UInt32(kVK_Space), modifiers: UInt32(controlKey | optionKey), key: "Space")
    static let second = Shortcut(keyCode: UInt32(kVK_ANSI_T), modifiers: UInt32(controlKey | optionKey), key: "T")
    /// Puts the cursor in the box of the control window.
    static let write = Shortcut(keyCode: UInt32(kVK_ANSI_W), modifiers: UInt32(controlKey | optionKey), key: "W")
    static let rightOptionTwice = Shortcut(keyCode: UInt32(kVK_RightOption), modifiers: 0, key: "right ⌥")

    var isDoubleTap: Bool { self == .rightOptionTwice }

    private static let signs: [(Int, String, NSEvent.ModifierFlags)] =
        [(controlKey, "⌃", .control), (optionKey, "⌥", .option), (shiftKey, "⇧", .shift), (cmdKey, "⌘", .command)]

    var caps: [String] {
        isDoubleTap ? ["right ⌥", "right ⌥"]
            : Self.signs.filter { modifiers & UInt32($0.0) != 0 }.map(\.1) + [key]
    }

    /// "⌃⌥Space", or "right ⌥ twice".
    var label: String { isDoubleTap ? "right ⌥ twice" : caps.joined() }

    var spoken: String {
        isDoubleTap ? "right Option, twice"
            : label.replacingOccurrences(of: "⌃", with: "Control ").replacingOccurrences(of: "⌥", with: "Option ")
                .replacingOccurrences(of: "⇧", with: "Shift ").replacingOccurrences(of: "⌘", with: "Command ")
    }

    var menuFlags: NSEvent.ModifierFlags {
        Self.signs.reduce(into: []) { if modifiers & UInt32($1.0) != 0 { $0.insert($1.2) } }
    }

    var menuKey: String { isDoubleTap ? "" : key == "Space" ? " " : key.count == 1 ? key.lowercased() : "" }

    /// Why this one would get in the way everywhere else on the Mac, if it would.
    var refusal: String? {
        if isDoubleTap { return nil }
        let strong = [controlKey, optionKey, cmdKey].filter { modifiers & UInt32($0) != 0 }
        if strong.isEmpty { return "Add ⌃, ⌥ or ⌘, so it can’t happen while you type." }
        if strong.count == 1, strong[0] == cmdKey || key.count == 1 {
            return "Your apps use that one themselves. Hold another of ⌃ ⌥ ⌘ with it."
        }
        return nil
    }

    /// The combination in a key press.
    init?(_ event: NSEvent) {
        guard event.type == .keyDown else { return nil }
        let names: [Int: String] = [kVK_Space: "Space", kVK_Return: "Return", kVK_Tab: "Tab", kVK_Delete: "Delete",
                                    kVK_LeftArrow: "←", kVK_RightArrow: "→", kVK_UpArrow: "↑", kVK_DownArrow: "↓",
                                    kVK_F1: "F1", kVK_F2: "F2", kVK_F3: "F3", kVK_F4: "F4", kVK_F5: "F5", kVK_F6: "F6",
                                    kVK_F7: "F7", kVK_F8: "F8", kVK_F9: "F9", kVK_F10: "F10", kVK_F11: "F11", kVK_F12: "F12"]
        let printed = event.charactersIgnoringModifiers?.uppercased().trimmed ?? ""
        guard event.keyCode != kVK_Escape, let key = names[Int(event.keyCode)] ?? (printed.isEmpty ? nil : printed) else { return nil }
        var carbon = 0
        for (code, _, flag) in Self.signs where event.modifierFlags.contains(flag) { carbon |= code }
        self.init(keyCode: UInt32(event.keyCode), modifiers: UInt32(carbon), key: key)
    }

    init(keyCode: UInt32, modifiers: UInt32, key: String) {
        (self.keyCode, self.modifiers, self.key) = (keyCode, modifiers, key)
    }

    static func saved(in defaults: UserDefaults) -> Shortcut {
        guard let d = defaults.dictionary(forKey: "shortcut"), let code = d["code"] as? Int,
              let mods = d["modifiers"] as? Int, let key = d["key"] as? String else { return .standard }
        return Shortcut(keyCode: UInt32(code), modifiers: UInt32(mods), key: key)
    }

    func save(in defaults: UserDefaults) {
        defaults.set(["code": Int(keyCode), "modifiers": Int(modifiers), "key": key] as [String: Any], forKey: "shortcut")
    }
}

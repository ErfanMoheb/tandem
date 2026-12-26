import AppKit
import Carbon.HIToolbox
import SwiftUI

/// The box of the control window: write or paste a request instead of saying it, or put in a text
/// to talk about. Return sends, Shift-Return is a new line, Escape gives the keyboard back.
final class WriteModel: ObservableObject {
    @Published var text = ""
    /// A long text that was pasted: it goes with the next request, typed or spoken.
    @Published private(set) var pasted: String?
    @Published var lines: CGFloat = 1
    var onSend: (String) -> Void = { _ in }
    var onPasted: (String) -> Void = { _ in }
    var onLeave: () -> Void = {}

    /// Longer than an order: the text it is about.
    static func isMaterial(_ text: String) -> Bool {
        text.count > 280 || text.split(separator: "\n").count > 3
    }

    var canSend: Bool { pasted != nil || !text.trimmed.isEmpty }

    func send() {
        guard canSend else { return }
        let order = text.trimmed
        text = ""
        onSend(order)
    }

    func attach(_ new: String) {
        pasted = new
        onPasted(new)
    }

    func detach() {
        guard pasted != nil else { return }
        pasted = nil
        onPasted("")
    }

    /// The core has given it to the AI with a request.
    func taken() { pasted = nil }

    static func size(of text: String) -> String {
        let words = text.split { $0.isWhitespace }.count
        return words == 1 ? "1 word" : "\(words.formatted()) words"
    }
}

/// Plain text that reads from the side its language does (Persian from the right).
final class BoxText: NSTextView {
    var model: WriteModel?

    static func make(_ model: WriteModel) -> BoxText {
        let view = BoxText(frame: NSRect(x: 0, y: 0, width: 240, height: 20))
        view.model = model
        view.isRichText = false
        view.importsGraphics = false
        view.allowsUndo = true
        view.drawsBackground = false
        view.font = .systemFont(ofSize: 13)
        view.textColor = .labelColor
        view.textContainerInset = NSSize(width: 0, height: 2)
        view.textContainer?.lineFragmentPadding = 0
        view.textContainer?.widthTracksTextView = true
        view.isVerticallyResizable = true
        view.isHorizontallyResizable = false
        view.minSize = .zero
        view.maxSize = NSSize(width: CGFloat.greatestFiniteMagnitude, height: .greatestFiniteMagnitude)
        // what is typed goes to an AI and into other apps as it is: nothing is "corrected"
        view.isAutomaticQuoteSubstitutionEnabled = false
        view.isAutomaticDashSubstitutionEnabled = false
        view.isAutomaticTextReplacementEnabled = false
        view.isAutomaticSpellingCorrectionEnabled = false
        view.setAccessibilityLabel("Write to Tandem")
        return view
    }

    /// Mostly Persian (or Arabic, Hebrew): "YouTube رو باز کن" too, though it begins with a Latin word.
    static func readsFromRight(_ text: String) -> Bool {
        var right = 0, left = 0
        for word in text.split(whereSeparator: \.isWhitespace) {
            guard let letter = word.unicodeScalars.first(where: \.properties.isAlphabetic) else { continue }
            switch letter.value {
            case 0x0590...0x08FF, 0xFB1D...0xFDFF, 0xFE70...0xFEFF: right += 1
            default: left += 1
            }
        }
        return right > 0 && right >= left
    }

    func turn() {
        let right = Self.readsFromRight(string)
        guard right != (alignment == .right) else { return }
        baseWritingDirection = right ? .rightToLeft : .leftToRight
        alignment = right ? .right : .left
    }

    override func didChangeText() {
        super.didChangeText()
        if !hasMarkedText() { turn() }
    }

    /// Tandem is never the app in front: the first click must already put the cursor here.
    override func acceptsFirstMouse(for event: NSEvent?) -> Bool { true }

    override func doCommand(by selector: Selector) {
        let shift = NSApp.currentEvent?.modifierFlags.contains(.shift) ?? false
        switch selector {
        case #selector(insertNewline(_:)) where !shift && !hasMarkedText(): model?.send()
        case #selector(cancelOperation(_:)): model?.onLeave()
        default: super.doCommand(by: selector)
        }
    }

    override func cancelOperation(_ sender: Any?) { model?.onLeave() }

    override func paste(_ sender: Any?) { take(.general) }

    /// Files become their paths, a long text is put aside for the request, the rest is written in.
    func take(_ board: NSPasteboard) {
        let files = (board.readObjects(forClasses: [NSURL.self], options: [.urlReadingFileURLsOnly: true]) as? [URL]) ?? []
        if !files.isEmpty {
            insertText(files.map { "\"\($0.path)\"" }.joined(separator: " ") + " ", replacementRange: selectedRange())
        } else if let text = board.string(forType: .string), !text.isEmpty {
            if WriteModel.isMaterial(text) { model?.attach(text) } else { insertText(text, replacementRange: selectedRange()) }
        }
    }

    /// Tandem is not the app in front while this has the keyboard, so its Edit menu is not asked.
    override func performKeyEquivalent(with event: NSEvent) -> Bool {
        guard window?.firstResponder === self, event.type == .keyDown,
              event.modifierFlags.intersection([.command, .control, .option]) == .command else {
            return super.performKeyEquivalent(with: event)
        }
        // by the place on the keyboard: with a Persian layout the letters are others
        switch Int(event.keyCode) {
        case kVK_ANSI_V: paste(nil)
        case kVK_ANSI_C: copy(nil)
        case kVK_ANSI_X: cut(nil)
        case kVK_ANSI_A: selectAll(nil)
        case kVK_ANSI_Z: event.modifierFlags.contains(.shift) ? undoManager?.redo() : undoManager?.undo()
        default: return super.performKeyEquivalent(with: event)
        }
        return true
    }
}

/// Keeps the text as wide as the box, so that a long line goes on below instead of out of sight.
private final class BoxScroll: NSScrollView {
    var onWidth: () -> Void = {}
    override func layout() {
        super.layout()
        guard let text = documentView, abs(text.frame.width - contentSize.width) > 0.5 else { return }
        text.setFrameSize(NSSize(width: contentSize.width, height: text.frame.height))
        onWidth()
    }
}

private struct BoxField: NSViewRepresentable {
    @ObservedObject var model: WriteModel

    func makeCoordinator() -> Watcher { Watcher(model) }

    func makeNSView(context: Context) -> NSScrollView {
        let scroll = BoxScroll()
        scroll.drawsBackground = false
        scroll.hasVerticalScroller = false
        scroll.borderType = .noBorder
        let text = BoxText.make(model)
        text.string = model.text
        text.turn()
        text.delegate = context.coordinator
        scroll.documentView = text
        scroll.onWidth = { [weak text, weak watcher = context.coordinator] in
            DispatchQueue.main.async { if let text, let watcher { watcher.measure(text) } }
        }
        return scroll
    }

    func updateNSView(_ scroll: NSScrollView, context: Context) {
        guard let text = scroll.documentView as? BoxText, text.string != model.text, !text.hasMarkedText() else { return }
        text.string = model.text
        text.turn()
        DispatchQueue.main.async { context.coordinator.measure(text) }
    }

    final class Watcher: NSObject, NSTextViewDelegate {
        let model: WriteModel
        init(_ model: WriteModel) { self.model = model }

        func textDidChange(_ note: Notification) {
            guard let text = note.object as? NSTextView else { return }
            model.text = text.string
            measure(text)
        }

        func measure(_ text: NSTextView) {
            guard let manager = text.layoutManager, let container = text.textContainer else { return }
            manager.ensureLayout(for: container)
            let line = manager.defaultLineHeight(for: text.font ?? .systemFont(ofSize: 13))
            let lines = min(6, max(1, (manager.usedRect(for: container).height / line).rounded()))
            if model.lines != lines { model.lines = lines }
        }
    }
}

struct WriteBox: View {
    static let line: CGFloat = 16
    @ObservedObject var model: WriteModel
    var shortcut = ""

    static func height(lines: CGFloat, pasted: Bool) -> CGFloat { lines * line + 18 + (pasted ? 26 : 0) }

    var body: some View {
        VStack(alignment: .leading, spacing: 4) {
            if let pasted = model.pasted {
                HStack(spacing: 5) {
                    Image(systemName: "doc.on.clipboard").font(.system(size: 10)).accessibilityHidden(true)
                    Text("Pasted, \(WriteModel.size(of: pasted)). Say or write what to do").font(.system(size: 11)).lineLimit(1)
                    Spacer(minLength: 0)
                    Button(action: model.detach) { Image(systemName: "xmark").font(.system(size: 9, weight: .bold)).frame(width: 18, height: 18) }
                        .accessibilityLabel("Remove the pasted text").help("Remove")
                }
                .foregroundStyle(Theme.text2)
                .padding(.leading, 8).padding(.trailing, 3).frame(height: 22)
                .background(RoundedRectangle(cornerRadius: 7, style: .continuous).fill(Theme.windowBg))
                .help(String(pasted.prefix(300)))
            }
            HStack(alignment: .bottom, spacing: 6) {
                ZStack(alignment: .topLeading) {
                    if model.text.isEmpty {
                        HStack {
                            Text("Write or paste here").foregroundStyle(Theme.text2)
                            Spacer(minLength: 0)
                            Text(shortcut).font(.system(size: 11)).foregroundStyle(Color(nsColor: .tertiaryLabelColor))
                        }
                        .font(.system(size: 13)).padding(.top, 1).allowsHitTesting(false).accessibilityHidden(true)
                    }
                    BoxField(model: model).frame(height: model.lines * Self.line + 4)
                }
                Button(action: model.send) {
                    Image(systemName: "arrow.up").font(.system(size: 11, weight: .bold)).foregroundStyle(.white)
                        .frame(width: 22, height: 22)
                        .background(Circle().fill(model.canSend ? Color.accentColor : Color(nsColor: .quaternaryLabelColor)))
                }
                .disabled(!model.canSend).accessibilityLabel("Send").help("Send (Return)")
            }
        }
        .buttonStyle(.plain)
        .padding(.leading, 10).padding(.trailing, 6).padding(.vertical, 6)
        .background(RoundedRectangle(cornerRadius: 12, style: .continuous).fill(Theme.group))
    }
}

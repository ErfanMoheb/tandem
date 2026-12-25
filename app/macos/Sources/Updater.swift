import AppKit
import SwiftUI

/// Update from inside the app: `app/macos/update.sh` brings the checkout this build came from up
/// to date, builds it, puts it in this app's place and opens it again. Only when the user asks.
/// `app/macos/newer.sh` looks whether there is something newer, at the start and every few hours; a
/// small window then says so. A release build has no checkout: nothing is offered there.
final class Updater: ObservableObject {
    static let shared = Updater()

    enum Phase: Equatable { case idle, working, newest, failed(String) }
    @Published private(set) var phase = Phase.idle
    /// The version that is ready to be fetched, until it is answered with "Later".
    @Published private(set) var newer: String?
    private var declined: String?  // for as long as this Tandem runs
    var onChange: () -> Void = {}

    static let log = FileManager.default.homeDirectoryForCurrentUser.appendingPathComponent("Library/Logs/Tandem/update.log")
    static var version: String { Bundle.main.object(forInfoDictionaryKey: "CFBundleShortVersionString") as? String ?? "" }

    private static func script(_ name: String) -> String? {
        guard Core.bundledPython == nil, !Core.projectDir.isEmpty else { return nil }
        let path = Core.projectDir + "/app/macos/" + name
        return FileManager.default.isExecutableFile(atPath: path) ? path : nil
    }

    static var isOffered: Bool { script("update.sh") != nil }

    var words: String {
        switch phase {
        case .idle: return "Gets the newest version, then opens again by itself"
        case .working: return "Updating. This takes a few minutes…"
        case .newest: return "You have the newest version"
        case .failed(let why): return why
        }
    }

    /// What update.sh's exit code means.
    static func phase(after code: Int32) -> Phase {
        switch code {
        case 0: return .newest  // (after a real update this app is no longer running)
        case 3: return .failed("Some of Tandem’s files on this Mac were changed by hand, so I left them alone.")
        case 4: return .failed("The newest version couldn’t be downloaded. Is the internet on?")
        default: return .failed("The update didn’t finish. This version still works.")
        }
    }

    func start() {
        guard phase != .working, let script = Self.script("update.sh") else { return }
        set(.working)
        let p = Self.process(script, ["TANDEM_FROM_APP": String(ProcessInfo.processInfo.processIdentifier)])
        // a file, not a pipe: the script goes on after this app has been closed
        FileManager.default.createFile(atPath: Self.log.path, contents: nil)
        let out = try? FileHandle(forWritingTo: Self.log)
        p.standardOutput = out
        p.standardError = out
        p.terminationHandler = { [weak self] p in
            DispatchQueue.main.async { self?.set(Self.phase(after: p.terminationStatus)) }
        }
        do { try p.run() } catch { set(Self.phase(after: 1)) }
    }

    private static func process(_ script: String, _ more: [String: String] = [:]) -> Process {
        let p = Process()
        p.executableURL = URL(fileURLWithPath: "/bin/bash")
        p.arguments = [script]
        var env = ProcessInfo.processInfo.environment
        let home = FileManager.default.homeDirectoryForCurrentUser.path
        env["PATH"] = "\(home)/.local/bin:\(home)/.cargo/bin:/opt/homebrew/bin:/usr/local/bin:/usr/bin:/bin:/usr/sbin:/sbin"
        env["APP"] = Bundle.main.bundlePath
        p.environment = env.merging(more) { $1 }
        p.standardInput = FileHandle.nullDevice
        return p
    }

    // MARK: saying that there is a newer one

    /// Looks a few seconds after the start and then every four hours. No answer (no network, for
    /// example) is not mentioned: nobody asked.
    func watch() {
        guard Self.script("newer.sh") != nil else { return }
        DispatchQueue.main.asyncAfter(deadline: .now() + 5) { [weak self] in self?.look() }
        let timer = Timer.scheduledTimer(withTimeInterval: 4 * 3600, repeats: true) { [weak self] _ in self?.look() }
        timer.tolerance = 600
    }

    private func look() {
        guard phase != .working, let script = Self.script("newer.sh") else { return }
        let p = Self.process(script), out = Pipe()
        p.standardOutput = out
        p.standardError = FileHandle.nullDevice
        p.terminationHandler = { [weak self] p in
            let said = String(decoding: out.fileHandleForReading.readDataToEndOfFile(), as: UTF8.self)
            let code = p.terminationStatus
            DispatchQueue.main.async { self?.found(code, said) }
        }
        try? p.run()
    }

    func found(_ code: Int32, _ said: String) {
        guard code == 0 || code == 10 else { return }
        let version = said.trimmingCharacters(in: .whitespacesAndNewlines)
        newer = code == 10 && version != declined ? version : nil
        onChange()
    }

    /// "Later": this one is not mentioned again until Tandem is opened again.
    func later() {
        declined = newer ?? declined
        newer = nil
        if case .failed = phase { phase = .idle }
        onChange()
    }

    /// The window is for a quiet moment: never while Tandem listens or works, so it takes neither
    /// the attention of the one who talks nor the place that Tandem is about to click on.
    static func windowIsDue(newer: String?, state: String, coming: Bool = false, switching: Bool? = nil) -> Bool {
        newer != nil && ["off", "stopped"].contains(state) && !coming && switching == nil
    }

    /// For the pictures and checks only.
    func pretend(_ phase: Phase, newer: String? = nil) { (self.phase, self.newer) = (phase, newer) }

    private func set(_ new: Phase) {
        phase = new
        if new == .newest { newer = nil }
        if new != .working { announce(words) }
        onChange()
    }
}

/// "Update available", with Update and Later.
struct UpdateView: View {
    static let size = CGSize(width: 330, height: 128)
    @ObservedObject var updater = Updater.shared

    private var title: String { updater.phase == .working ? "Updating…" : "Update available" }
    private var detail: String {
        switch updater.phase {
        case .working: return "This takes a few minutes. Tandem reopens by itself."
        case .failed(let why): return why
        default: return Self.words(newer: updater.newer ?? "", mine: Updater.version)
        }
    }

    static func words(newer: String, mine: String) -> String {
        newer.isEmpty || newer == mine ? "A newer Tandem is ready." : "Tandem \(newer) is ready. You have \(mine)."
    }

    var body: some View {
        VStack(alignment: .leading, spacing: 0) {
            Text(title).font(.system(size: 15, weight: .semibold)).foregroundStyle(Theme.text)
            Text(detail).font(.system(size: 12.5)).foregroundStyle(Theme.text2).lineLimit(2)
                .fixedSize(horizontal: false, vertical: true).padding(.top, 3)
            Spacer(minLength: 8)
            if updater.phase == .working {
                ProgressView().progressViewStyle(.linear).padding(.bottom, 6)
            } else {
                HStack(spacing: 8) {
                    Button { updater.start() } label: { Text("Update").frame(maxWidth: .infinity) }.buttonStyle(PillButton(main: true))
                    Button { updater.later() } label: { Text("Later").frame(maxWidth: .infinity) }.buttonStyle(PillButton())
                }
            }
        }
        .padding(18)
        .frame(width: Self.size.width, height: Self.size.height, alignment: .topLeading)
        .background(RoundedRectangle(cornerRadius: 18, style: .continuous).fill(Theme.windowBg))
        .overlay(RoundedRectangle(cornerRadius: 18, style: .continuous).strokeBorder(Theme.hairline, lineWidth: 1))
        .environment(\.controlActiveState, .key)  // it is never the key window; its buttons look alive all the same
    }
}

/// The window for it, in the middle of the screen. Like the control window it takes neither the
/// keyboard nor the front; it stays away from full-screen apps.
final class UpdatePanel {
    private var panel: NSPanel?

    func show(_ on: Bool) {
        guard on != (panel?.isVisible ?? false) else { return }
        guard on else { panel?.orderOut(nil); return }
        let panel = panel ?? Floating.make(UpdateView(), size: UpdateView.size)
        self.panel = panel
        if let area = (NSScreen.main ?? NSScreen.screens.first)?.visibleFrame {
            panel.setFrameOrigin(NSPoint(x: area.midX - UpdateView.size.width / 2, y: area.midY - UpdateView.size.height / 2 + area.height / 10))
        }
        panel.orderFrontRegardless()
        announce("Update available. Update Tandem is in Tandem’s menu.")
    }
}

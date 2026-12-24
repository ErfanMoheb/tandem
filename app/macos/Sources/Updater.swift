import Foundation

/// Update from inside the app: `app/macos/update.sh` brings the checkout this build came from up
/// to date, builds it, puts it in this app's place and opens it again. Only when the user asks.
/// A release build has no checkout: nothing is offered there.
final class Updater: ObservableObject {
    static let shared = Updater()

    enum Phase: Equatable { case idle, working, newest, failed(String) }
    @Published private(set) var phase = Phase.idle
    var onChange: () -> Void = {}

    static let log = FileManager.default.homeDirectoryForCurrentUser.appendingPathComponent("Library/Logs/Tandem/update.log")
    static var version: String { Bundle.main.object(forInfoDictionaryKey: "CFBundleShortVersionString") as? String ?? "" }

    private static var script: String? {
        guard Core.bundledPython == nil, !Core.projectDir.isEmpty else { return nil }
        let path = Core.projectDir + "/app/macos/update.sh"
        return FileManager.default.isExecutableFile(atPath: path) ? path : nil
    }

    static var isOffered: Bool { script != nil }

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
        guard phase != .working, let script = Self.script else { return }
        set(.working)
        let p = Process()
        p.executableURL = URL(fileURLWithPath: "/bin/bash")
        p.arguments = [script]
        var env = ProcessInfo.processInfo.environment
        let home = FileManager.default.homeDirectoryForCurrentUser.path
        env["PATH"] = "\(home)/.local/bin:\(home)/.cargo/bin:/opt/homebrew/bin:/usr/local/bin:/usr/bin:/bin:/usr/sbin:/sbin"
        env["APP"] = Bundle.main.bundlePath
        env["TANDEM_FROM_APP"] = String(ProcessInfo.processInfo.processIdentifier)
        p.environment = env
        // a file, not a pipe: the script goes on after this app has been closed
        FileManager.default.createFile(atPath: Self.log.path, contents: nil)
        let out = try? FileHandle(forWritingTo: Self.log)
        p.standardInput = FileHandle.nullDevice
        p.standardOutput = out
        p.standardError = out
        p.terminationHandler = { [weak self] p in
            DispatchQueue.main.async { self?.set(Self.phase(after: p.terminationStatus)) }
        }
        do { try p.run() } catch { set(Self.phase(after: 1)) }
    }

    /// For the pictures and checks only.
    func pretend(_ phase: Phase) { self.phase = phase }

    private func set(_ new: Phase) {
        phase = new
        if new != .working { announce(words) }
        onChange()
    }
}

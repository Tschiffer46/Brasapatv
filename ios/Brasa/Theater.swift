import SwiftUI

/// Decides what is on: which film, which words, and when it is midnight.
@MainActor
final class Theater: ObservableObject {
    @Published private(set) var show: Show
    @Published private(set) var moment: Moment
    @Published private(set) var phones = 0
    /// Shown for a while at the start and when someone presses the remote.
    @Published private(set) var showsCode = false

    let server = LinkServer()
    private static let key = "show"
    private var rehearsal: Date?
    private var ticking: Task<Void, Never>?
    private var hiding: Task<Void, Never>?

    init() {
        let saved = UserDefaults.standard.data(forKey: Self.key).flatMap { try? JSONDecoder().decode(Show.self, from: $0) }
        let show = Self.forTests ?? saved?.cleaned() ?? Show()
        self.show = show
        moment = Midnight.moment(for: show, now: Date())
        server.current = { [weak self] in self?.show ?? Show() }
        server.onShow = { [weak self] in self?.receive($0) }
        server.onRehearse = { [weak self] in self?.rehearse() }
        server.onPhones = { [weak self] n in
            guard let self else { return }
            if n > self.phones { self.hideCode() }
            self.phones = n
        }
        if ProcessInfo.processInfo.environment["BRASA_REHEARSE"] != nil { rehearse() }
    }

    /// The simulator tests start the app with a ready-made show.
    private static var forTests: Show? {
        ProcessInfo.processInfo.environment["BRASA_SHOW"].flatMap { try? JSONDecoder().decode(Show.self, from: Data($0.utf8)) }?.cleaned()
    }

    func resume() {
        server.start()
        if !UserDefaults.standard.bool(forKey: "hasMetPhone") { flashCode(seconds: 25) }
        ticking?.cancel()
        ticking = Task { [weak self] in
            while !Task.isCancelled {
                self?.tick()
                // Wakes up just after each whole second, so that the last ten
                // are in step with the clock on the wall.
                let part = Date().timeIntervalSince1970.truncatingRemainder(dividingBy: 1)
                try? await Task.sleep(nanoseconds: UInt64((1.005 - part) * 1_000_000_000))
            }
        }
    }

    func pause() {
        ticking?.cancel()
        server.stop()
    }

    private func tick() {
        let next = Midnight.moment(for: show, now: Date(), rehearsal: rehearsal)
        if next != moment { moment = next }
    }

    private func receive(_ new: Show) {
        UserDefaults.standard.set(true, forKey: "hasMetPhone")
        guard new.changed >= show.changed else { return }
        apply(new)
    }

    private func apply(_ new: Show) {
        show = new
        UserDefaults.standard.set(try? JSONEncoder().encode(new), forKey: Self.key)
        tick()
    }

    /// Fifteen seconds of countdown, then forty of fireworks.
    private func rehearse() {
        rehearsal = Date(timeIntervalSince1970: (Date().timeIntervalSince1970 + 15).rounded(.up))
        tick()
    }

    func toggleSound() {
        var s = show
        s.sound.toggle()
        s.changed = Date().timeIntervalSince1970
        apply(s)
        server.broadcast()
    }

    func flashCode(seconds: Double = 12) {
        hiding?.cancel()
        withAnimation(.easeInOut(duration: 0.4)) { showsCode = true }
        // It goes away on its own: a sign left on screen all evening is both
        // ugly and a burn-in risk on an OLED.
        hiding = Task { [weak self] in
            try? await Task.sleep(nanoseconds: UInt64(seconds * 1_000_000_000))
            guard !Task.isCancelled else { return }
            self?.hideCode()
        }
    }

    private func hideCode() {
        withAnimation(.easeInOut(duration: 0.8)) { showsCode = false }
    }
}

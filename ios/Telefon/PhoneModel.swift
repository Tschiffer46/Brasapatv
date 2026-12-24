import SwiftUI

/// The show as the phone wants it. Every change is on its way to the TV within
/// a third of a second.
@MainActor
final class PhoneModel: ObservableObject {
    @Published private(set) var show: Show
    let link = LinkClient()
    private static let key = "show"
    private var sending: Task<Void, Never>?

    init() {
        let saved = UserDefaults.standard.data(forKey: Self.key).flatMap { try? JSONDecoder().decode(Show.self, from: $0) }
        show = Self.forTests ?? saved ?? Show()
        link.onShow = { [weak self] in self?.receive($0, isHello: $1) }
        link.start()
    }

    private static var forTests: Show? {
        ProcessInfo.processInfo.environment["BRASA_SHOW"].flatMap { try? JSONDecoder().decode(Show.self, from: Data($0.utf8)) }
    }

    func binding<T>(_ path: WritableKeyPath<Show, T>) -> Binding<T> {
        Binding { self.show[keyPath: path] } set: { value in self.edit { $0[keyPath: path] = value } }
    }

    /// A text field that stops at the limit instead of letting the TV cut it.
    func text(_ path: WritableKeyPath<Show, String>, limit: Int) -> Binding<String> {
        Binding { self.show[keyPath: path] } set: { value in
            self.edit { $0[keyPath: path] = String(value.replacingOccurrences(of: "\n", with: " ").prefix(limit)) }
        }
    }

    func edit(_ change: (inout Show) -> Void) {
        var s = show
        change(&s)
        guard s != show else { return }
        s.changed = Date().timeIntervalSince1970
        show = s
        save()
        sending?.cancel()
        sending = Task { [weak self] in
            try? await Task.sleep(nanoseconds: 300_000_000)
            guard !Task.isCancelled, let self else { return }
            self.link.send(LinkMessage(kind: .show, show: self.show.cleaned()))
        }
    }

    func rehearse() { link.send(LinkMessage(kind: .rehearse)) }

    private func receive(_ other: Show, isHello: Bool) {
        if isHello, ProcessInfo.processInfo.environment["BRASA_REHEARSE"] != nil { rehearse() }
        if other.changed > show.changed || (isHello && show.changed == 0) {
            show = other
            save()
        } else if isHello, other != show.cleaned() {
            // Changed here while the TV was off.
            link.send(LinkMessage(kind: .show, show: show.cleaned()))
        }
    }

    private func save() { UserDefaults.standard.set(try? JSONEncoder().encode(show), forKey: Self.key) }
}

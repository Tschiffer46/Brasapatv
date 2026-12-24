import Foundation
import Network
import dnssd

/// The phone's side: finds TVs on the home network and stays connected to the
/// one that was chosen.
@MainActor
final class LinkClient: ObservableObject {
    enum Status: Equatable {
        case searching
        /// The owner has said no to "local network" for the app.
        case notAllowed
        case needsCode(wrong: Bool)
        case connecting
        case connected
    }

    @Published private(set) var tvs: [String] = []
    @Published private(set) var status = Status.searching
    @Published private(set) var chosen: String?

    /// A show from the TV, and whether it is the greeting after connecting.
    var onShow: (Show, Bool) -> Void = { _, _ in }

    private var endpoints: [String: NWEndpoint] = [:]
    private var browser: NWBrowser?
    private var channel: LinkChannel?
    private var attempt = 0
    private static let chosenKey = "tv"
    private static let codesKey = "codes"

    init() { chosen = UserDefaults.standard.string(forKey: Self.chosenKey) }

    var name: String { chosen ?? "tv:n" }

    func start() {
        guard browser == nil else { return }
        let made = NWBrowser(for: .bonjour(type: Link.service, domain: nil), using: NWParameters())
        browser = made
        made.stateUpdateHandler = { [weak self] state in
            Task { @MainActor in
                guard let self else { return }
                switch state {
                case .waiting(.dns(let code)) where code == DNSServiceErrorType(kDNSServiceErr_PolicyDenied): self.status = .notAllowed
                case .ready: if self.status == .notAllowed { self.status = .searching }
                case .failed:
                    self.browser?.cancel()
                    self.browser = nil
                    try? await Task.sleep(nanoseconds: 2_000_000_000)
                    self.start()
                default: break
                }
            }
        }
        made.browseResultsChangedHandler = { [weak self] results, _ in
            Task { @MainActor in self?.found(results) }
        }
        made.start(queue: .main)
    }

    func stop() {
        browser?.cancel()
        browser = nil
        attempt += 1
        channel?.close()
        channel = nil
        endpoints = [:]
        tvs = []
        status = .searching
    }

    private func found(_ results: Set<NWBrowser.Result>) {
        endpoints = [:]
        for r in results {
            if case let .service(name, _, _, _) = r.endpoint { endpoints[name] = r.endpoint }
        }
        tvs = endpoints.keys.sorted()
        guard channel == nil else { return }
        if let chosen, endpoints[chosen] != nil {
            connect()
        } else if tvs.count == 1, chosen == nil || code(for: tvs[0]) != nil {
            choose(tvs[0])
        } else {
            status = .searching
        }
    }

    func choose(_ tv: String) {
        guard tv != chosen || status != .connected else { return }
        chosen = tv
        UserDefaults.standard.set(tv, forKey: Self.chosenKey)
        attempt += 1
        channel?.close()
        channel = nil
        connect()
    }

    func enter(code: String) {
        guard let chosen else { return }
        setCode(code, for: chosen)
        connect()
    }

    private func connect() {
        guard let chosen, let endpoint = endpoints[chosen] else { return status = .searching }
        guard let code = code(for: chosen) else { return status = .needsCode(wrong: false) }
        attempt += 1
        let mine = attempt
        status = .connecting
        let made = LinkChannel(NWConnection(to: endpoint, using: Link.parameters(code: code)))
        channel = made
        made.onState = { [weak self] state in
            Task { @MainActor in
                guard let self, mine == self.attempt else { return }
                switch state {
                case .connecting: break
                case .ready: self.status = .connected
                case .closed(let error): self.lost(error, wasReady: made.wasReady)
                }
            }
        }
        made.onWaiting = { [weak self] error in
            Task { @MainActor in
                guard let self, mine == self.attempt else { return }
                if Self.meansWrongCode(error) { self.lost(error, wasReady: false) }
            }
        }
        made.onMessage = { [weak self] message in
            Task { @MainActor in
                guard let self, mine == self.attempt, let show = message.show else { return }
                self.onShow(show, message.kind == .hello)
            }
        }
        made.start()
        Task { @MainActor in
            try? await Task.sleep(nanoseconds: 10_000_000_000)
            if mine == attempt, status == .connecting { lost(nil, wasReady: false) }
        }
    }

    private func lost(_ error: NWError?, wasReady: Bool) {
        attempt += 1
        channel?.close()
        channel = nil
        // The TV hangs up during the handshake when the digits are wrong. The
        // error then comes from TLS, or is a plain reset.
        if !wasReady, let error, Self.meansWrongCode(error) {
            if let chosen { setCode(nil, for: chosen) }
            status = .needsCode(wrong: true)
            return
        }
        status = .searching
        let mine = attempt
        Task { @MainActor in
            try? await Task.sleep(nanoseconds: 2_000_000_000)
            if mine == attempt, channel == nil { connect() }
        }
    }

    private static func meansWrongCode(_ error: NWError) -> Bool {
        switch error {
        case .tls: return true
        case .posix(let code): return code == .ECONNRESET
        default: return false
        }
    }

    func send(_ message: LinkMessage) {
        if status == .connected { channel?.send(message) }
    }

    // MARK: codes, one for each TV

    private func code(for tv: String) -> String? {
        if let test = ProcessInfo.processInfo.environment["BRASA_CODE"] { return test }
        return (UserDefaults.standard.dictionary(forKey: Self.codesKey) as? [String: String])?[tv]
    }

    private func setCode(_ code: String?, for tv: String) {
        var all = (UserDefaults.standard.dictionary(forKey: Self.codesKey) as? [String: String]) ?? [:]
        all[tv] = code
        UserDefaults.standard.set(all, forKey: Self.codesKey)
    }
}

import Foundation
import Network

/// The TV's side: announces itself on the home network and takes orders from
/// phones that know the code.
@MainActor
final class LinkServer {
    let code: String
    var current: () -> Show = { Show() }
    var onShow: (Show) -> Void = { _ in }
    var onRehearse: () -> Void = {}
    var onPhones: (Int) -> Void = { _ in }

    private var listener: NWListener?
    private var channels: [ObjectIdentifier: LinkChannel] = [:]
    private var running = false
    private var refused: [Date] = []

    init() {
        let key = "linkCode"
        if let test = ProcessInfo.processInfo.environment["BRASA_CODE"] {
            code = test
        } else if let saved = UserDefaults.standard.string(forKey: key), saved.count == 4 {
            code = saved
        } else {
            code = String(format: "%04d", Int.random(in: 0...9999))
            UserDefaults.standard.set(code, forKey: key)
        }
    }

    func start() {
        running = true
        guard listener == nil else { return }
        guard let made = try? NWListener(using: Link.parameters(code: code)) else { return retry() }
        listener = made
        // No name given: the system uses the one the owner chose for the box,
        // such as "Vardagsrum". An app cannot read it itself.
        made.service = NWListener.Service(type: Link.service)
        made.stateUpdateHandler = { [weak self] state in
            Task { @MainActor in
                if case .failed = state { self?.restart() }
            }
        }
        made.newConnectionHandler = { [weak self] connection in
            Task { @MainActor in self?.accept(connection) }
        }
        made.start(queue: .main)
    }

    /// tvOS takes the sockets away from an app in the background.
    func stop() {
        running = false
        listener?.cancel()
        listener = nil
        channels.values.forEach { $0.close() }
        channels = [:]
        onPhones(0)
    }

    private func restart() {
        listener?.cancel()
        listener = nil
        retry()
    }

    private func retry() {
        Task { @MainActor in
            try? await Task.sleep(nanoseconds: 2_000_000_000)
            if running { start() }
        }
    }

    private func accept(_ connection: NWConnection) {
        // Four digits are few enough to try them all. After ten wrong ones in a
        // minute nobody gets in until the minute has passed.
        refused = refused.filter { $0.timeIntervalSinceNow > -60 }
        guard refused.count < 10, channels.count < 12 else { return connection.cancel() }
        let channel = LinkChannel(connection)
        let id = ObjectIdentifier(channel)
        channels[id] = channel
        channel.onState = { [weak self] state in
            Task { @MainActor in
                guard let self else { return }
                switch state {
                case .connecting: break
                case .ready: channel.send(LinkMessage(kind: .hello, show: self.current()))
                case .closed:
                    if !channel.wasReady { self.refused.append(Date()) }
                    self.channels[id] = nil
                }
                self.onPhones(self.channels.values.filter(\.wasReady).count)
            }
        }
        channel.onMessage = { [weak self] message in
            Task { @MainActor in self?.handle(message, from: id) }
        }
        channel.start()
        // Someone who connects and then says nothing would hold a place forever.
        Task { @MainActor in
            try? await Task.sleep(nanoseconds: 15_000_000_000)
            if !channel.wasReady { channel.close() }
        }
    }

    private func handle(_ message: LinkMessage, from id: ObjectIdentifier) {
        switch message.kind {
        case .show:
            guard let show = message.show?.cleaned() else { return }
            onShow(show)
            broadcast(except: id)
        case .rehearse: onRehearse()
        case .hello: break
        }
    }

    /// The other phones follow along when one of them, or the remote, changes
    /// something.
    func broadcast(except id: ObjectIdentifier? = nil) {
        let message = LinkMessage(kind: .show, show: current())
        for (key, channel) in channels where key != id && channel.wasReady { channel.send(message) }
    }
}

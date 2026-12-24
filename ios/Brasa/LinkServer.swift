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
    /// Those who have shown that they know the code. The others are told nothing.
    private var trusted: Set<ObjectIdentifier> = []
    private var questions: [ObjectIdentifier: Data] = [:]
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
        guard let made = try? NWListener(using: Link.parameters()) else { return retry() }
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
        trusted = []
        questions = [:]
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
                case .ready:
                    let question = Data((0..<16).map { _ in UInt8.random(in: 0...255) })
                    self.questions[id] = question
                    channel.send(LinkMessage(kind: .question, data: question))
                case .closed:
                    self.channels[id] = nil
                    self.questions[id] = nil
                    if self.trusted.remove(id) != nil { self.onPhones(self.trusted.count) }
                }
            }
        }
        channel.onMessage = { [weak self] message in
            Task { @MainActor in self?.handle(message, from: id) }
        }
        channel.start()
        // Someone who connects and then says nothing would hold a place forever.
        Task { @MainActor in
            try? await Task.sleep(nanoseconds: 15_000_000_000)
            if !trusted.contains(id) { channel.close() }
        }
    }

    private func handle(_ message: LinkMessage, from id: ObjectIdentifier) {
        guard trusted.contains(id) else { return check(message, from: id) }
        switch message.kind {
        case .show:
            guard let show = message.show?.cleaned() else { return }
            onShow(show)
            broadcast(except: id)
        case .rehearse: onRehearse()
        default: break
        }
    }

    private func check(_ message: LinkMessage, from id: ObjectIdentifier) {
        // One answer to each question, or one connection could try all codes.
        guard let channel = channels[id], message.kind == .answer, let answer = message.data,
              let question = questions.removeValue(forKey: id) else { return }
        // The limit again: many can have connected before the first one answered.
        guard refused.count < 10 else { return channel.close() }
        if Link.isProof(answer, code: code, question: question) {
            trusted.insert(id)
            channel.send(LinkMessage(kind: .hello, show: current()))
            onPhones(trusted.count)
        } else {
            refused.append(Date())
            // The phone hangs up when it has heard this. If not, the time limit does.
            channel.send(LinkMessage(kind: .wrongCode))
        }
    }

    /// The other phones follow along when one of them, or the remote, changes
    /// something.
    func broadcast(except id: ObjectIdentifier? = nil) {
        let message = LinkMessage(kind: .show, show: current())
        for (key, channel) in channels where key != id && trusted.contains(key) { channel.send(message) }
    }
}

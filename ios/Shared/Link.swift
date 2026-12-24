import CryptoKit
import Foundation
import Network
import Security
import os

/// How the phone and the TV talk: directly, over the home network. There is no
/// server, and nothing leaves the house.
enum Link {
    static let service = "_brasa._tcp"
    static let version = 1
    /// A show is about a kilobyte. Anything much larger is not from our app.
    static let limit = 64 * 1024
    /// Says how a connection goes, never what is sent. Visible in Console.
    static let log = Logger(subsystem: "se.agiletransition.brasa", category: "link")

    /// The key is the same in every copy of the app. It keeps the traffic out of
    /// plain sight, but it is the four digits that let a phone in: see `proof`.
    ///
    /// The digits were the key at first. With the wrong ones the phone's network
    /// stack then said nothing at all and just kept trying, so the owner never
    /// learned that the code was wrong.
    static func parameters() -> NWParameters {
        let tls = NWProtocolTLS.Options()
        let secret = Data(SHA256.hash(data: Data("brasa tv".utf8))).withUnsafeBytes { DispatchData(bytes: $0) }
        let identity = Data("brasa".utf8).withUnsafeBytes { DispatchData(bytes: $0) }
        sec_protocol_options_add_pre_shared_key(tls.securityProtocolOptions, secret as __DispatchData, identity as __DispatchData)
        sec_protocol_options_append_tls_ciphersuite(tls.securityProtocolOptions,
                                                    tls_ciphersuite_t(rawValue: UInt16(TLS_PSK_WITH_AES_128_GCM_SHA256))!)
        let tcp = NWProtocolTCP.Options()
        // A phone that walks out of the house says nothing. Without this the TV
        // would believe that it is still there.
        tcp.enableKeepalive = true
        tcp.keepaliveIdle = 10
        tcp.keepaliveInterval = 5
        tcp.keepaliveCount = 3
        return NWParameters(tls: tls, tcp: tcp)
    }

    /// The phone's answer to the TV's question. The digits themselves are never
    /// sent, and an answer is of no use for the next question.
    static func proof(code: String, question: Data) -> Data {
        Data(HMAC<SHA256>.authenticationCode(for: question, using: SymmetricKey(data: Data(code.utf8))))
    }

    static func isProof(_ answer: Data, code: String, question: Data) -> Bool {
        HMAC<SHA256>.isValidAuthenticationCode(answer, authenticating: question, using: SymmetricKey(data: Data(code.utf8)))
    }
}

struct LinkMessage: Codable {
    /// The TV asks a question, the phone answers with its proof, and the TV
    /// says hello or wrongCode. After that both may send shows.
    enum Kind: String, Codable { case question, answer, wrongCode, hello, show, rehearse }
    var kind: Kind
    var version = Link.version
    var show: Show?
    var data: Data?
}

/// One connection, with messages as a four-byte length followed by JSON.
final class LinkChannel {
    enum State { case connecting, ready, closed(NWError?) }

    let connection: NWConnection
    private(set) var wasReady = false
    private var isClosed = false
    var onState: ((State) -> Void)?
    var onMessage: ((LinkMessage) -> Void)?

    init(_ connection: NWConnection) { self.connection = connection }

    /// Everything, including the callbacks, happens on the main queue: there is
    /// a handful of small messages per minute.
    func start() {
        connection.stateUpdateHandler = { [weak self] state in
            guard let self else { return }
            Link.log.notice("connection: \(String(describing: state), privacy: .public)")
            switch state {
            case .ready:
                self.wasReady = true
                self.onState?(.ready)
                self.receive()
            case .failed(let e): self.close(e)
            case .waiting(let e): if self.wasReady { self.close(e) }
            case .cancelled: self.close(nil)
            default: break
            }
        }
        connection.start(queue: .main)
    }

    func close(_ error: NWError? = nil) {
        guard !isClosed else { return }
        isClosed = true
        connection.cancel()
        onState?(.closed(error))
        onState = nil
        onMessage = nil
    }

    func send(_ message: LinkMessage) {
        guard !isClosed, let body = try? JSONEncoder().encode(message), body.count <= Link.limit else { return }
        var n = UInt32(body.count).bigEndian
        connection.send(content: Data(bytes: &n, count: 4) + body, completion: .contentProcessed { [weak self] e in
            if let e { self?.close(e) }
        })
    }

    private func receive() {
        connection.receive(minimumIncompleteLength: 4, maximumLength: 4) { [weak self] head, _, _, error in
            guard let self, !self.isClosed else { return }
            guard let head, head.count == 4 else { return self.close(error) }
            let n = head.reduce(0) { $0 << 8 | Int($1) }
            guard n > 0, n <= Link.limit else { return self.close() }
            self.connection.receive(minimumIncompleteLength: n, maximumLength: n) { [weak self] body, _, _, error in
                guard let self, !self.isClosed else { return }
                guard let body, body.count == n else { return self.close(error) }
                // A message from a newer version is skipped, not fatal.
                if let m = try? JSONDecoder().decode(LinkMessage.self, from: body) { self.onMessage?(m) }
                self.receive()
            }
        }
    }
}

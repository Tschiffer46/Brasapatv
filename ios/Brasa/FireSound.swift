import AVFoundation

/// Two recordings of real fireplaces played on top of each other. Their loops
/// have different lengths, so the mix only repeats after more than an hour.
@MainActor
final class FireSound: ObservableObject {
    @Published var isOn: Bool {
        didSet {
            UserDefaults.standard.set(!isOn, forKey: Self.mutedKey)
            isOn ? resume() : pause()
        }
    }

    private static let mutedKey = "soundMuted"
    private let players: [AVAudioPlayer]

    init() {
        isOn = !UserDefaults.standard.bool(forKey: Self.mutedKey)
        // mixWithOthers: Christmas music from another app keeps playing.
        try? AVAudioSession.sharedInstance().setCategory(.playback, options: .mixWithOthers)
        players = ["knaster-1", "knaster-2"].compactMap { name in
            guard let url = Bundle.main.url(forResource: name, withExtension: "caf"),
                  let player = try? AVAudioPlayer(contentsOf: url) else { return nil }
            player.numberOfLoops = -1
            player.prepareToPlay()
            return player
        }
        NotificationCenter.default.addObserver(
            forName: AVAudioSession.interruptionNotification, object: nil, queue: .main
        ) { [weak self] note in
            guard let raw = note.userInfo?[AVAudioSessionInterruptionTypeKey] as? UInt,
                  AVAudioSession.InterruptionType(rawValue: raw) == .ended else { return }
            Task { @MainActor in self?.resume() }
        }
    }

    func resume() {
        guard isOn else { return }
        try? AVAudioSession.sharedInstance().setActive(true)
        players.forEach { $0.play() }
    }

    func pause() { players.forEach { $0.pause() } }
}

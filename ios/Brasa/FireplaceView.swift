import AVFoundation
import SwiftUI
import VideoToolbox

/// The fire, full screen, looping until the app is closed.
struct FireplaceView: UIViewRepresentable {
    func makeUIView(context: Context) -> PlayerView { PlayerView() }
    func updateUIView(_ view: PlayerView, context: Context) {}
}

final class PlayerView: UIView {
    override static var layerClass: AnyClass { AVPlayerLayer.self }
    private var playerLayer: AVPlayerLayer { layer as! AVPlayerLayer }
    private let player = AVQueuePlayer()
    private var looper: AVPlayerLooper?
    private var statusObservation: NSKeyValueObservation?

    override init(frame: CGRect) {
        super.init(frame: frame)
        backgroundColor = .black
        playerLayer.player = player
        playerLayer.videoGravity = .resizeAspectFill
        // The sound is played by FireSound. A muted player that never needs the
        // audio session leaves music from other apps alone.
        player.isMuted = true
        player.preventsDisplaySleepDuringVideoPlayback = true
        start()

        // AVPlayer is paused when the app goes to the background and stays
        // paused when it comes back.
        NotificationCenter.default.addObserver(
            self, selector: #selector(resume),
            name: UIApplication.didBecomeActiveNotification, object: nil)
    }

    required init?(coder: NSCoder) { fatalError("init(coder:) is not used") }

    private func start() {
        guard let url = Self.videoURL() else {
            assertionFailure("The fire video is missing from the bundle")
            return
        }
        let looper = AVPlayerLooper(player: player, templateItem: AVPlayerItem(url: url))
        self.looper = looper
        // A looper that has failed never recovers. Over a whole evening a
        // media services reset is possible, so build a new one instead of
        // leaving a black screen.
        statusObservation = looper.observe(\.status) { [weak self] looper, _ in
            guard looper.status == .failed else { return }
            DispatchQueue.main.asyncAfter(deadline: .now() + 1) { self?.start() }
        }
        player.play()
    }

    @objc private func resume() { player.play() }

    /// 4K HEVC where the box decodes it in hardware and the TV can show it,
    /// 1080p H.264 otherwise (Apple TV HD, 1080p sets).
    private static func videoURL() -> URL? {
        let wants4K = UIScreen.main.nativeBounds.width > 1920
            && VTIsHardwareDecodeSupported(kCMVideoCodecType_HEVC)
        let names = wants4K ? ["brasa-4k", "brasa-1080"] : ["brasa-1080", "brasa-4k"]
        return names.lazy.compactMap { Bundle.main.url(forResource: $0, withExtension: "mp4") }.first
    }
}

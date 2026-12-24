import AVFoundation
import CoreVideo

/// Plays one film over and over and hands out its pictures one by one, each
/// with its number, so that the words can be drawn for exactly that picture.
final class FilmPlayer {
    struct Picture {
        let buffer: CVPixelBuffer
        let number: Int
    }

    private let player = AVPlayer()
    private let url: URL
    private let frames: Int
    private let fps: Double
    private let format: OSType
    private var output: AVPlayerItemVideoOutput?
    private var watch: NSKeyValueObservation?
    private var ended: NSObjectProtocol?
    private var shouldPlay = false

    init(_ url: URL, frames: Int, fps: Double, tenBit: Bool) {
        self.url = url
        self.frames = frames
        self.fps = fps
        format = tenBit ? kCVPixelFormatType_420YpCbCr10BiPlanarVideoRange : kCVPixelFormatType_420YpCbCr8BiPlanarVideoRange
        // The sound is played by FireSound. A muted player that never needs the
        // audio session leaves music from other apps alone.
        player.isMuted = true
        player.preventsDisplaySleepDuringVideoPlayback = true
        player.automaticallyWaitsToMinimizeStalling = false
        load()
    }

    deinit {
        if let ended { NotificationCenter.default.removeObserver(ended) }
    }

    /// Also called when the app comes back: AVPlayer is paused when the app goes
    /// to the background and stays paused.
    func play() {
        shouldPlay = true
        player.play()
    }

    private func load() {
        Task { @MainActor [weak self, url, frames, fps] in
            guard let item = await Self.item(url, frames: frames, fps: fps) else { return }
            self?.install(item)
        }
    }

    /// The film repeated many times in one item. Two items after each other can
    /// leave a gap at the seam; this has none.
    private static func item(_ url: URL, frames: Int, fps: Double) async -> AVPlayerItem? {
        let asset = AVURLAsset(url: url, options: [AVURLAssetPreferPreciseDurationAndTimingKey: true])
        guard let source = try? await asset.loadTracks(withMediaType: .video).first else { return nil }
        let all = AVMutableComposition()
        guard let track = all.addMutableTrack(withMediaType: .video, preferredTrackID: kCMPersistentTrackID_Invalid) else { return nil }
        let length = CMTime(value: CMTimeValue(frames), timescale: CMTimeScale(fps))
        let range = CMTimeRange(start: .zero, duration: length)
        let times = Int((12 * 3600 / length.seconds).rounded(.up))
        for n in 0..<times {
            let at = CMTimeMultiply(length, multiplier: Int32(n))
            do { try track.insertTimeRange(range, of: source, at: at) } catch { return nil }
        }
        return AVPlayerItem(asset: all)
    }

    private func install(_ item: AVPlayerItem) {
        let output = AVPlayerItemVideoOutput(pixelBufferAttributes: [
            kCVPixelBufferPixelFormatTypeKey as String: format,
            kCVPixelBufferMetalCompatibilityKey as String: true
        ])
        item.add(output)
        self.output = output
        // An item that has failed never recovers. Over a whole evening a media
        // services reset is possible, so start over instead of freezing.
        watch = item.observe(\.status) { [weak self] item, _ in
            guard item.status == .failed else { return }
            DispatchQueue.main.asyncAfter(deadline: .now() + 1) { self?.load() }
        }
        if let ended { NotificationCenter.default.removeObserver(ended) }
        ended = NotificationCenter.default.addObserver(forName: .AVPlayerItemDidPlayToEndTime, object: item, queue: .main) { [weak self] _ in
            self?.player.seek(to: .zero)
            self?.player.play()
        }
        player.replaceCurrentItem(with: item)
        if shouldPlay { player.play() }
    }

    /// The picture that belongs on the screen at this moment, if it is a new one.
    func picture(at host: CFTimeInterval) -> Picture? {
        guard let output else { return nil }
        let time = output.itemTime(forHostTime: host)
        guard output.hasNewPixelBuffer(forItemTime: time) else { return nil }
        var shown = CMTime.invalid
        guard let buffer = output.copyPixelBuffer(forItemTime: time, itemTimeForDisplay: &shown) else { return nil }
        let seconds = shown.isNumeric ? shown.seconds : time.seconds
        return Picture(buffer: buffer, number: Int((seconds * fps).rounded()) % frames)
    }
}

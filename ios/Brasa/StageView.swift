import AVFoundation
import MetalKit
import SwiftUI
import VideoToolbox

/// The fire with everybody in front of it, full screen.
struct StageView: UIViewRepresentable {
    let moment: Moment
    let names: [String]

    func makeUIView(context: Context) -> StageUIView { StageUIView() }
    func updateUIView(_ view: StageUIView, context: Context) {
        // Ten seconds before midnight the party film is made ready, so that it
        // starts on the stroke and not a second later.
        view.show(film: moment.film.rawValue, soon: moment.figure == nil ? nil : Moment.Film.jubel.rawValue)
        view.say(names: names, banner: moment.banner)
    }
    static func dismantleUIView(_ view: StageUIView, coordinator: ()) { view.stop() }
}

final class StageUIView: UIView {
    override static var layerClass: AnyClass { CAMetalLayer.self }
    private var metal: CAMetalLayer { layer as! CAMetalLayer }

    private let renderer = StageRenderer()
    private var cache: CVMetalTextureCache?
    private var link: CADisplayLink?
    private var last: (film: StageRenderer.Film, frame: Data?, keep: AnyObject)?

    /// A film with its words.
    private struct Reel {
        let name: String
        let player: FilmPlayer
        let track: LabelTrack
    }
    private var reel: Reel?                 // on screen
    private var upcoming: Reel?                 // being made ready
    private var wanted: String?

    private enum Curtain { case open, closing(CFTimeInterval), opening(CFTimeInterval) }
    private var curtain = Curtain.open
    private static let curtainTime: CFTimeInterval = 0.5

    private var said: [String] = []
    private let painting = DispatchQueue(label: "painting", qos: .userInitiated)
    private var orders: [Int: Int] = [:]    // the latest order per label

    init() {
        super.init(frame: .zero)
        backgroundColor = .black
        isOpaque = true
        guard let renderer else { return }
        metal.device = renderer.device
        metal.pixelFormat = .bgra8Unorm
        metal.framebufferOnly = true
        metal.drawableSize = Self.is4K ? CGSize(width: 3840, height: 2160) : CGSize(width: 1920, height: 1080)
        CVMetalTextureCacheCreate(nil, nil, renderer.device, nil, &cache)
        let link = CADisplayLink(target: self, selector: #selector(tick))
        link.add(to: .main, forMode: .common)
        self.link = link
        NotificationCenter.default.addObserver(self, selector: #selector(resume),
                                               name: UIApplication.didBecomeActiveNotification, object: nil)
    }

    required init?(coder: NSCoder) { fatalError("init(coder:) is not used") }

    // The layer would otherwise be given a drawable in points when it is laid
    // out, half the size the film has.
    override func layoutSubviews() {
        super.layoutSubviews()
        metal.drawableSize = Self.is4K ? CGSize(width: 3840, height: 2160) : CGSize(width: 1920, height: 1080)
    }

    // A display link keeps its target alive until it is told to stop.
    func stop() { link?.invalidate() }
    @objc private func resume() { reel?.player.play() }

    // MARK: film

    func show(film name: String, soon: String?) {
        wanted = name
        if name != reel?.name {
            if upcoming?.name != name { upcoming = load(name) }
            upcoming?.player.play()
            // Midnight does not wait for a curtain, and the first film has
            // nothing to draw it over.
            if reel != nil, name != Moment.Film.jubel.rawValue, case .open = curtain { curtain = .closing(CACurrentMediaTime()) }
        } else if let soon, soon != name {
            if upcoming?.name != soon { upcoming = load(soon) }
        } else {
            upcoming = nil      // changed back before it was shown
        }
    }

    private func load(_ name: String) -> Reel? {
        guard let url = Self.url(name), let data = Bundle.main.url(forResource: name, withExtension: "spar"),
              let track = try? LabelTrack(url: data) else {
            assertionFailure("The film \(name) is missing from the bundle")
            return nil
        }
        let player = FilmPlayer(url, frames: track.header.frames, fps: track.header.fps,
                                // The oldest boxes have no hardware for ten bits, and the 1080p film has eight.
                                tenBit: url.lastPathComponent.contains("-4k"))
        return Reel(name: name, player: player, track: track)
    }

    /// 4K HEVC where the box decodes it in hardware and the TV can show it,
    /// 1080p H.264 otherwise (Apple TV HD, 1080p sets).
    static let is4K = UIScreen.main.nativeBounds.width > 1920 && VTIsHardwareDecodeSupported(kCMVideoCodecType_HEVC)
    private static func url(_ name: String) -> URL? {
        let order = is4K ? ["-4k", "-1080"] : ["-1080", "-4k"]
        return order.lazy.compactMap { Bundle.main.url(forResource: name + $0, withExtension: "mp4") }.first
    }

    // MARK: words

    func say(names: [String], banner: String) {
        let words = names + [banner]
        for (i, text) in words.enumerated() where i >= said.count || said[i] != text {
            let order = (orders[i] ?? 0) + 1
            orders[i] = order
            painting.async { [weak self] in
                let art = LabelPainter.paint(text, style: i == names.count ? .banner : .hat)
                DispatchQueue.main.async {
                    // Someone who types fast has already ordered the next one.
                    guard let self, self.orders[i] == order else { return }
                    self.renderer?.setArt(art, label: i)
                }
            }
        }
        said = words
    }

    // MARK: drawing

    @objc private func tick(_ link: CADisplayLink) {
        guard let renderer else { return }
        let now = CACurrentMediaTime()
        var light: Float = 1
        var closed = false
        switch curtain {
        case .open: break
        case let .closing(start):
            let q = (now - start) / Self.curtainTime
            light = Float(max(0, 1 - q))
            closed = q >= 1
            // Changed back while it was closing.
            if wanted == reel?.name { curtain = .opening(now - Self.curtainTime * (1 - min(q, 1))) }
        case let .opening(start):
            let q = (now - start) / Self.curtainTime
            light = Float(min(1, q))
            if q >= 1 { curtain = .open }
        }

        // The next film takes over with its first picture, not before: until
        // then there is nothing to show.
        let cut = reel == nil || wanted == Moment.Film.jubel.rawValue
        if let made = upcoming, made.name == wanted, cut || closed, let picture = made.player.picture(at: link.targetTimestamp),
           let film = textures(picture.buffer) {
            if !cut || reel == nil {
                curtain = .opening(now)
                light = 0
            }
            reel = made
            upcoming = nil
            renderer.use(made.track.header)
            last = (film.0, made.track.frame(picture.number), film.1)
            draw(light)
            return
        }

        var fresh = false
        if let reel, let picture = reel.player.picture(at: link.targetTimestamp), let film = textures(picture.buffer) {
            last = (film.0, reel.track.frame(picture.number), film.1)
            fresh = true
        }
        if case .open = curtain, !fresh, !renderer.isChanging { return }
        draw(light)
    }

    private func draw(_ light: Float) {
        guard let renderer, let last, let drawable = metal.nextDrawable() else { return }
        renderer.draw(last.film, frame: last.frame, fade: light, to: drawable, keep: last.keep)
    }

    private final class Kept {
        let things: [Any]
        init(_ things: [Any]) { self.things = things }
    }

    private func textures(_ buffer: CVPixelBuffer) -> (StageRenderer.Film, AnyObject)? {
        guard let cache else { return nil }
        let ten = CVPixelBufferGetPixelFormatType(buffer) == kCVPixelFormatType_420YpCbCr10BiPlanarVideoRange
        func plane(_ n: Int, _ format: MTLPixelFormat) -> (CVMetalTexture, MTLTexture)? {
            var made: CVMetalTexture?
            CVMetalTextureCacheCreateTextureFromImage(nil, cache, buffer, nil, format,
                                                      CVPixelBufferGetWidthOfPlane(buffer, n), CVPixelBufferGetHeightOfPlane(buffer, n), n, &made)
            guard let made, let t = CVMetalTextureGetTexture(made) else { return nil }
            return (made, t)
        }
        guard let y = plane(0, ten ? .r16Unorm : .r8Unorm), let c = plane(1, ten ? .rg16Unorm : .rg8Unorm) else { return nil }
        return (.video(luma: y.1, chroma: c.1, tenBit: ten), Kept([buffer, y.0, c.0]))
    }
}

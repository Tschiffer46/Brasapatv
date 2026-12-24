import MetalKit
import SwiftUI

/// The room with the words in place, drawn by the same code as on the TV.
struct PreviewView: UIViewRepresentable {
    let theme: Theme
    let names: [String]
    let banner: String

    func makeUIView(context: Context) -> PreviewUIView { PreviewUIView() }
    func updateUIView(_ view: PreviewUIView, context: Context) {
        view.show(theme, words: names + [banner])
    }
    static func dismantleUIView(_ view: PreviewUIView, coordinator: ()) { view.stop() }
}

final class PreviewUIView: UIView {
    override static var layerClass: AnyClass { CAMetalLayer.self }
    private var metal: CAMetalLayer { layer as! CAMetalLayer }
    private let renderer = StageRenderer()
    private var picture: MTLTexture?
    private var frameData: Data?
    private var theme: Theme?
    private var said: [String] = []
    private var orders: [Int: Int] = [:]
    private var link: CADisplayLink?
    private var needsDrawing = true
    private let painting = DispatchQueue(label: "painting", qos: .userInitiated)

    init() {
        super.init(frame: .zero)
        backgroundColor = .black
        metal.device = renderer?.device
        metal.pixelFormat = .bgra8Unorm
        let link = CADisplayLink(target: self, selector: #selector(tick))
        link.add(to: .main, forMode: .common)
        self.link = link
    }

    required init?(coder: NSCoder) { fatalError("init(coder:) is not used") }
    func stop() { link?.invalidate() }

    override func layoutSubviews() {
        super.layoutSubviews()
        let s = UIScreen.main.scale
        metal.contentsScale = s
        metal.drawableSize = CGSize(width: max(1, bounds.width * s), height: max(1, bounds.height * s))
        needsDrawing = true
    }

    func show(_ theme: Theme, words: [String]) {
        if theme != self.theme { load(theme) }
        for (i, text) in words.enumerated() where i >= said.count || said[i] != text {
            let order = (orders[i] ?? 0) + 1
            orders[i] = order
            painting.async { [weak self] in
                let art = LabelPainter.paint(text, style: i == words.count - 1 ? .banner : .hat)
                DispatchQueue.main.async {
                    guard let self, self.orders[i] == order else { return }
                    self.renderer?.setArt(art, label: i)
                }
            }
        }
        said = words
    }

    private func load(_ theme: Theme) {
        self.theme = theme
        guard let renderer,
              let image = Bundle.main.url(forResource: "\(theme.rawValue)-still", withExtension: "jpg"),
              let data = Bundle.main.url(forResource: "\(theme.rawValue)-still", withExtension: "spar"),
              let track = try? LabelTrack(url: data) else { return }
        // Not as sRGB: the film's values go to the screen as they are, and the
        // picture has to be treated the same way.
        picture = try? MTKTextureLoader(device: renderer.device).newTexture(URL: image, options: [.SRGB: false])
        frameData = track.frame(0)
        renderer.use(track.header)
        needsDrawing = true
    }

    @objc private func tick() {
        guard let renderer, let picture, needsDrawing || renderer.isChanging, let drawable = metal.nextDrawable() else { return }
        needsDrawing = false
        renderer.draw(.still(picture), frame: frameData, fade: 1, to: drawable)
    }
}

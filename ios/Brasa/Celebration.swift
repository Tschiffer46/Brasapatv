import SwiftUI

/// Fireworks and confetti at midnight, in front of the fire.
struct Celebration: UIViewRepresentable {
    func makeUIView(context: Context) -> CelebrationView { CelebrationView() }
    func updateUIView(_ view: CelebrationView, context: Context) {}
}

final class CelebrationView: UIView {
    private let confetti = CAEmitterLayer()
    private let rockets = CAEmitterLayer()
    private static let colours: [UIColor] = [
        UIColor(red: 0.95, green: 0.74, blue: 0.30, alpha: 1), UIColor(red: 0.96, green: 0.93, blue: 0.84, alpha: 1),
        UIColor(red: 0.80, green: 0.20, blue: 0.22, alpha: 1), UIColor(red: 0.20, green: 0.55, blue: 0.40, alpha: 1),
        UIColor(red: 0.42, green: 0.55, blue: 0.86, alpha: 1)
    ]
    private static let fire: [(CGFloat, CGFloat, CGFloat)] = [(1, 0.78, 0.36), (1, 0.95, 0.82), (1, 0.36, 0.34), (0.42, 0.95, 0.60), (0.50, 0.68, 1)]

    init() {
        super.init(frame: .zero)
        isUserInteractionEnabled = false
        confetti.emitterShape = .line
        confetti.emitterCells = Self.colours.flatMap { colour in [CGSize(width: 16, height: 10), CGSize(width: 11, height: 11)].map { Self.paper($0, colour) } }
        rockets.emitterShape = .line
        rockets.renderMode = .additive
        rockets.emitterCells = Self.fire.enumerated().map { n, colour in
            // Not the same pace for all, or they burst in step.
            let rocket = Self.rocket(colour)
            rocket.birthRate = [0.47, 0.41, 0.53, 0.35, 0.44][n]
            return rocket
        }
        // A salvo on the stroke of twelve, and then one now and then.
        rockets.birthRate = 2.5
        DispatchQueue.main.asyncAfter(deadline: .now() + 4) { [weak self] in self?.rockets.birthRate = 1 }
        layer.addSublayer(rockets)
        layer.addSublayer(confetti)
    }

    required init?(coder: NSCoder) { fatalError("init(coder:) is not used") }

    override func layoutSubviews() {
        super.layoutSubviews()
        for l in [confetti, rockets] { l.frame = bounds }
        confetti.emitterPosition = CGPoint(x: bounds.midX, y: -30)
        confetti.emitterSize = CGSize(width: bounds.width, height: 1)
        rockets.emitterPosition = CGPoint(x: bounds.midX, y: bounds.height * 0.86)
        rockets.emitterSize = CGSize(width: bounds.width * 0.8, height: 1)
    }

    private static func paper(_ size: CGSize, _ colour: UIColor) -> CAEmitterCell {
        let c = CAEmitterCell()
        c.contents = UIGraphicsImageRenderer(size: size).image { k in
            UIColor.white.setFill()
            k.fill(CGRect(origin: .zero, size: size))
        }.cgImage
        c.color = colour.cgColor
        c.redRange = 0.12
        c.greenRange = 0.12
        c.blueRange = 0.12
        c.birthRate = 5
        c.lifetime = 11
        c.velocity = 130
        c.velocityRange = 60
        c.yAcceleration = 26
        c.emissionLongitude = .pi
        c.emissionRange = .pi / 5
        c.spin = 2.2
        c.spinRange = 4
        c.scale = 1
        c.scaleRange = 0.45
        return c
    }

    private static func rocket(_ colour: (CGFloat, CGFloat, CGFloat)) -> CAEmitterCell {
        let dot = UIGraphicsImageRenderer(size: CGSize(width: 24, height: 24)).image { k in
            let colours = [UIColor.white.cgColor, UIColor.white.withAlphaComponent(0).cgColor] as CFArray
            let g = CGGradient(colorsSpace: CGColorSpaceCreateDeviceRGB(), colors: colours, locations: [0, 1])!
            let m = CGPoint(x: 12, y: 12)
            k.cgContext.drawRadialGradient(g, startCenter: m, startRadius: 0, endCenter: m, endRadius: 12, options: [])
        }.cgImage
        let up = CAEmitterCell()
        up.lifetime = 1.35
        up.velocity = 640
        up.velocityRange = 150
        up.yAcceleration = 120
        // With a line as the emitter zero is straight up, and not to the right.
        up.emissionLongitude = 0
        up.emissionRange = .pi / 9
        // The sparks take their colour from the rocket.
        up.color = UIColor(red: colour.0, green: colour.1, blue: colour.2, alpha: 1).cgColor

        let trail = CAEmitterCell()
        trail.contents = dot
        trail.birthRate = 45
        trail.lifetime = 0.45
        trail.velocity = 20
        trail.emissionRange = .pi * 2
        trail.scale = 0.28
        trail.scaleSpeed = -0.5
        trail.alphaSpeed = -2
        trail.duration = 1.2

        let spark = CAEmitterCell()
        spark.contents = dot
        spark.birthRate = 9000
        spark.beginTime = 1.25
        spark.duration = 0.04
        spark.lifetime = 2.3
        spark.lifetimeRange = 0.5
        spark.velocity = 400
        spark.velocityRange = 160
        spark.yAcceleration = 150
        spark.emissionRange = .pi * 2
        spark.scale = 0.75
        spark.scaleSpeed = -0.24
        spark.alphaSpeed = -0.42
        up.emitterCells = [trail, spark]
        return up
    }
}

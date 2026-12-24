import CoreText
import UIKit

/// A text as embroidery: red is where the thread lies, green the shadow it
/// throws on the wool around it, blue how light each thread is.
struct LabelArt {
    let width: Int, height: Int
    var pixels: [UInt8]
}

enum LabelPainter {
    struct Style {
        let width: Int, height: Int
        /// The largest box the text may fill, and the largest font size.
        let boxWidth: CGFloat, boxHeight: CGFloat, maxSize: CGFloat
        /// Texture pixels per pixel of the knitted pattern the text sits on, so
        /// that the threads are as thick on the banner as on the hats.
        let scale: CGFloat
        /// Room kept below the line, in font sizes, for a text without a g or a
        /// y. Otherwise it grows and sits on the border of the banner.
        let below: CGFloat

        static let hat = Style(width: 800, height: 308, boxWidth: 583, boxHeight: 286, maxSize: 240, scale: 1, below: 0)
        static let banner = Style(width: 4096, height: 422, boxWidth: 3990, boxHeight: 384, maxSize: 430, scale: 0.826, below: 0.2)
    }

    /// Nil for an empty text. Takes some tens of milliseconds for the banner:
    /// call it off the main thread.
    static func paint(_ text: String, style: Style) -> LabelArt? {
        guard !text.isEmpty, let mask = draw(text, style: style) else { return nil }
        let (w, h) = (style.width, style.height)
        let wide = blur(mask, w, h, radius: Int(5 * style.scale.rounded(.up)))
        let near = blur(mask, w, h, radius: Int(3 * style.scale.rounded(.up)))
        let step = Float(1.25 / style.scale)
        var out = [UInt8](repeating: 0, count: w * h * 4)
        out.withUnsafeMutableBufferPointer { o in
            for y in 0..<h {
                for x in 0..<w {
                    let i = y * w + x
                    let m = Float(mask[i]) / 255
                    let shadow = 0.55 * Float(wide[i]) / 255 * (1 - m)
                    if m == 0 && shadow < 0.004 { continue }
                    // Satin stitch: threads across, raised in the middle.
                    let thread = 0.80 + 0.20 * sin((Float(x) * 0.9 + Float(y) * 0.45) * step)
                    let raised = max(0, min(1, Float(near[i]) / 255 * 2 - 1)).squareRoot()
                    let light = (0.62 + 0.38 * thread) * (0.84 + 0.16 * raised)
                    o[i * 4] = mask[i]
                    o[i * 4 + 1] = UInt8(shadow * 255)
                    o[i * 4 + 2] = UInt8(min(1, light) * 255)
                    o[i * 4 + 3] = 255
                }
            }
        }
        return LabelArt(width: w, height: h, pixels: out)
    }

    private static func draw(_ text: String, style: Style) -> [UInt8]? {
        let name = "Pacifico-Regular"
        func line(_ size: CGFloat) -> CTLine {
            let font = UIFont(name: name, size: size) ?? .systemFont(ofSize: size, weight: .bold)
            // A negative stroke width fills the letters too: a little bolder
            // than the font, or the thin strokes drown in the wool.
            let stroke = -900 * style.scale / size
            return CTLineCreateWithAttributedString(NSAttributedString(string: text, attributes: [
                .font: font,
                NSAttributedString.Key(kCTForegroundColorAttributeName as String): UIColor.white.cgColor,
                NSAttributedString.Key(kCTStrokeColorAttributeName as String): UIColor.white.cgColor,
                NSAttributedString.Key(kCTStrokeWidthAttributeName as String): stroke
            ]))
        }
        func bounds(_ line: CTLine, _ size: CGFloat) -> CGRect {
            let ink = CTLineGetBoundsWithOptions(line, .useGlyphPathBounds)
            guard style.below > 0, ink.height > 0 else { return ink }
            let low = min(ink.minY, -style.below * size)
            return CGRect(x: ink.minX, y: low, width: ink.width, height: ink.maxY - low)
        }
        let probe = bounds(line(100), 100)
        guard probe.width > 0, probe.height > 0, probe.width.isFinite, probe.height.isFinite else { return nil }
        let size = min(style.maxSize, 100 * min(style.boxWidth / probe.width, style.boxHeight / probe.height))
        let made = line(size)
        let box = bounds(made, size)
        let (w, h) = (style.width, style.height)
        var mask = [UInt8](repeating: 0, count: w * h)
        let drawn = mask.withUnsafeMutableBytes { raw -> Bool in
            guard let c = CGContext(data: raw.baseAddress, width: w, height: h, bitsPerComponent: 8,
                                    bytesPerRow: w, space: CGColorSpaceCreateDeviceGray(),
                                    bitmapInfo: CGImageAlphaInfo.none.rawValue) else { return false }
            c.setLineJoin(.round)
            c.textPosition = CGPoint(x: CGFloat(w) / 2 - box.midX, y: CGFloat(h) / 2 - box.midY)
            CTLineDraw(made, c)
            return true
        }
        return drawn ? mask : nil
    }

    /// Three box blurs, which is close to a Gaussian.
    static func blur(_ source: [UInt8], _ w: Int, _ h: Int, radius r: Int) -> [UInt8] {
        guard r > 0, w > 2 * r, h > 2 * r else { return source }
        var a = source
        var b = [UInt8](repeating: 0, count: w * h)
        let n = Int32(2 * r + 1)
        a.withUnsafeMutableBufferPointer { a in
            b.withUnsafeMutableBufferPointer { b in
                for _ in 0..<3 {
                    for y in 0..<h {
                        let row = y * w
                        var sum: Int32 = 0
                        for x in -r...r { sum += Int32(a[row + min(max(x, 0), w - 1)]) }
                        for x in 0..<w {
                            b[row + x] = UInt8(sum / n)
                            sum += Int32(a[row + min(x + r + 1, w - 1)]) - Int32(a[row + max(x - r, 0)])
                        }
                    }
                    for x in 0..<w {
                        var sum: Int32 = 0
                        for y in -r...r { sum += Int32(b[min(max(y, 0), h - 1) * w + x]) }
                        for y in 0..<h {
                            a[y * w + x] = UInt8(sum / n)
                            sum += Int32(b[min(y + r + 1, h - 1) * w + x]) - Int32(b[max(y - r, 0) * w + x])
                        }
                    }
                }
            }
        }
        return a
    }
}

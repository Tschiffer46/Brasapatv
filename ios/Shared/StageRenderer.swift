import CoreVideo
import Metal
import QuartzCore

/// Draws a film frame and sews the words onto it. Used by the TV for the film
/// and by the phone for its preview.
final class StageRenderer {
    enum Film {
        case video(luma: MTLTexture, chroma: MTLTexture, tenBit: Bool)
        case still(MTLTexture)
    }

    /// The textures one screen frame needs. There are three sets, since the GPU
    /// may still be reading the last one when the next frame is prepared.
    private final class FrameSet {
        var mesh: MTLBuffer
        var light: [MTLTexture] = []
        var vis: [MTLTexture?] = []
        init(mesh: MTLBuffer) { self.mesh = mesh }
    }

    private struct FilmUniforms {
        var luma = SIMD2<Float>(1, 0), chroma = SIMD2<Float>(1, 0)
        var fade: Float = 1
        var isRGB: UInt32 = 0
    }
    private struct LabelUniforms {
        var ink: SIMD4<Float>
        var film: SIMD2<Float>
        var cols: UInt32, rows: UInt32
        var fade: Float
        var alwaysInSight: UInt32
    }
    private struct Words {
        var shown: MTLTexture?
        var leaving: MTLTexture?
        var since: CFTimeInterval = 0
    }
    private static let swapTime: CFTimeInterval = 0.45

    let device: MTLDevice
    let queue: MTLCommandQueue
    private let filmPipeline: MTLRenderPipelineState
    private let labelPipeline: MTLRenderPipelineState
    private let free = DispatchSemaphore(value: 3)
    private var sets: [FrameSet] = []
    private var turn = 0
    private var indices: [String: (MTLBuffer, Int)] = [:]
    private var header: LabelTrack.Header?
    private var words: [Words] = []

    init?(device: MTLDevice? = MTLCreateSystemDefaultDevice(), format: MTLPixelFormat = .bgra8Unorm) {
        guard let device, let queue = device.makeCommandQueue(), let library = device.makeDefaultLibrary() else { return nil }
        self.device = device
        self.queue = queue
        let film = MTLRenderPipelineDescriptor()
        film.vertexFunction = library.makeFunction(name: "filmVertex")
        film.fragmentFunction = library.makeFunction(name: "filmFragment")
        film.colorAttachments[0].pixelFormat = format
        let label = MTLRenderPipelineDescriptor()
        label.vertexFunction = library.makeFunction(name: "labelVertex")
        label.fragmentFunction = library.makeFunction(name: "labelFragment")
        let c = label.colorAttachments[0]!
        c.pixelFormat = format
        c.isBlendingEnabled = true
        c.sourceRGBBlendFactor = .one
        c.sourceAlphaBlendFactor = .one
        c.destinationRGBBlendFactor = .oneMinusSourceAlpha
        c.destinationAlphaBlendFactor = .oneMinusSourceAlpha
        guard let a = try? device.makeRenderPipelineState(descriptor: film),
              let b = try? device.makeRenderPipelineState(descriptor: label) else { return nil }
        filmPipeline = a
        labelPipeline = b
    }

    /// Words change with a short cross-fade, also while someone is typing.
    var isChanging: Bool {
        let now = CACurrentMediaTime()
        return words.contains { now - $0.since < Self.swapTime + 0.1 }
    }

    func setArt(_ art: LabelArt?, label: Int) {
        while words.count <= label { words.append(Words()) }
        words[label].leaving = words[label].shown
        words[label].shown = art.flatMap(texture)
        words[label].since = CACurrentMediaTime()
    }

    private func texture(_ art: LabelArt) -> MTLTexture? {
        let d = MTLTextureDescriptor.texture2DDescriptor(pixelFormat: .rgba8Unorm, width: art.width, height: art.height, mipmapped: true)
        d.usage = .shaderRead
        guard let t = device.makeTexture(descriptor: d) else { return nil }
        art.pixels.withUnsafeBytes {
            t.replace(region: MTLRegionMake2D(0, 0, art.width, art.height), mipmapLevel: 0, withBytes: $0.baseAddress!, bytesPerRow: art.width * 4)
        }
        // The text is drawn at a quarter of its size on a hat. Without the
        // smaller versions the threads would glitter when a gnome moves.
        if let b = queue.makeCommandBuffer(), let e = b.makeBlitCommandEncoder() {
            e.generateMipmaps(for: t)
            e.endEncoding()
            b.commit()
        }
        return t
    }

    /// Call when the film changes to one with another track.
    func use(_ header: LabelTrack.Header) {
        self.header = header
        // Frames in flight keep their own references to the old sets.
        sets = (0..<3).compactMap { _ in
            guard let mesh = device.makeBuffer(length: header.meshSize, options: .storageModeShared) else { return nil }
            let set = FrameSet(mesh: mesh)
            for l in header.labels {
                guard let light = small(.rgba8Unorm, l.lightWidth, l.lightHeight) else { return nil }
                set.light.append(light)
                set.vis.append(l.visWidth > 0 ? small(.r8Unorm, l.visWidth, l.visHeight) : nil)
            }
            return set
        }
        turn = 0
    }

    private func small(_ format: MTLPixelFormat, _ w: Int, _ h: Int) -> MTLTexture? {
        let d = MTLTextureDescriptor.texture2DDescriptor(pixelFormat: format, width: w, height: h, mipmapped: false)
        d.usage = .shaderRead
        return device.makeTexture(descriptor: d)
    }

    /// - Parameters:
    ///   - frame: the track's bytes for exactly this film frame.
    ///   - keep: something that must live until the GPU is done, such as the
    ///     video buffer behind the textures.
    func draw(_ film: Film, frame: Data?, fade: Float, to drawable: CAMetalDrawable, keep: AnyObject? = nil) {
        guard let commands = queue.makeCommandBuffer() else { return }
        free.wait()
        commands.addCompletedHandler { [free] _ in
            withExtendedLifetime(keep) {}
            free.signal()
        }
        encode(film, frame: frame, fade: fade, texture: drawable.texture, commands: commands)
        commands.present(drawable)
        commands.commit()
    }

    private func encode(_ film: Film, frame: Data?, fade: Float, texture: MTLTexture, commands: MTLCommandBuffer) {
        let pass = MTLRenderPassDescriptor()
        pass.colorAttachments[0].texture = texture
        pass.colorAttachments[0].loadAction = .clear
        pass.colorAttachments[0].storeAction = .store
        pass.colorAttachments[0].clearColor = MTLClearColor(red: 0, green: 0, blue: 0, alpha: 1)
        guard let e = commands.makeRenderCommandEncoder(descriptor: pass) else { return }
        defer { e.endEncoding() }

        var u = FilmUniforms()
        u.fade = fade
        e.setRenderPipelineState(filmPipeline)
        switch film {
        case let .video(luma, chroma, tenBit):
            // Video range. Ten-bit samples sit in the upper bits of 16.
            u.luma = tenBit ? SIMD2<Float>(65535.0 / 64 / 876, -64.0 / 876) : SIMD2<Float>(255.0 / 219, -16.0 / 219)
            u.chroma = tenBit ? SIMD2<Float>(65535.0 / 64 / 896, -512.0 / 896) : SIMD2<Float>(255.0 / 224, -128.0 / 224)
            e.setFragmentTexture(luma, index: 0)
            e.setFragmentTexture(chroma, index: 1)
        case let .still(t):
            u.isRGB = 1
            e.setFragmentTexture(t, index: 0)
            e.setFragmentTexture(t, index: 1)
        }
        e.setFragmentBytes(&u, length: MemoryLayout<FilmUniforms>.stride, index: 0)
        e.drawPrimitives(type: .triangle, vertexStart: 0, vertexCount: 3)

        guard let header, let frame, frame.count >= header.frameSize, !sets.isEmpty else { return }
        let set = sets[turn % sets.count]
        turn += 1
        fill(set, from: frame, header: header)
        e.setRenderPipelineState(labelPipeline)
        // When a gnome looks far to the side, a part of the name is on the back of
        // the hat. Those pieces lie over the front ones and must not be drawn.
        e.setFrontFacing(.counterClockwise)
        e.setCullMode(.back)
        let now = CACurrentMediaTime()
        for (i, l) in header.labels.enumerated() where i < words.count {
            guard let (index, count) = indexBuffer(l) else { continue }
            let q = Float(min(max((now - words[i].since) / Self.swapTime, 0), 1))
            for (art, share) in [(words[i].leaving, 1 - q), (words[i].shown, q)] {
                guard let art, share > 0 else { continue }
                var v = LabelUniforms(ink: [l.ink[0], l.ink[1], l.ink[2], share], film: [header.film[0], header.film[1]],
                                      cols: UInt32(l.cols), rows: UInt32(l.rows), fade: fade, alwaysInSight: set.vis[i] == nil ? 1 : 0)
                e.setVertexBuffer(set.mesh, offset: l.meshOffset, index: 0)
                e.setVertexBytes(&v, length: MemoryLayout<LabelUniforms>.stride, index: 1)
                e.setFragmentBytes(&v, length: MemoryLayout<LabelUniforms>.stride, index: 1)
                e.setFragmentTexture(art, index: 0)
                e.setFragmentTexture(set.light[i], index: 1)
                e.setFragmentTexture(set.vis[i] ?? set.light[i], index: 2)
                e.drawIndexedPrimitives(type: .triangle, indexCount: count, indexType: .uint16, indexBuffer: index, indexBufferOffset: 0)
            }
            if q >= 1 { words[i].leaving = nil }
        }
    }

    private func fill(_ set: FrameSet, from frame: Data, header: LabelTrack.Header) {
        frame.withUnsafeBytes { raw in
            let p = raw.baseAddress!
            set.mesh.contents().copyMemory(from: p, byteCount: header.meshSize)
            for (i, l) in header.labels.enumerated() {
                set.light[i].replace(region: MTLRegionMake2D(0, 0, l.lightWidth, l.lightHeight), mipmapLevel: 0,
                                     withBytes: p + l.lightOffset, bytesPerRow: l.lightWidth * 4)
                set.vis[i]?.replace(region: MTLRegionMake2D(0, 0, l.visWidth, l.visHeight), mipmapLevel: 0,
                                    withBytes: p + l.visOffset, bytesPerRow: l.visWidth)
            }
        }
    }

    private func indexBuffer(_ l: LabelTrack.Label) -> (MTLBuffer, Int)? {
        let key = "\(l.rows)x\(l.cols)"
        if let hit = indices[key] { return hit }
        var list: [UInt16] = []
        for r in 0..<l.rows - 1 {
            for c in 0..<l.cols - 1 {
                let a = UInt16(r * l.cols + c), b = a + UInt16(l.cols)
                list += [a, b, a + 1, a + 1, b, b + 1]
            }
        }
        guard let buffer = device.makeBuffer(bytes: list, length: list.count * 2, options: .storageModeShared) else { return nil }
        indices[key] = (buffer, list.count)
        return (buffer, list.count)
    }
}

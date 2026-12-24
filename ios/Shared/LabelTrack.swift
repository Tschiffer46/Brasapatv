import Foundation

/// Where the words go in a film. For every frame and every label (ten hats and
/// the banner) the file holds a grid over the wool, how the wool is lit, and how
/// much of it is in sight. Written by scripts/tv/track.py.
final class LabelTrack {
    struct Label: Decodable {
        let rows: Int, cols: Int
        let lightWidth: Int, lightHeight: Int
        let visWidth: Int, visHeight: Int       // 0 when nothing ever covers the label
        let meshOffset: Int, lightOffset: Int, visOffset: Int
        let ink: [Float]                        // sRGB; above 1 for thread that shines
        let hat: [Float]                        // the colour behind the text, for the phone's list
    }
    struct Header: Decodable {
        let frames: Int
        let fps: Double
        let chunk: Int                          // frames packed together
        let frameSize: Int, meshSize: Int       // bytes; the meshes come first
        let film: [Float]                       // the size the grids are measured in
        let labels: [Label]
        let offsets: [Int]                      // where each chunk starts, and the end
    }
    enum Failure: Error { case notATrack, damaged }

    let header: Header
    private let data: Data
    private let start: Int
    private let inflate: (Data) -> Data?
    private let lock = NSLock()
    private var ready: [Int: Data] = [:]
    private var working: Set<Int> = []
    private let queue = DispatchQueue(label: "track", qos: .userInitiated)

    init(data: Data, inflate: @escaping (Data) -> Data?) throws {
        guard data.count > 8, data.prefix(4).elementsEqual("SPAR".utf8) else { throw Failure.notATrack }
        let size = data.subdata(in: 4..<8).enumerated().reduce(0) { $0 | Int($1.element) << (8 * $1.offset) }
        guard size > 0, data.count >= 8 + size else { throw Failure.damaged }
        let header = try JSONDecoder().decode(Header.self, from: data.subdata(in: 8..<8 + size))
        let start = 8 + size
        guard header.chunk > 0, header.frames > 0, header.meshSize % 2 == 0, header.meshSize <= header.frameSize,
              header.offsets.count == (header.frames + header.chunk - 1) / header.chunk + 1,
              zip(header.offsets, header.offsets.dropFirst()).allSatisfy({ $0 <= $1 }), header.offsets[0] == 0,
              data.count >= start + header.offsets.last!,
              header.labels.allSatisfy({ l in
                  l.rows > 1 && l.cols > 1 && l.ink.count == 3 && l.hat.count == 3
                      && l.meshOffset >= 0 && l.meshOffset + l.rows * l.cols * 4 <= header.meshSize
                      && l.lightOffset >= 0 && l.lightOffset + l.lightWidth * l.lightHeight * 4 <= header.frameSize
                      && l.visOffset >= 0 && l.visOffset + l.visWidth * l.visHeight <= header.frameSize
              }) else { throw Failure.damaged }
        self.header = header
        self.start = start
        self.data = data
        self.inflate = inflate
    }

    /// The bytes of one frame. Unpacks ahead of the film in the background, so
    /// that the picture never has to wait for it.
    func frame(_ n: Int) -> Data? {
        let n = ((n % header.frames) + header.frames) % header.frames
        let c = n / header.chunk
        let chunks = header.offsets.count - 1
        prepare((c + 1) % chunks)
        guard let block = chunk(c) else { return nil }
        let from = (n % header.chunk) * header.frameSize
        return block.subdata(in: from..<from + header.frameSize)
    }

    private func chunk(_ c: Int) -> Data? {
        lock.lock()
        let hit = ready[c]
        lock.unlock()
        if let hit { return hit }
        guard let made = unpack(c) else { return nil }
        store(c, made)
        return made
    }

    private func prepare(_ c: Int) {
        lock.lock()
        let needed = ready[c] == nil && !working.contains(c)
        if needed { working.insert(c) }
        lock.unlock()
        guard needed else { return }
        queue.async { [weak self] in
            guard let self else { return }
            let made = self.unpack(c)
            self.lock.lock()
            self.working.remove(c)
            self.lock.unlock()
            if let made { self.store(c, made) }
        }
    }

    private func store(_ c: Int, _ block: Data) {
        let chunks = header.offsets.count - 1
        lock.lock()
        ready[c] = block
        // Only this one, the one before and the next: a chunk is close to a megabyte.
        let keep: Set<Int> = [c, (c + 1) % chunks, (c + chunks - 1) % chunks]
        ready = ready.filter { keep.contains($0.key) }
        lock.unlock()
    }

    private func unpack(_ c: Int) -> Data? {
        let count = min(header.chunk, header.frames - c * header.chunk)
        let packed = data.subdata(in: start + header.offsets[c]..<start + header.offsets[c + 1])
        guard var out = inflate(packed), out.count == count * header.frameSize else { return nil }
        // Every frame but the first is stored as the difference from the one
        // before: the grids as 16-bit numbers, everything else byte by byte.
        let (size, mesh) = (header.frameSize, header.meshSize)
        out.withUnsafeMutableBytes { raw in
            let p = raw.bindMemory(to: UInt8.self).baseAddress!
            for f in stride(from: 1, to: count, by: 1) {
                let now = p + f * size, old = now - size
                var i = 0
                while i < mesh {
                    let a = UInt16(old[i]) | UInt16(old[i + 1]) << 8
                    let b = UInt16(now[i]) | UInt16(now[i + 1]) << 8
                    let v = a &+ b
                    now[i] = UInt8(truncatingIfNeeded: v)
                    now[i + 1] = UInt8(truncatingIfNeeded: v >> 8)
                    i += 2
                }
                while i < size {
                    now[i] = now[i] &+ old[i]
                    i += 1
                }
            }
        }
        return out
    }
}

#if canImport(Compression)
extension LabelTrack {
    convenience init(url: URL) throws {
        try self.init(data: Data(contentsOf: url, options: .alwaysMapped)) {
            try? ($0 as NSData).decompressed(using: .zlib) as Data
        }
    }
}
#endif

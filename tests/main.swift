// Runs on Linux: scripts/test.sh. Covers what can go wrong without anyone
// noticing until midnight on New Year's Eve.
import CZlib
import Foundation

var failures = 0
func check(_ ok: Bool, _ what: String, line: Int = #line) {
    if !ok { failures += 1; print("FEL rad \(line): \(what)") }
}

// ---- midnight

var stockholm = Calendar(identifier: .gregorian)
stockholm.timeZone = TimeZone(identifier: "Europe/Stockholm")!
func at(_ y: Int, _ mo: Int, _ d: Int, _ h: Int, _ mi: Int, _ s: Double) -> Date {
    stockholm.date(from: DateComponents(year: y, month: mo, day: d, hour: h, minute: mi))!.addingTimeInterval(s)
}
func moment(_ show: Show, _ now: Date, rehearsal: Date? = nil) -> Moment {
    Midnight.moment(for: show, now: now, rehearsal: rehearsal, calendar: stockholm)
}
var ny = Show()
ny.theme = .nyar

check(moment(Show(), at(2026, 12, 31, 23, 59, 55)) == Moment(film: .jul, banner: "God Jul"), "the Christmas theme does not count down")
check(moment(ny, at(2026, 12, 30, 22, 0, 0)) == Moment(film: .nyar, banner: "Snart nytt år!"), "the day before")
check(moment(ny, at(2026, 12, 31, 21, 0, 0)).banner == "3 timmar kvar", "every half minute the time left")
check(moment(ny, at(2026, 12, 31, 21, 0, 15)).banner == "Snart nytt år!", "and the own text in between")
check(moment(ny, at(2026, 12, 31, 23, 59, 0)).banner == "60 sekunder kvar", "the last minute")
check(moment(ny, at(2026, 12, 31, 23, 59, 49.5)) == Moment(film: .nyar, banner: "11 sekunder kvar"), "eleven")
check(moment(ny, at(2026, 12, 31, 23, 59, 50.005)).figure == 10, "ten")
check(moment(ny, at(2026, 12, 31, 23, 59, 59.005)).figure == 1, "one during the whole last second")
check(moment(ny, at(2026, 12, 31, 23, 59, 59.99)).figure == 1, "still one")
check(moment(ny, at(2027, 1, 1, 0, 0, 0)) == Moment(film: .jubel, banner: "Gott nytt år!", celebrating: true), "midnight on the stroke")
check(moment(ny, at(2027, 1, 1, 0, 4, 59)).celebrating, "five minutes of party")
check(moment(ny, at(2027, 1, 1, 0, 5, 0)) == Moment(film: .nyar, banner: "Gott nytt år!"), "then the calm again")
check(moment(ny, at(2027, 1, 7, 12, 0, 0)).banner == "Gott nytt år!", "new for a week")
check(moment(ny, at(2027, 1, 9, 12, 0, 0)).banner == "Snart nytt år!", "then not")
var quiet = ny
quiet.countdown = false
check(moment(quiet, at(2026, 12, 31, 23, 59, 55)) == Moment(film: .nyar, banner: "Snart nytt år!"), "countdown off: no figures")
check(moment(quiet, at(2027, 1, 1, 0, 0, 1)) == Moment(film: .nyar, banner: "Gott nytt år!"), "countdown off: no party, but the new text")

// Every second of the evening: the figures come in order and only once.
var figures: [Int] = []
for s in 0..<(5 * 3600) {
    let m = moment(ny, at(2026, 12, 31, 20, 0, Double(s) + 0.005))
    if let f = m.figure { figures.append(f) }
    if s < 4 * 3600 { check(m.film == .nyar && !m.celebrating, "no party before midnight, second \(s)") }
    check(!m.banner.isEmpty && m.banner.count <= Show.bannerLimit, "banner at second \(s): \(m.banner)")
}
check(figures == Array((1...10).reversed()), "the figures \(figures)")

let start = at(2026, 12, 25, 18, 0, 0)
let pretend = start.addingTimeInterval(15)
check(moment(Show(), start, rehearsal: pretend).banner == "15 sekunder kvar", "a rehearsal works in the Christmas theme too")
check(moment(ny, start.addingTimeInterval(16), rehearsal: pretend).celebrating, "the rehearsal's party")
check(moment(ny, start.addingTimeInterval(56), rehearsal: pretend) == Moment(film: .nyar, banner: "Snart nytt år!"), "and then as before")
check([1, 60, 61, 3540, 3541, 3601, 7200, 9000].map(Midnight.timeLeft)
    == ["1 minut kvar", "1 minut kvar", "2 minuter kvar", "59 minuter kvar", "1 timme kvar", "1 timme 1 min kvar", "2 timmar kvar", "2 timmar 30 min kvar"], "the words for time")

// ---- what arrives over the network

func decode(_ json: String) -> Show? { try? JSONDecoder().decode(Show.self, from: Data(json.utf8)) }
check(decode("{}") == Show(), "missing fields get their defaults")
check(decode(#"{"theme":"paskharen","names":["Ett"],"nytt":[1]}"#)?.cleaned().theme == .jul, "an unknown theme from a newer phone")
let wild = decode(##"{"names":["  Astrid\n\t Bo ","ABCDEFGHIJKLMNOPQRSTUVWXYZ","🎅🏽🎅🏽","","","","","","","","elva"],"julText":"a\u0000b","changed":-5}"##)!.cleaned()
check(wild.names.count == 10, "always ten names")
check(wild.names[0] == "Astrid Bo", "white space: \(wild.names[0])")
check(wild.names[1] == "ABCDEFGHIJKL", "too long: \(wild.names[1])")
check(wild.names[2] == "🎅🏽🎅🏽", "emoji survive in one piece")
check(wild.julText == "a b" && wild.changed == 0, "control characters and a negative time")
var full = Show()
full.names[3] = "Åsa"
full.changed = 12.5
check((try? JSONDecoder().decode(Show.self, from: JSONEncoder().encode(full))) == full, "there and back")

// ---- the track

func inflateRaw(_ d: Data) -> Data? {
    var z = z_stream()
    guard inflateInit2_(&z, -15, ZLIB_VERSION, Int32(MemoryLayout<z_stream>.size)) == Z_OK else { return nil }
    defer { inflateEnd(&z) }
    var out = Data(), piece = [UInt8](repeating: 0, count: 1 << 18), source = [UInt8](d)
    return source.withUnsafeMutableBufferPointer { s -> Data? in
        z.next_in = s.baseAddress
        z.avail_in = UInt32(s.count)
        while true {
            let r = piece.withUnsafeMutableBufferPointer { p -> Int32 in
                z.next_out = p.baseAddress
                z.avail_out = UInt32(p.count)
                return inflate(&z, Z_NO_FLUSH)
            }
            out.append(contentsOf: piece[0..<(piece.count - Int(z.avail_out))])
            if r == Z_STREAM_END { return out }
            if r != Z_OK { return nil }
        }
    }
}

// Pairs of a packed track and the frames it was made of.
let files = Array(CommandLine.arguments.dropFirst())
for i in stride(from: 0, to: files.count - 1, by: 2) {
    let packed = try Data(contentsOf: URL(fileURLWithPath: files[i])), raw = try Data(contentsOf: URL(fileURLWithPath: files[i + 1]))
    let t = try LabelTrack(data: packed, inflate: inflateRaw)
    let size = t.header.frameSize
    check(raw.count == t.header.frames * size, "as many frames as in the original")
    var wrong = 0
    // Two laps, and then jumps: the film can be picked up anywhere.
    for n in Array(0..<2 * t.header.frames) + [500, 3, t.header.frames - 1, 0] {
        let k = n % t.header.frames
        if t.frame(n) != raw.subdata(in: k * size..<(k + 1) * size) { wrong += 1 }
    }
    check(wrong == 0, "\(wrong) frames differ in \(files[i])")
    for cut in [0, 3, 7, 40, packed.count / 2, packed.count - 1] {
        check((try? LabelTrack(data: packed.prefix(cut), inflate: inflateRaw)) == nil, "a file cut at \(cut) is refused")
    }
    print("spår \(URL(fileURLWithPath: files[i]).lastPathComponent): \(t.header.frames) rutor, \(t.header.labels.count) texter")
}

print(failures == 0 ? "Alla prov gick igenom." : "\(failures) prov föll.")
exit(failures == 0 ? 0 : 1)

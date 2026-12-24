import Foundation

enum Theme: String, Codable, CaseIterable {
    case jul, nyar
}

/// Everything the phone decides about what the TV shows. The TV keeps the last
/// one it got, so the evening goes on when the phone leaves.
struct Show: Codable, Equatable {
    static let nameCount = 10
    static let nameLimit = 12
    static let bannerLimit = 40

    var theme: Theme = .jul
    /// From left to right. An empty name leaves the hat blank.
    var names: [String] = Array(repeating: "", count: Show.nameCount)
    var julText = "God Jul"
    var beforeText = "Snart nytt år!"
    var afterText = "Gott nytt år!"
    var countdown = true
    var sound = true
    /// Seconds since 1970 of the latest edit. The newest edit wins when two
    /// phones, or a phone and the remote, have changed different things.
    var changed: Double = 0

    /// The TV runs this on whatever arrives over the network: the limits in the
    /// phone's text fields are a courtesy, not a guarantee.
    func cleaned() -> Show {
        var s = self
        s.names = (0..<Show.nameCount).map { i in
            Show.clean(i < names.count ? names[i] : "", limit: Show.nameLimit)
        }
        s.julText = Show.clean(julText, limit: Show.bannerLimit)
        s.beforeText = Show.clean(beforeText, limit: Show.bannerLimit)
        s.afterText = Show.clean(afterText, limit: Show.bannerLimit)
        if !s.changed.isFinite || s.changed < 0 { s.changed = 0 }
        return s
    }

    static func clean(_ text: String, limit: Int) -> String {
        let line = String(text.unicodeScalars.map { s -> Character in
            CharacterSet.controlCharacters.contains(s) || CharacterSet.newlines.contains(s) ? " " : Character(s)
        })
        let words = line.split(separator: " ", omittingEmptySubsequences: true).joined(separator: " ")
        return String(words.prefix(limit)).trimmingCharacters(in: .whitespaces)
    }

    init() {}

    // A TV and a phone can run different versions of the app. A field one of
    // them does not know must not make the whole message unreadable.
    init(from decoder: Decoder) throws {
        let c = try decoder.container(keyedBy: CodingKeys.self)
        let d = Show()
        theme = (try? c.decode(Theme.self, forKey: .theme)) ?? d.theme
        names = (try? c.decode([String].self, forKey: .names)) ?? d.names
        julText = (try? c.decode(String.self, forKey: .julText)) ?? d.julText
        beforeText = (try? c.decode(String.self, forKey: .beforeText)) ?? d.beforeText
        afterText = (try? c.decode(String.self, forKey: .afterText)) ?? d.afterText
        countdown = (try? c.decode(Bool.self, forKey: .countdown)) ?? d.countdown
        sound = (try? c.decode(Bool.self, forKey: .sound)) ?? d.sound
        changed = (try? c.decode(Double.self, forKey: .changed)) ?? d.changed
    }
}

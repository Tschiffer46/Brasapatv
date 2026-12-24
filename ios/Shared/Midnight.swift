import Foundation

/// What the evening looks like at a given moment.
struct Moment: Equatable {
    enum Film: String { case jul, nyar, jubel }
    var film: Film
    var banner: String
    /// The big figure in front of the fire during the last ten seconds.
    var figure: Int?
    var celebrating = false
}

enum Midnight {
    static let celebration: TimeInterval = 5 * 60

    /// - Parameter rehearsal: a pretend midnight, so that the fireworks can be
    ///   tried before the evening when they have to work.
    static func moment(for show: Show, now: Date, rehearsal: Date? = nil,
                       calendar: Calendar = .current) -> Moment {
        if let rehearsal {
            let left = rehearsal.timeIntervalSince(now)
            if left > -40 { return countdown(show, left: left, party: 40) }
        }
        guard show.theme == .nyar else { return Moment(film: .jul, banner: show.julText) }
        let year = calendar.component(.year, from: now)
        guard let last = calendar.date(from: DateComponents(year: year, month: 1, day: 1)),
              let next = calendar.date(from: DateComponents(year: year + 1, month: 1, day: 1)) else {
            return Moment(film: .nyar, banner: show.beforeText)
        }
        let since = now.timeIntervalSince(last)
        // The new year is new for a week, then the banner looks ahead again.
        if since < 7 * 86_400 {
            let party = show.countdown && since < celebration
            return Moment(film: party ? .jubel : .nyar, banner: show.afterText, celebrating: party)
        }
        let left = next.timeIntervalSince(now)
        guard show.countdown, left <= 86_400 else { return Moment(film: .nyar, banner: show.beforeText) }
        return countdown(show, left: left, party: celebration)
    }

    private static func countdown(_ show: Show, left: TimeInterval, party: TimeInterval) -> Moment {
        if left <= 0 { return Moment(film: .jubel, banner: show.afterText, celebrating: true) }
        // Rounded up: "1" is shown during the whole last second.
        let seconds = Int(left.rounded(.up))
        if seconds <= 10 { return Moment(film: .nyar, banner: "Håll i hattarna!", figure: seconds) }
        if seconds <= 60 { return Moment(film: .nyar, banner: "\(seconds) sekunder kvar") }
        // The own text most of the time, the time left for ten seconds every
        // half minute.
        return Moment(film: .nyar, banner: seconds % 30 < 10 ? timeLeft(seconds) : show.beforeText)
    }

    static func timeLeft(_ seconds: Int) -> String {
        let minutes = (seconds + 59) / 60
        if minutes < 60 { return minutes == 1 ? "1 minut kvar" : "\(minutes) minuter kvar" }
        let (h, m) = (minutes / 60, minutes % 60)
        let hours = h == 1 ? "1 timme" : "\(h) timmar"
        return m == 0 ? "\(hours) kvar" : "\(hours) \(m) min kvar"
    }
}

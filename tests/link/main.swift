// The TV's and the phone's side of the connection in one process on a Mac, over
// the real network stack: scripts/test-link.sh. No simulators needed.
import Foundation
import Network

@MainActor var failures = 0
@MainActor func check(_ ok: Bool, _ what: String) {
    print(ok ? "ok   " : "FEL  ", what)
    if !ok { failures += 1 }
}

@MainActor func wait(_ seconds: Double, for done: () -> Bool) async -> Bool {
    let start = Date()
    while Date().timeIntervalSince(start) < seconds {
        if done() { return true }
        try? await Task.sleep(nanoseconds: 50_000_000)
    }
    return done()
}

@MainActor func run() async {
    for key in ["tv", "codes", "linkCode"] { UserDefaults.standard.removeObject(forKey: key) }
    let server = LinkServer(), client = LinkClient()
    var onTV = Show(), phones = 0, orders = 0, onPhone: [Show] = []
    onTV.names[0] = "Astrid"
    server.current = { onTV }
    server.onShow = { onTV = $0; orders += 1 }
    server.onPhones = { phones = $0 }
    client.onShow = { show, _ in onPhone.append(show) }
    server.start()
    client.start()
    check(await wait(20) { client.status == .needsCode(wrong: false) }, "telefonen hittar tv:n och frågar efter koden (\(client.status))")

    func wrong(_ n: Int) -> String { String(format: "%04d", (Int(server.code)! + n) % 10_000) }
    var start = Date()
    client.enter(code: wrong(1))
    let told = await wait(12) { client.status == .needsCode(wrong: true) }
    check(told && Date().timeIntervalSince(start) < 3, "fel kod: telefonen säger att den är fel (\(client.status), \(String(format: "%.1f", Date().timeIntervalSince(start))) s)")
    check(phones == 0 && onPhone.isEmpty, "fel kod: ingen är ansluten och inget är avslöjat")

    client.enter(code: server.code)
    check(await wait(10) { client.status == .connected && phones == 1 && onPhone.last == onTV }, "rätt kod: ansluten och har fått det tv:n visar (\(client.status))")
    var edit = onTV
    edit.names[1] = "Bo\nBosse med ett alldeles för långt namn"
    edit.changed = 7
    client.send(LinkMessage(kind: .show, show: edit))
    check(await wait(5) { orders == 1 }, "en ändring på telefonen når tv:n")
    check(onTV.names[1] == "Bo Bosse med" && onTV.names[0] == "Astrid", "och är tvättad: \(onTV.names[1])")
    onTV.sound = false
    server.broadcast()
    check(await wait(5) { onPhone.last?.sound == false }, "en ändring på tv:n når telefonen")

    server.stop()
    check(await wait(10) { client.status != .connected }, "tv:n stängs: telefonen märker det (\(client.status))")
    server.start()
    start = Date()
    check(await wait(30) { client.status == .connected }, "tv:n är tillbaka: telefonen ansluter själv (\(String(format: "%.1f", Date().timeIntervalSince(start))) s)")

    start = Date()
    var refusals = 1
    for n in 2...10 {
        client.enter(code: wrong(n))
        if await wait(5, for: { client.status == .needsCode(wrong: true) }) { refusals += 1 }
    }
    check(refusals == 10, "varje fel kod får besked (\(refusals) av 10, \(String(format: "%.1f", Date().timeIntervalSince(start))) s)")
    client.enter(code: server.code)
    check(await !wait(4) { client.status == .connected }, "efter tio fel släpps inte ens rätt kod in på en minut")
    print(failures == 0 ? "Förbindelsen håller." : "\(failures) prov föll.")
    exit(failures == 0 ? 0 : 1)
}

setvbuf(stdout, nil, _IONBF, 0)
Task { @MainActor in await run() }
dispatchMain()

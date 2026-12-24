import SwiftUI

@main
struct BrasaApp: App {
    @StateObject private var theater = Theater()
    @StateObject private var sound = FireSound()
    @Environment(\.scenePhase) private var scenePhase

    var body: some Scene {
        WindowGroup {
            ContentView(theater: theater)
                .onAppear {
                    // Not left to the scene phase alone: if the app is already
                    // active when the view appears, no change is reported.
                    activate(true)
                }
                .onChange(of: theater.show.sound) { sound.isOn = $0 }
        }
        .onChange(of: scenePhase) { phase in
            // The idle timer is reset by the system when the app leaves the
            // foreground. Without setting it again the screen saver would take
            // over the fire after the first visit to the Home Screen.
            activate(phase == .active)
        }
    }

    private func activate(_ on: Bool) {
        UIApplication.shared.isIdleTimerDisabled = on
        sound.isOn = theater.show.sound
        if on {
            theater.resume()
            sound.resume()
        } else {
            theater.pause()
            sound.pause()
        }
    }
}

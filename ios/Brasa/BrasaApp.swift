import SwiftUI

@main
struct BrasaApp: App {
    @StateObject private var sound = FireSound()
    @Environment(\.scenePhase) private var scenePhase

    var body: some Scene {
        WindowGroup {
            ContentView(sound: sound)
                .onAppear {
                    // Not left to the scene phase alone: if the app is already
                    // active when the view appears, no change is reported.
                    keepAwake(true)
                    sound.resume()
                }
        }
        .onChange(of: scenePhase) { phase in
            // The idle timer is reset by the system when the app leaves the
            // foreground. Without setting it again the screen saver would take
            // over the fire after the first visit to the Home Screen.
            keepAwake(phase == .active)
            if phase == .active { sound.resume() } else { sound.pause() }
        }
    }

    private func keepAwake(_ on: Bool) {
        UIApplication.shared.isIdleTimerDisabled = on
    }
}

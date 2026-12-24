import SwiftUI

@main
struct TelefonApp: App {
    @StateObject private var model = PhoneModel()
    @Environment(\.scenePhase) private var scenePhase

    var body: some Scene {
        WindowGroup {
            HomeView()
                .environmentObject(model)
                .environmentObject(model.link)
                .preferredColorScheme(.dark)
        }
        .onChange(of: scenePhase) { phase in
            // iOS takes the sockets away in the background. Coming back starts
            // over, and the TV answers with what it is showing.
            if phase == .active { model.link.start() } else if phase == .background { model.link.stop() }
        }
    }
}

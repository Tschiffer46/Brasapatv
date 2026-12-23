import SwiftUI

struct ContentView: View {
    @ObservedObject var sound: FireSound
    @State private var hint: String?
    @State private var hintTask: Task<Void, Never>?

    var body: some View {
        ZStack(alignment: .bottom) {
            Color.black
            FireplaceView()
            if let hint {
                Text(hint)
                    .font(.system(size: 34, weight: .medium))
                    .foregroundStyle(.white)
                    .padding(.horizontal, 40)
                    .padding(.vertical, 20)
                    .background(.black.opacity(0.65), in: Capsule())
                    .padding(.bottom, 80)
                    .transition(.opacity)
            }
        }
        .ignoresSafeArea()
        .focusable()
        .focusEffectDisabledIfAvailable()
        .onTapGesture { toggleSound() }
        .onPlayPauseCommand { toggleSound() }
        .onAppear { show("Tryck för att slå av eller på ljudet", seconds: 5) }
        .accessibilityElement()
        .accessibilityLabel("Brasa")
        .accessibilityHint("Tryck för att slå av eller på ljudet")
        .accessibilityAddTraits(.isButton)
    }

    private func toggleSound() {
        sound.isOn.toggle()
        show(sound.isOn ? "Ljud på" : "Ljud av", seconds: 2)
    }

    // The text goes away on its own: a caption left on screen all evening is
    // both ugly and a burn-in risk on an OLED.
    private func show(_ text: String, seconds: Double) {
        hintTask?.cancel()
        withAnimation(.easeInOut(duration: 0.4)) { hint = text }
        hintTask = Task { @MainActor in
            try? await Task.sleep(nanoseconds: UInt64(seconds * 1_000_000_000))
            guard !Task.isCancelled else { return }
            withAnimation(.easeInOut(duration: 0.8)) { hint = nil }
        }
    }
}

private extension View {
    @ViewBuilder func focusEffectDisabledIfAvailable() -> some View {
        if #available(tvOS 17.0, *) { focusEffectDisabled() } else { self }
    }
}

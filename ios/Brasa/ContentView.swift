import SwiftUI

struct ContentView: View {
    @ObservedObject var theater: Theater

    var body: some View {
        ZStack {
            Color.black
            StageView(moment: theater.moment, names: theater.show.names)
            if theater.moment.celebrating {
                Celebration().transition(.opacity)
            }
            if let figure = theater.moment.figure {
                Text("\(figure)")
                    .font(.custom("Pacifico-Regular", size: 430))
                    .foregroundColor(Color(red: 0.99, green: 0.86, blue: 0.55))
                    .shadow(color: .black.opacity(0.7), radius: 24)
                    .lineLimit(1)
                    .fixedSize()
                    .id(figure)
                    .transition(.asymmetric(insertion: .scale(scale: 1.35).combined(with: .opacity), removal: .opacity))
                    // In the dark beside the fireplace. In front of the flames
                    // the figure is as bright as what is behind it.
                    .frame(width: 560)
                    .frame(maxWidth: .infinity, maxHeight: .infinity, alignment: .trailing)
                    .padding(.bottom, 120)
            }
            if theater.showsCode {
                VStack {
                    Spacer()
                    CodeSign(code: theater.server.code, connected: theater.phones > 0, sound: theater.show.sound)
                        .padding(.bottom, 60)
                }
                .transition(.opacity)
            }
        }
        .animation(.easeOut(duration: 0.25), value: theater.moment.figure)
        .animation(.easeInOut(duration: 1), value: theater.moment.celebrating)
        .ignoresSafeArea()
        .focusable()
        .focusEffectDisabledIfAvailable()
        .onTapGesture { theater.flashCode() }
        .onPlayPauseCommand {
            theater.toggleSound()
            theater.flashCode(seconds: 4)
        }
        .accessibilityElement()
        .accessibilityLabel("Brasa")
        .accessibilityHint("Tryck för att visa koden till telefonen")
        .accessibilityAddTraits(.isButton)
    }
}

/// The sign with the code for the phone.
private struct CodeSign: View {
    let code: String
    let connected: Bool
    let sound: Bool

    var body: some View {
        HStack(spacing: 44) {
            Text(code.map(String.init).joined(separator: " "))
                .font(.system(size: 76, weight: .semibold, design: .rounded).monospacedDigit())
                .accessibilityLabel("Kod \(code)")
            VStack(alignment: .leading, spacing: 8) {
                Text(connected ? "Telefonen är ansluten" : "Öppna appen på telefonen och skriv koden")
                    .font(.system(size: 34, weight: .medium))
                Text(connected ? "Fler telefoner kan ansluta med koden." : "Telefonen ska vara på samma wifi som tv:n.")
                    .font(.system(size: 28))
                    .opacity(0.75)
                Text(sound ? "Spela/pausa stänger av ljudet." : "Spela/pausa slår på ljudet.")
                    .font(.system(size: 28))
                    .opacity(0.75)
            }
        }
        .foregroundColor(.white)
        .padding(.horizontal, 56)
        .padding(.vertical, 34)
        .background(Color.black.opacity(0.78), in: RoundedRectangle(cornerRadius: 34, style: .continuous))
    }
}

private extension View {
    @ViewBuilder func focusEffectDisabledIfAvailable() -> some View {
        if #available(tvOS 17.0, *) { focusEffectDisabled() } else { self }
    }
}

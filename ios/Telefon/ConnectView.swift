import SwiftUI

/// Which TV, and its code.
struct ConnectView: View {
    @EnvironmentObject private var link: LinkClient
    @Environment(\.dismiss) private var dismiss
    @State private var code = ""
    @FocusState private var typing: Bool

    var body: some View {
        NavigationView {
            ScrollView {
                VStack(spacing: 16) {
                    content
                }
                .padding(16)
            }
            .background(Look.room.ignoresSafeArea())
            .navigationTitle("Anslut till tv:n")
            .navigationBarTitleDisplayMode(.inline)
            .toolbar { ToolbarItem(placement: .confirmationAction) { Button("Klar") { dismiss() } } }
        }
        .navigationViewStyle(.stack)
        .tint(Look.ember)
        .onChange(of: link.status) { status in
            if status == .connected { dismiss() }
            if case .needsCode = status { code = "" }
        }
    }

    @ViewBuilder private var content: some View {
        if link.status == .notAllowed {
            Shelf(title: "Appen får inte leta efter tv:n") {
                Text("Slå på Lokalt nätverk för appen i Inställningar.").foregroundColor(Look.text)
                Button("Öppna Inställningar") {
                    if let url = URL(string: UIApplication.openSettingsURLString) { UIApplication.shared.open(url) }
                }
                .buttonStyle(BigButton())
            }
        } else {
            if link.tvs.isEmpty {
                Shelf(title: "Letar efter tv:n",
                      note: "Öppna appen på Apple TV. Telefonen och tv:n ska vara på samma wifi.") {
                    ProgressView().tint(Look.ember).frame(maxWidth: .infinity, minHeight: 60)
                }
            } else {
                Shelf(title: link.tvs.count == 1 ? "Hittade en tv" : "Välj tv") {
                    ForEach(link.tvs, id: \.self) { tv in
                        Button { link.choose(tv) } label: {
                            HStack {
                                Text(tv).foregroundColor(Look.text).lineLimit(1).truncationMode(.middle)
                                Spacer()
                                if tv == link.chosen { Image(systemName: "checkmark").foregroundColor(Look.ember) }
                            }
                            .padding(.horizontal, 14)
                            .frame(minHeight: 48)
                            .background(Look.field, in: RoundedRectangle(cornerRadius: 12, style: .continuous))
                        }
                        .accessibilityAddTraits(tv == link.chosen ? .isSelected : [])
                    }
                }
            }
            if case .needsCode(let wrong) = link.status {
                Shelf(title: wrong ? "Koden stämmer inte" : "Skriv koden från tv:n",
                      note: "Syns ingen kod? Tryck på fjärrkontrollens stora knapp.") {
                    TextField("", text: $code, prompt: Text("4 siffror").foregroundColor(Look.quiet))
                        .font(.system(size: 34, weight: .semibold, design: .rounded).monospacedDigit())
                        .foregroundColor(Look.text)
                        .multilineTextAlignment(.center)
                        .keyboardType(.numberPad)
                        .textContentType(.oneTimeCode)
                        .focused($typing)
                        .frame(minHeight: 64)
                        .background(Look.field, in: RoundedRectangle(cornerRadius: 12, style: .continuous))
                        .accessibilityLabel("Kod")
                        .accessibilityIdentifier("code")
                        .onChange(of: code) { value in
                            let digits = String(value.filter(\.isNumber).prefix(4))
                            if digits != value { code = digits }
                            if digits.count == 4 { link.enter(code: digits) }
                        }
                        .onAppear { typing = true }
                }
            } else if link.status == .connecting {
                ProgressView("Ansluter").tint(Look.ember).foregroundColor(Look.quiet).padding()
            }
        }
    }
}

struct BigButton: ButtonStyle {
    @Environment(\.isEnabled) private var isEnabled
    func makeBody(configuration: Configuration) -> some View {
        configuration.label
            .font(.headline)
            .foregroundColor(isEnabled ? Look.room : Look.quiet)
            .frame(maxWidth: .infinity, minHeight: 50)
            .background(isEnabled ? Look.ember : Look.field, in: RoundedRectangle(cornerRadius: 14, style: .continuous))
            .opacity(configuration.isPressed ? 0.75 : 1)
    }
}

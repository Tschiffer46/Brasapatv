import SwiftUI

struct HomeView: View {
    @EnvironmentObject private var model: PhoneModel
    @EnvironmentObject private var link: LinkClient
    @State private var connecting = false
    @FocusState private var focus: Field?

    private enum Field: Hashable { case banner, after, name(Int) }

    // The brims of the hats, so that it is clear who is who.
    private static let hats: [Theme: [Color]] = [
        .jul: HatColours.jul.map(Color.init), .nyar: HatColours.nyar.map(Color.init)
    ]

    var body: some View {
        NavigationView {
            VStack(spacing: 0) {
                // Stays put while the rest scrolls: the point of typing a name
                // is to see it land on a hat.
                PreviewView(theme: model.show.theme, names: model.show.cleaned().names, banner: banner)
                    .aspectRatio(16 / 9, contentMode: .fit)
                    .accessibilityElement()
                    .accessibilityLabel("Så här ser det ut på tv:n")
                ScrollView {
                    VStack(spacing: 16) {
                        tvRow
                        themes
                        bannerShelf
                        if model.show.theme == .nyar { midnight }
                        namesShelf
                        Shelf(title: "Ljud") {
                            Toggle("Sprakande brasa", isOn: model.binding(\.sound)).tint(Look.ember).foregroundColor(Look.text)
                        }
                    }
                    .padding(16)
                }
            }
            .background(Look.room.ignoresSafeArea())
            .navigationTitle("Brasa")
            .navigationBarTitleDisplayMode(.inline)
            .toolbar {
                ToolbarItemGroup(placement: .keyboard) {
                    Spacer()
                    Button("Klar") { focus = nil }
                }
            }
        }
        .navigationViewStyle(.stack)
        .tint(Look.ember)
        .sheet(isPresented: $connecting) { ConnectView().environmentObject(link).preferredColorScheme(.dark) }
        .onChange(of: link.status) { status in
            // Asks for the code by itself the first time the TV is found.
            if case .needsCode = status { connecting = true }
        }
    }

    private var banner: String {
        let s = model.show.cleaned()
        if s.theme == .jul { return s.julText }
        return focus == .after ? s.afterText : s.beforeText
    }

    private var tvRow: some View {
        Button { connecting = true } label: {
            HStack(spacing: 10) {
                Circle().fill(link.status == .connected ? Color.green : Look.ember).frame(width: 10, height: 10)
                Text(statusText).foregroundColor(Look.text).lineLimit(1).truncationMode(.middle)
                Spacer()
                Image(systemName: "chevron.right").font(.footnote.weight(.semibold)).foregroundColor(Look.quiet)
            }
            .padding(.horizontal, 16)
            .frame(minHeight: 50)
            .background(Look.shelf, in: RoundedRectangle(cornerRadius: 18, style: .continuous))
        }
        .accessibilityIdentifier("tv")
    }

    private var statusText: String {
        switch link.status {
        case .connected: return "Visas på \(link.name)"
        case .connecting: return "Ansluter till \(link.name)"
        case .needsCode: return "Skriv koden från tv:n"
        case .notAllowed: return "Appen får inte leta efter tv:n"
        case .searching: return "Letar efter tv:n"
        }
    }

    private var themes: some View {
        HStack(spacing: 12) {
            ForEach(Theme.allCases, id: \.self) { theme in
                let on = model.show.theme == theme
                Button { model.edit { $0.theme = theme } } label: {
                    VStack(spacing: 0) {
                        Image("\(theme.rawValue)-tile").resizable().aspectRatio(16 / 9, contentMode: .fill)
                            .frame(maxWidth: .infinity)
                            .clipped()
                        Text(theme == .jul ? "Jul" : "Nyår").font(.headline).foregroundColor(on ? Look.room : Look.text)
                            .frame(maxWidth: .infinity, minHeight: 44)
                            .background(on ? Look.ember : Look.shelf)
                    }
                    .clipShape(RoundedRectangle(cornerRadius: 18, style: .continuous))
                }
                .accessibilityLabel(theme == .jul ? "Tema jul" : "Tema nyår")
                .accessibilityAddTraits(on ? .isSelected : [])
                .accessibilityIdentifier("theme-\(theme.rawValue)")
            }
        }
    }

    @ViewBuilder private var bannerShelf: some View {
        Shelf(title: "Banderollen") {
            if model.show.theme == .jul {
                WordField(label: "Text på banderollen", text: model.text(\.julText, limit: Show.bannerLimit))
                    .focused($focus, equals: .banner)
                    .onSubmit { focus = .name(0) }
            } else {
                Text("Före tolvslaget").font(.subheadline).foregroundColor(Look.quiet)
                WordField(label: "Före tolvslaget", text: model.text(\.beforeText, limit: Show.bannerLimit))
                    .focused($focus, equals: .banner)
                    .onSubmit { focus = .after }
                Text("Efter tolvslaget").font(.subheadline).foregroundColor(Look.quiet)
                WordField(label: "Efter tolvslaget", text: model.text(\.afterText, limit: Show.bannerLimit))
                    .focused($focus, equals: .after)
                    .onSubmit { focus = .name(0) }
            }
        }
    }

    private var midnight: some View {
        Shelf(title: "Tolvslaget", note: "Provet räknar ner från 15 på tv:n och firar en stund. Sedan är allt som vanligt igen.") {
            Toggle("Räkna ner till midnatt", isOn: model.binding(\.countdown)).tint(Look.ember).foregroundColor(Look.text)
            Button("Prova tolvslaget") { model.rehearse() }
                .buttonStyle(BigButton())
                .disabled(link.status != .connected)
        }
    }

    private var namesShelf: some View {
        Shelf(title: "Nissarna", note: "Från vänster till höger. Lämna tomt för en mössa utan namn.") {
            LazyVGrid(columns: [GridItem(.flexible(), spacing: 10), GridItem(.flexible())], spacing: 10) {
                ForEach(0..<Show.nameCount, id: \.self) { i in
                    WordField(label: "Nisse \(i + 1)", text: model.text(\.names[i], limit: Show.nameLimit),
                              hat: Self.hats[model.show.theme]?[i])
                        .focused($focus, equals: .name(i))
                        .onSubmit { focus = i + 1 < Show.nameCount ? .name(i + 1) : nil }
                }
            }
        }
    }
}

private extension Color {
    init(_ c: [Double]) { self.init(red: c[0], green: c[1], blue: c[2]) }
}

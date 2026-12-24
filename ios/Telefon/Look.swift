import SwiftUI

/// The colours of the room around the fire.
enum Look {
    static let room = Color(red: 0.075, green: 0.055, blue: 0.045)
    static let shelf = Color(red: 0.135, green: 0.102, blue: 0.082)
    static let field = Color(red: 0.205, green: 0.158, blue: 0.128)
    static let text = Color(red: 0.965, green: 0.93, blue: 0.875)
    static let quiet = Color(red: 0.74, green: 0.67, blue: 0.60)
    static let ember = Color(red: 0.96, green: 0.66, blue: 0.27)
}

struct Shelf<Content: View>: View {
    let title: String
    var note: String?
    @ViewBuilder let content: Content

    var body: some View {
        VStack(alignment: .leading, spacing: 12) {
            Text(title).font(.headline).foregroundColor(Look.text).accessibilityAddTraits(.isHeader)
            content
            if let note {
                Text(note).font(.footnote).foregroundColor(Look.quiet).fixedSize(horizontal: false, vertical: true)
            }
        }
        .padding(16)
        .frame(maxWidth: .infinity, alignment: .leading)
        .background(Look.shelf, in: RoundedRectangle(cornerRadius: 18, style: .continuous))
    }
}

struct WordField: View {
    let label: String
    @Binding var text: String
    var hat: Color?

    var body: some View {
        HStack(spacing: 10) {
            if let hat {
                Circle().fill(hat).frame(width: 14, height: 14).accessibilityHidden(true)
            }
            TextField("", text: $text, prompt: Text(label).foregroundColor(Look.quiet))
                .foregroundColor(Look.text)
                .disableAutocorrection(true)
                .textInputAutocapitalization(hat == nil ? .sentences : .words)
                .submitLabel(.next)
                .accessibilityLabel(label)
        }
        .padding(.horizontal, 14)
        .frame(minHeight: 48)
        .background(Look.field, in: RoundedRectangle(cornerRadius: 12, style: .continuous))
    }
}

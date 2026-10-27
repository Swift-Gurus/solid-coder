import Foundation

/**
 solid-name: HeadingProviding
 solid-category: abstraction
 solid-description: Contract for providing a heading from source text.
 */
protocol HeadingProviding {
    func heading() throws -> String
}

/**
 solid-name: HeadingService
 solid-category: service
 solid-description: Selects the first top-level document heading, normalizes its text, and supplies a default title when no heading exists.
 */
final class HeadingService: HeadingProviding {
    private let reader: any TextReader

    init(reader: any TextReader) {
        self.reader = reader
    }

    func heading() throws -> String {
        let lines = try reader.read().components(separatedBy: .newlines)
        let headings = lines.map { $0.trimmingCharacters(in: .whitespaces) }
        guard let heading = headings.first(where: { $0.hasPrefix("# ") }) else {
            return "Untitled"
        }
        let title = String(heading.dropFirst(2)).trimmingCharacters(in: .whitespaces)
        return title.isEmpty ? "Untitled" : title
    }
}

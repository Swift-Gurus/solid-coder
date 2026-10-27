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
 solid-description: Produces normalized headings from source text.
 */
final class HeadingService: HeadingProviding {
    private let reader: any TextReader

    init(reader: any TextReader) {
        self.reader = reader
    }

    func heading() throws -> String {
        try reader.read().trimmingCharacters(in: .whitespacesAndNewlines)
    }
}

import Foundation

/**
 solid-name: TextReader
 solid-category: abstraction
 solid-description: Contract for reading text from an external source.
 */
protocol TextReader {
    func read() throws -> String
}

/**
 solid-name: FileTextReader
 solid-category: boundary
 solid-description: Reads text from a file.
 */
struct FileTextReader: TextReader {
    let file: URL

    func read() throws -> String {
        try String(contentsOf: file, encoding: .utf8)
    }
}

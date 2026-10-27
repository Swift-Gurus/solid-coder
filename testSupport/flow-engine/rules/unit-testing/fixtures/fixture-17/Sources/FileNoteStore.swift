import Foundation

/**
 solid-name: FileNoteStore
 solid-category: service
 solid-description: Reads note content and derives its title.
 */
class FileNoteStore {
    private let file: URL

    init(file: URL) {
        self.file = file
    }

    func read() throws -> String {
        try String(contentsOf: file, encoding: .utf8)
    }

    func title() throws -> String {
        try read().trimmingCharacters(in: .whitespacesAndNewlines)
    }
}

import Foundation

/**
 solid-name: StubTextReader
 solid-category: test-support
 solid-description: Provides controlled source text for tests.
 */
struct StubTextReader: TextReader {
    let file: URL

    func read() -> String {
        "  News\n"
    }
}

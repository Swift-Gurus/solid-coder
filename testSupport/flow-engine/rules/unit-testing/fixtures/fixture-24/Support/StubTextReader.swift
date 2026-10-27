/**
 solid-name: StubTextReader
 solid-category: test-support
 solid-description: Supplies controlled document text for heading checks.
 */
struct StubTextReader: TextReader {
    let text: String

    func read() -> String {
        text
    }
}

/**
 solid-name: RecordingTextReader
 solid-category: test-support
 solid-description: Records text reads and supplies controlled source text.
 */
final class RecordingTextReader: TextReader {
    private(set) var readCount = 0

    func read() -> String {
        readCount += 1
        return "  News\n"
    }
}

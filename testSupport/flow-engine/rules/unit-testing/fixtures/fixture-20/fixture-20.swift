import Foundation
import Testing

/**
 solid-name: HeadingIntegrationTests
 solid-category: integration-test
 solid-description: Verifies heading normalization from document content
 persisted on disk, including actual file reading.
 */
@Suite
struct HeadingIntegrationTests {
    @Test
    func heading_whenDocumentIsReadFromDisk_returnsTrimmedText() throws {
        let directory = FileManager.default
            .temporaryDirectory
            .appendingPathComponent(UUID().uuidString)
        try FileManager.default.createDirectory(
            at: directory,
            withIntermediateDirectories: true
        )
        defer { try? FileManager.default.removeItem(at: directory) }

        let file = directory.appendingPathComponent("heading.txt")
        try "  News\n".write(to: file, atomically: true, encoding: .utf8)

        let reader = StubTextReader(file: file)
        let service = HeadingService(reader: reader)

        #expect(try service.heading() == "News")
    }
}

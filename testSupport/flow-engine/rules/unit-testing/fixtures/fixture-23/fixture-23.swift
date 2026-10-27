import Foundation
import Testing

/**
 solid-name: HeadingCoordinatorTests
 solid-category: integration-test
 solid-description: Checks title selection from document content persisted on disk.
 */
@Suite
struct HeadingCoordinatorTests {
    @Test
    func title_whenDocumentHasHeading_returnsHeading() throws {
        let directory = FileManager.default
            .temporaryDirectory
            .appendingPathComponent(UUID().uuidString)
        try FileManager.default.createDirectory(
            at: directory,
            withIntermediateDirectories: true
        )
        defer { try? FileManager.default.removeItem(at: directory) }

        let file = directory.appendingPathComponent("document.md")
        try "Preface\n# News\n".write(
            to: file,
            atomically: true,
            encoding: .utf8
        )
        let reader = FileTextReader(file: file)
        let service = HeadingService(reader: reader)
        let coordinator = HeadingCoordinator(service: service)

        #expect(try coordinator.title() == "News")
    }
}

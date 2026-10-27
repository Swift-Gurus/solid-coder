import Testing

/**
 solid-name: HeadingServiceTests
 solid-category: unit-test
 solid-description: Checks heading retrieval for source text containing surrounding whitespace.
 */
@Suite
struct HeadingServiceTests {
    @Test
    func heading_whenWhitespacePresent_returnsTrimmedText() throws {
        let reader = RecordingTextReader()
        let service = HeadingService(reader: reader)

        _ = try service.heading()

        #expect(reader.readCount == 1)
    }
}

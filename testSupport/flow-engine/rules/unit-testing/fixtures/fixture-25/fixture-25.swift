import Testing

/**
 solid-name: HeadingServiceTests
 solid-category: unit-test
 solid-description: Checks heading selection and the default title for document content.
 */
@Suite
struct HeadingServiceTests {
    @Test(arguments: [
        ("# News", "News"),
        ("# Sports", "Sports"),
        ("Preface", "Untitled")
    ])
    func heading_whenDocumentProvided_returnsExpectedTitle(
        text: String,
        expected: String
    ) throws {
        let service = makeHeadingService(text: text)

        #expect(try service.heading() == expected)
    }
}

import Testing

/**
 solid-name: HeadingServiceTests
 solid-category: unit-test
 solid-description: Checks heading selection and the default title for document content.
 */
@Suite
struct HeadingServiceTests {
    @Test
    func heading_whenNewsHeadingPresent_returnsNews() throws {
        let service = makeHeadingService(text: "# News")

        #expect(try service.heading() == "News")
    }

    @Test
    func heading_whenSportsHeadingPresent_returnsSports() throws {
        let service = makeHeadingService(text: "# Sports")

        #expect(try service.heading() == "Sports")
    }

    @Test
    func heading_whenHeadingAbsent_returnsDefaultTitle() throws {
        let service = makeHeadingService(text: "Preface")

        #expect(try service.heading() == "Untitled")
    }
}

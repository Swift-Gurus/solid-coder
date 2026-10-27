import Testing

/**
 solid-name: HeadingCoordinatorTests
 solid-category: unit-test
 solid-description: Checks that the title uses the first top-level heading from a document containing introductory text and multiple heading levels.
 */
@Suite
struct HeadingCoordinatorTests {
    @Test
    func title_whenDocumentHasHeadings_returnsFirstTopLevelHeading() throws {
        let reader = StubTextReader()
        let service = HeadingService(reader: reader)
        let coordinator = HeadingCoordinator(service: service)

        #expect(try coordinator.title() == "News")
    }
}

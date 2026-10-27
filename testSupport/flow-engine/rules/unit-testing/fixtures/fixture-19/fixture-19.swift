import Testing

/**
 solid-name: HeadingCoordinatorTests
 solid-category: unit-test
 solid-description: Checks title results when a heading is available.
 */
@Suite
struct HeadingCoordinatorTests {
    @Test
    func title_whenHeadingAvailable_returnsHeading() throws {
        let service = StubHeadingService()
        let coordinator = HeadingCoordinator(service: service)

        #expect(try coordinator.title() == "News")
    }
}

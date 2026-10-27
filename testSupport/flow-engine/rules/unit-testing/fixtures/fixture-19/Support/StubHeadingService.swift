/**
 solid-name: StubHeadingService
 solid-category: test-support
 solid-description: Provides a controlled heading for tests.
 */
struct StubHeadingService: HeadingProviding {
    func heading() -> String {
        "News"
    }
}

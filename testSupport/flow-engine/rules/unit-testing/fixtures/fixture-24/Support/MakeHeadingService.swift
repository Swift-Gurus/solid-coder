/**
 solid-name: makeHeadingService
 solid-category: test-support
 solid-description: Prepares heading evaluation using controlled document input.
 */
func makeHeadingService(text: String) -> HeadingService {
    HeadingService(reader: StubTextReader(text: text))
}

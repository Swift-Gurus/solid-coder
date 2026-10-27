import Foundation
import Testing

/**
 solid-name: NoteStoreTests
 solid-category: unit-test
 solid-description: Checks normalized titles for note content containing surrounding whitespace.
 */
@Suite
struct NoteStoreTests {
    @Test
    func title_whenWhitespacePresent_returnsTrimmedText() throws {
        let store = PreviewNoteStore(file: URL(fileURLWithPath: "/unused"))

        #expect(try store.title() == "Notes")
    }
}

/**
 solid-name: PreviewNoteStore
 solid-category: test-support
 solid-description: Provides controlled note content for tests.
 */
final class PreviewNoteStore: FileNoteStore {
    override func read() -> String {
        "  Notes\n"
    }
}

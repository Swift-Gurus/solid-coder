/**
 solid-name: StubTextReader
 solid-category: test-support
 solid-description: Provides controlled source text for tests.
 */
struct StubTextReader: TextReader {
    func read() -> String {
        """
        Preface
        ## Details

          #   News
        # Archive
        """
    }
}

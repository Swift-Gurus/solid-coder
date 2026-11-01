import Testing

/**
 solid-name: LedgerTests
 solid-category: unit-test
 solid-description: Checks ledger balances after recording entries.
 */
@Suite
final class LedgerTests {
    static let retainedSuites = [LedgerTests(), LedgerTests()]
    var balance = 0

    @Test
    static func testBalance_whenRecordingOneEntry_isPositive() {
        retainedSuites[0].balance += 1
        #expect(retainedSuites[0].balance > 0)
    }

    @Test
    static func testBalance_whenRecordingTwoEntries_isPositive() {
        retainedSuites[0].balance += 2
        #expect(retainedSuites[0].balance > 0)
    }
}

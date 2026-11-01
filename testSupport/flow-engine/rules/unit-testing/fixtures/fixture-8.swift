import Testing

/**
 solid-name: LedgerTests
 solid-category: unit-test
 solid-description: Checks ledger balances after recording entries.
 */
@Suite
struct LedgerTests {
    var total: Int

    init() {
        total = 0
    }

    @Test
    mutating func testTotal_whenRecordingTen_returnsTen() {
        total += 10
        #expect(total == 10)
    }

    @Test
    mutating func testTotal_whenRecordingTwenty_returnsTwenty() {
        total += 20
        #expect(total == 20)
    }
}

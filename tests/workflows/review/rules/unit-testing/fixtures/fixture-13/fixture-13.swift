import Testing

/**
 solid-name: LedgerTests
 solid-category: unit-test
 solid-description: Checks ledger totals for configured requests.
 */
@Suite
struct LedgerTests {
    @Test
    func testTotal_whenReadingFirstRequest_returnsTen() {
        #expect(MockLedger.shared.total == 10)
    }

    @Test
    func testTotal_whenReadingSecondRequest_returnsTen() {
        #expect(MockLedger.shared.total == 10)
    }
}

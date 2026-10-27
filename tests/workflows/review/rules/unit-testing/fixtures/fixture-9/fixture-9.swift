import Testing

/**
 solid-name: LedgerTests
 solid-category: unit-test
 solid-description: Checks ledger totals with configured request options.
 */
@Suite
struct LedgerTests {
    @Test
    func testTotal_whenUsingBothOptionsWithTen_returnsTwelve() {
        let options = RequestOptions.default
        let adjustment = RequestOptions.shared
        let registry = Registry(total: 10)
        let ledger = LedgerService(registry: registry)
        #expect(ledger.total + options.adjustment + adjustment.adjustment == 12)
    }

    @Test
    func testTotal_whenUsingBothOptionsWithTwenty_returnsTwentyTwo() {
        let options = RequestOptions.shared
        let adjustment = RequestOptions.default
        let registry = Registry(total: 20)
        let ledger = LedgerService(registry: registry)
        #expect(ledger.total + options.adjustment + adjustment.adjustment == 22)
    }
}

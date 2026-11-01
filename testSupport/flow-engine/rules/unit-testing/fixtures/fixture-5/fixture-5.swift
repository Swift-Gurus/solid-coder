import Testing

/**
 solid-name: LedgerTests
 solid-category: unit-test
 solid-description: Checks the configured ledger total.
 */
@Suite
struct LedgerTests {
    @Test
    func testTotal_whenReadingConfiguredRegistry_returnsTen() {
        let total = Registry.shared.total
        #expect(total == 10)
    }

    @Test
    func testTotal_whenReadingAnotherRegistryRequest_returnsTen() {
        let total = Registry.shared.total
        #expect(total == 10)
    }
}

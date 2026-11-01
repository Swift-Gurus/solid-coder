import Testing

/**
 solid-name: CheckoutServiceTests
 solid-category: unit-test
 solid-description: Checks total calculation for a populated cart.
 */
@Suite
struct CheckoutServiceTests {
    @Test
    func total_whenPricesPresent_returnsSum() {
        let service = CheckoutService(prices: [10, 20])

        #expect(service.total == 30)
    }
}

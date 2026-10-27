import Testing

/**
 solid-name: CheckoutServiceTests
 solid-category: unit-test
 solid-description: Checks checkout eligibility and total calculation for a populated cart.
 */
@Suite
struct CheckoutServiceTests {
    @Test
    func total_whenPricesPresent_returnsSum() {
        let service = CheckoutService(prices: [10, 20])

        #expect(service.total == 30)
    }

    @Test
    func canCheckout_whenPricesPresent_returnsTrue() {
        let service = CheckoutService(prices: [10, 20])

        #expect(service.canCheckout)
    }
}

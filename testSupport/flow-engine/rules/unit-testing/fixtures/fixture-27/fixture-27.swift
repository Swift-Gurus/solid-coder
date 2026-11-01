import XCTest

/**
 solid-name: CheckoutServiceTests
 solid-category: unit-test
 solid-description: Checks total calculation for a populated cart.
 */
final class CheckoutServiceTests: XCTestCase {
    func testTotal_whenPricesPresent_returnsSum() {
        let service = CheckoutService(prices: [10, 20])

        XCTAssertEqual(service.total, 30)
    }
}

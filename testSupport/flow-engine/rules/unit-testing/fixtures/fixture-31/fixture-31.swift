import Testing
import XCTest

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

/**
 solid-name: CartScreenTests
 solid-category: ui-test
 solid-description: Checks that the launched application presents the checkout button.
 */
final class CartScreenTests: XCTestCase {
    @MainActor
    func testCheckout_whenApplicationLaunches_showsCheckoutButton() {
        let application = XCUIApplication()
        application.launch()

        XCTAssertTrue(application.buttons["Checkout"].waitForExistence(timeout: 5))
    }
}

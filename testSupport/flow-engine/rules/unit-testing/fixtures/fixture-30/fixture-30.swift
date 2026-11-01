import XCTest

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

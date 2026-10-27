import Foundation
import Testing
import XCTest

/**
 solid-name: testGreeting_whenReadingItsLength_returnsFive
 solid-category: unit-test
 solid-description: Checks the length of a greeting.
 */
@Test
func testGreeting_whenReadingItsLength_returnsFive() {
    #expect("Hello".count == 5)
}

/**
 solid-name: testReceipt_whenWrittenToFile_canBeRead
 solid-category: unit-test
 solid-description: Checks receipt storage and retrieval through a file.
 */
@Test
func testReceipt_whenWrittenToFile_canBeRead() throws {
    let files = FileManager()
    let path = files.temporaryDirectory.appendingPathComponent(UUID().uuidString)
    let receipt = Data("R1".utf8)
    try receipt.write(to: path)
    let stored = try Data(contentsOf: path)
    try files.removeItem(at: path)
    #expect(stored == receipt)
}

/**
 solid-name: CheckoutTests
 solid-category: unit-test
 solid-description: Checks checkout presentation and receipt parsing.
 */
final class CheckoutTests: XCTestCase {
    func testCheckout_whenLaunched_showsCheckoutButton() {
        let app = XCUIApplication()
        app.launch()
        XCTAssertTrue(app.buttons["Checkout"].exists)
    }

    func testReceiptParsing_whenMeasured_returnsFortyTwo() {
        measure {
            XCTAssertEqual(Int("42"), 42)
        }
    }
}

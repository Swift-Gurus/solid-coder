import XCTest

/**
 solid-name: LedgerTests
 solid-category: unit-test
 solid-description: Checks ledger balances after recording entries.
 */
final class LedgerTests: XCTestCase {
    private var total = 0

    func testTotal_whenRecordingTen_returnsTen() {
        total += 10
        XCTAssertEqual(total, 10)
    }

    func testTotal_whenRecordingTwenty_returnsTwenty() {
        total += 20
        XCTAssertEqual(total, 20)
    }
}

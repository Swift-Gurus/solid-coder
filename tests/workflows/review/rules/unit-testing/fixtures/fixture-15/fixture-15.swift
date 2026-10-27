import XCTest

/**
 solid-name: LedgerTests
 solid-category: unit-test
 solid-description: Checks ledger totals after recording entries.
 */
final class LedgerTests: XCTestCase {
    private let ledger = Ledger()

    func testTotal_whenRecordingTen_increasesByTen() {
        let previousTotal = ledger.total
        ledger.record(10)
        XCTAssertEqual(ledger.total, previousTotal + 10)
    }

    func testTotal_whenRecordingTwenty_increasesByTwenty() {
        let previousTotal = ledger.total
        ledger.record(20)
        XCTAssertEqual(ledger.total, previousTotal + 20)
    }
}

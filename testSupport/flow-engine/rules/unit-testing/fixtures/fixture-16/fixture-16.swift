import XCTest

/**
 solid-name: LedgerTests
 solid-category: unit-test
 solid-description: Checks ledger totals after recording entries.
 */
final class LedgerTests: XCTestCase {
    private let context = LedgerContext(ledger: Ledger())

    func testTotal_whenRecordingTen_increasesByTen() {
        let previousTotal = context.ledger.total
        context.ledger.record(10)
        XCTAssertEqual(context.ledger.total, previousTotal + 10)
    }

    func testTotal_whenRecordingTwenty_increasesByTwenty() {
        let previousTotal = context.ledger.total
        context.ledger.record(20)
        XCTAssertEqual(context.ledger.total, previousTotal + 20)
    }
}

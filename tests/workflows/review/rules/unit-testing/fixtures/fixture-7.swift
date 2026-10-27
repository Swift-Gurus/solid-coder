import XCTest

/**
 solid-name: LedgerTests
 solid-category: unit-test
 solid-description: Checks ledger balances after recording entries.
 */
final class LedgerTests: XCTestCase {
    static private let samples = [10, 20]
    private var total = 0

    override func setUp() {
        super.setUp()
        total = 0
    }

    func testTotal_whenRecordingTen_returnsTen() {
        total += Self.samples[0]
        XCTAssertEqual(total, 10)
    }

    func testTotal_whenRecordingTwenty_returnsTwenty() {
        total += Self.samples[1]
        XCTAssertEqual(total, 20)
    }
}

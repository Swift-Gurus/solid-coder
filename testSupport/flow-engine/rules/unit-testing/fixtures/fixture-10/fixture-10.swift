import XCTest

/**
 solid-name: LedgerTests
 solid-category: unit-test
 solid-description: Checks ledger balances for configured totals.
 */
final class LedgerTests: XCTestCase {
    override func setUp() {
        super.setUp()
        continueAfterFailure = false
    }

    func testSecondLedger_whenCreated_returnsTwenty() {
        let total = LedgerFixture().makeTotal(amount: 20)
        XCTAssertEqual(total, 20)
    }

    func testFirstLedger_whenCreated_returnsTen() {
        let total = LedgerFixture().makeTotal(amount: 10)
        XCTAssertEqual(total, 10)
    }
}

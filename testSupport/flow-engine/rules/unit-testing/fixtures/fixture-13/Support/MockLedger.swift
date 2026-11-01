/**
 solid-name: MockLedger
 solid-category: test-support
 solid-description: Supplies a configured ledger total for tests.
 */
final class MockLedger {
    static let shared = MockLedger()
    let total = 10

    private init() {}
}

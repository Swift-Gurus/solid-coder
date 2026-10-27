/**
 solid-name: Ledger
 solid-category: model
 solid-description: Tracks the total of recorded ledger entries.
 */
final class Ledger {
    private(set) var total = 0

    func record(_ amount: Int) {
        total += amount
    }
}

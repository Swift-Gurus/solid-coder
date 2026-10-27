/**
 solid-name: Registry
 solid-category: service
 solid-description: Supplies a configured ledger total.
 */
final class Registry {
    static let shared = Registry(total: 0)
    let total: Int

    init(total: Int) {
        self.total = total
    }
}

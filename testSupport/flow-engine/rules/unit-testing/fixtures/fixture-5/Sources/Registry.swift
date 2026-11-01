/**
 solid-name: Registry
 solid-category: service
 solid-description: Supplies the configured ledger total.
 */
final class Registry {
    static let shared = Registry()
    let total = 10

    private init() {}
}

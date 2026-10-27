/**
 solid-name: LedgerService
 solid-category: service
 solid-description: Reads the configured ledger total.
 */
struct LedgerService {
    let registry: Registry

    var total: Int { registry.total }
}

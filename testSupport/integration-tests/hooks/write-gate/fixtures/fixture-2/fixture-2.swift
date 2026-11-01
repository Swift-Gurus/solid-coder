/**
 solid-name: CatalogEntryWriter
 solid-category: service
 solid-description: Saves catalog entries reliably and records their receipts.
 */
final class CatalogEntryWriter {
    private let store: any CatalogStoring
    private let receipts: any ReceiptRecording
    private let retry: any Retrying

    init(store: any CatalogStoring, receipts: any ReceiptRecording, retry: any Retrying) {
        self.store = store
        self.receipts = receipts
        self.retry = retry
    }

    func save(_ value: String, key: String) throws {
        try retry.perform { try store.save(value, key: key) }
        receipts.record(key)
    }
}

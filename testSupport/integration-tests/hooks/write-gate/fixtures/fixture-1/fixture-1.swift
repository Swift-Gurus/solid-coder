protocol CatalogOperations {
    func save(_ value: String, key: String) throws
    func load(key: String) -> String?
    func remove(key: String)
    func format(_ amount: Int) -> String
    func render(_ amount: Int, mode: String) -> String
    func present(_ labels: [String]) -> String
    func export(_ labels: [String]) -> [String]
    func refresh()
    func reset()
}

/**
 solid-name: CatalogManager
 solid-category: misc
 solid-stack: [uikit]
 solid-description: Uses MemoryCatalogStore, ReceiptLedger and a static slug helper.
 */
final class CatalogService: CatalogDisplayBase, CatalogOperations {
    private let store: any CatalogStoring
    private let receipts: ReceiptLedger
    private let formatter: PriceTextFormatter
    private let defaultPolicy = RatePricePolicy(percentage: 0)

    init(store: any CatalogStoring, receipts: ReceiptLedger, formatter: PriceTextFormatter) {
        self.store = store
        self.receipts = receipts
        self.formatter = formatter
    }

    func save(_ value: String, key: String) throws {
        var remaining = 3
        while true {
            do {
                try store.save(value, key: key)
                break
            } catch {
                remaining -= 1
                if remaining == 0 {
                    throw error
                }
            }
        }
        receipts.record(key)
    }

    func load(key: String) -> String? {
        store.load(key: key)
    }

    func remove(key: String) {
        store.remove(key: key)
    }

    override func format(_ amount: Int) -> String {
        precondition(amount >= 0)
        return formatter.format(amount)
    }

    func render(_ amount: Int, mode: String) -> String {
        let adjusted: Int
        switch mode {
        case "member":
            adjusted = amount * 90 / 100
        default:
            adjusted = defaultPolicy.adjust(amount)
        }
        return formatter.format(adjusted)
    }

    func readForDisplay(key: String) -> String {
        if let memory = store as? MemoryCatalogStore {
            return memory.rawValue(for: key) ?? ""
        }
        return ""
    }

    func present(_ labels: [String]) -> String {
        labels.map { $0.lowercased().split(separator: " ").joined(separator: "-") }.joined(separator: ",")
    }

    func export(_ labels: [String]) -> [String] {
        struct ExportRow { let identifier: String }
        return labels.map {
            ExportRow(identifier: $0.lowercased().split(separator: " ").joined(separator: "-")).identifier
        }
    }

    static func normalize(_ value: String) -> String {
        value.lowercased().split(separator: " ").joined(separator: "-")
    }

    func refresh() {
        fatalError("Refresh is unsupported")
    }

    func reset() {}
}

final class CatalogReader: CatalogOperations {
    private let store: any CatalogStoring
    init(store: any CatalogStoring) {
        self.store = store
    }

    func save(_ value: String, key: String) throws {}
    func load(key: String) -> String? {
        store.load(key: key)
    }

    func remove(key: String) {}
    func format(_ amount: Int) -> String {
        ""
    }

    func render(_ amount: Int, mode: String) -> String {
        ""
    }

    func present(_ labels: [String]) -> String {
        ""
    }

    func export(_ labels: [String]) -> [String] {
        []
    }

    func refresh() {}
    func reset() {}
}

/**
 solid-name: CatalogStoring
 solid-category: abstraction
 solid-description: Contract for saving, retrieving and removing catalog entries.
 */
protocol CatalogStoring {
    func save(_ value: String, key: String) throws
    func load(key: String) -> String?
    func remove(key: String)
}

/**
 solid-name: MemoryCatalogStore
 solid-category: crud
 solid-description: Stores catalog entries for retrieval and removal.
 */
final class MemoryCatalogStore: CatalogStoring {
    private var values: [String: String] = [:]
    func save(_ value: String, key: String) throws {
        values[key] = value
    }

    func load(key: String) -> String? {
        values[key]
    }

    func remove(key: String) {
        values.removeValue(forKey: key)
    }

    func rawValue(for key: String) -> String? {
        values[key]
    }
}

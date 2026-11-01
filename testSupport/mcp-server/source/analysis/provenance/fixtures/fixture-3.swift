protocol OtherStoring {}

final class CatalogInspector {
    private let store: any CatalogStoring

    init(store: any CatalogStoring) {
        self.store = store
    }

    func inspect(store: any OtherStoring) -> MemoryCatalogStore? {
        store as? MemoryCatalogStore
    }

    func inspectUnknown(value: Any) -> MemoryCatalogStore? {
        value as? MemoryCatalogStore
    }
}

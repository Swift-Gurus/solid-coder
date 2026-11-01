/**
 solid-name: Store
 solid-category: abstraction
 solid-description: Contract for retrieving stored text.
 */
protocol Store {
    func load() -> String
}

/**
 solid-name: MemoryStore
 solid-category: service
 solid-description: Provides stored text for retrieval.
 */
final class MemoryStore: Store {
    func load() -> String {
        "stored"
    }
}

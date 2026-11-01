/**
 solid-name: StoreInspector
 solid-category: service
 solid-description: Reads text through a store contract.
 */
struct StoreInspector {
    func inspect(_ store: any Store) -> String {
        store.load()
    }
}

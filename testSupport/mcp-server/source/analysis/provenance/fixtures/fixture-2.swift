/**
 solid-name: StoreTypeInspector
 solid-category: service
 solid-description: Identifies the dynamic type of a store.
 */
struct StoreTypeInspector {
    func inspect(_ store: any Store) -> Any.Type {
        type(of: store)
    }
}

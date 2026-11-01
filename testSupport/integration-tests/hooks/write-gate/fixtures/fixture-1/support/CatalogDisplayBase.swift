/**
 solid-name: CatalogDisplayBase
 solid-category: service
 solid-description: Presents catalog amounts without restricting their sign.
 */
class CatalogDisplayBase {
    /// Accepts every signed catalog amount, including refunds.
    func format(_ amount: Int) -> String {
        String(amount)
    }
}

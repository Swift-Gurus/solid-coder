/**
 solid-name: CatalogPricePresenter
 solid-category: service
 solid-description: Presents adjusted catalog prices.
 */
final class CatalogPricePresenter {
    private let policy: any PriceAdjusting
    private let formatter: any PriceFormatting
    init(policy: any PriceAdjusting, formatter: any PriceFormatting) {
        self.policy = policy
        self.formatter = formatter
    }

    func render(_ amount: Int) -> String {
        formatter.format(policy.adjust(amount))
    }
}

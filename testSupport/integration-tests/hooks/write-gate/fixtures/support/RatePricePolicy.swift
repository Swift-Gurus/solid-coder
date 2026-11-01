/**
 solid-name: PriceAdjusting
 solid-category: abstraction
 solid-description: Contract for calculating adjusted catalog prices.
 */
protocol PriceAdjusting {
    func adjust(_ amount: Int) -> Int
}

/**
 solid-name: RatePricePolicy
 solid-category: service
 solid-description: Calculates catalog prices from a configured reduction rate.
 */
final class RatePricePolicy: PriceAdjusting {
    private let percentage: Int
    init(percentage: Int) {
        self.percentage = percentage
    }

    func adjust(_ amount: Int) -> Int {
        amount * (100 - percentage) / 100
    }
}

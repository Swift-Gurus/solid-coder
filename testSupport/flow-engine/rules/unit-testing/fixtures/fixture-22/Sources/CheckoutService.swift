/**
 solid-name: CheckoutService
 solid-category: service
 solid-description: Calculates cart totals and determines whether a populated cart can proceed to checkout.
 */
struct CheckoutService {
    let prices: [Int]

    var total: Int {
        prices.reduce(0, +)
    }

    var canCheckout: Bool {
        !prices.isEmpty
    }
}

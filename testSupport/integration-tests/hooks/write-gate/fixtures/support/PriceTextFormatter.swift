/**
 solid-name: PriceFormatting
 solid-category: abstraction
 solid-description: Contract for presenting catalog prices.
 */
protocol PriceFormatting {
    func format(_ amount: Int) -> String
}

/**
 solid-name: PriceTextFormatter
 solid-category: utility
 solid-description: Presents catalog prices with their sign and currency.
 */
class PriceTextFormatter: PriceFormatting {
    func format(_ amount: Int) -> String {
        let sign = amount < 0 ? "-" : ""
        return sign + "$" + String(amount.magnitude)
    }
}

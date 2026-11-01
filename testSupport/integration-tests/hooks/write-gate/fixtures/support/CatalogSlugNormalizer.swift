/**
 solid-name: LabelNormalizing
 solid-category: abstraction
 solid-description: Contract for normalizing catalog labels into identifiers.
 */
protocol LabelNormalizing {
    func normalize(_ value: String) -> String
}

/**
 solid-name: CatalogSlugNormalizer
 solid-category: utility
 solid-description: Normalizes catalog labels into searchable identifiers.
 */
final class CatalogSlugNormalizer: LabelNormalizing {
    func normalize(_ value: String) -> String {
        value.lowercased().split(separator: " ").joined(separator: "-")
    }
}

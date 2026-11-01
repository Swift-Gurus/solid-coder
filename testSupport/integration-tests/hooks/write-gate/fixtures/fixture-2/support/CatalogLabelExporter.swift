/**
 solid-name: LabelsExporting
 solid-category: abstraction
 solid-description: Contract for exporting catalog labels as identifiers.
 */
protocol LabelsExporting {
    func export(_ labels: [String]) -> [String]
}

/**
 solid-name: CatalogLabelExporter
 solid-category: service
 solid-description: Exports catalog labels as normalized identifiers.
 */
final class CatalogLabelExporter: LabelsExporting {
    private let normalizer: any LabelNormalizing
    init(normalizer: any LabelNormalizing) {
        self.normalizer = normalizer
    }

    func export(_ labels: [String]) -> [String] {
        labels.map(normalizer.normalize)
    }
}

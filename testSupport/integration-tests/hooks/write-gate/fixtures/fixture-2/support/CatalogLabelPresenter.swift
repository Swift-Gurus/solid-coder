/**
 solid-name: CatalogLabelPresenter
 solid-category: service
 solid-description: Presents exported catalog labels for display.
 */
final class CatalogLabelPresenter {
    private let exporter: any LabelsExporting
    init(exporter: any LabelsExporting) {
        self.exporter = exporter
    }

    func present(_ labels: [String]) -> String {
        exporter.export(labels).joined(separator: ",")
    }
}

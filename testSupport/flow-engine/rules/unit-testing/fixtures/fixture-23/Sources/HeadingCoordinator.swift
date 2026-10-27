/**
 solid-name: HeadingCoordinator
 solid-category: service
 solid-description: Resolves the current heading for title presentation.
 */
final class HeadingCoordinator {
    private let service: any HeadingProviding

    init(service: any HeadingProviding) {
        self.service = service
    }

    func title() throws -> String {
        try service.heading()
    }
}

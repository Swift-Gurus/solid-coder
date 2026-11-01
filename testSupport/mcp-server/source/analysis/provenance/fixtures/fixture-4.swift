import Foundation

struct URLResponse {}

func inspect(response: Foundation.URLResponse) -> MemoryCatalogStore? {
    response as? MemoryCatalogStore
}

/**
 solid-name: RequestOptions
 solid-category: model
 solid-description: Configures an adjustment for ledger requests.
 */
struct RequestOptions {
    static let `default` = Self(adjustment: 0)
    static let shared = Self(adjustment: 2)
    let adjustment: Int
}

/**
 solid-name: Retrying
 solid-category: abstraction
 solid-description: Contract for retrying fallible operations.
 */
protocol Retrying {
    func perform<T>(_ operation: () throws -> T) throws -> T
}

/**
 solid-name: RetryExecutor
 solid-category: utility
 solid-description: Retries fallible operations up to a configured attempt limit.
 */
final class RetryExecutor: Retrying {
    private let attempts: Int
    init(attempts: Int) {
        precondition(attempts > 0); self.attempts = attempts
    }

    func perform<T>(_ operation: () throws -> T) throws -> T {
        var remaining = attempts
        while true {
            do {
                return try operation()
            } catch {
                remaining -= 1; if remaining == 0 {
                    throw error
                }
            }
        }
    }
}

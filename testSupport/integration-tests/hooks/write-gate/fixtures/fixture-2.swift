/**
 solid-name: GreetingProviding
 solid-category: abstraction
 solid-description: Contract for supplying a greeting to a visitor.
 */
protocol GreetingProviding {
    func greeting() -> String
}

/**
 solid-name: GreetingProvider
 solid-category: service
 solid-description: Supplies a greeting to a visitor.
 */
final class GreetingProvider: GreetingProviding {
    func greeting() -> String {
        "Welcome"
    }
}

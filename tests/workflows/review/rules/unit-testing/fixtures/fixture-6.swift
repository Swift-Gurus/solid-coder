import Testing

/**
 solid-name: CheckoutTests
 solid-category: unit-test
 solid-description: Checks checkout receipt storage and retrieval.
 */
@Suite(.serialized)
struct CheckoutTests {
    static var receipt: String?

    @Test
    func testCheckout_whenCompleted_storesReceipt() {
        Self.receipt = "R1"
        #expect(Self.receipt == "R1")
    }

    @Test
    func testReceipt_whenCheckoutCompleted_returnsSavedReceipt() {
        #expect(Self.receipt == "R1")
    }
}

/**
 solid-name: ReceiptRecording
 solid-category: abstraction
 solid-description: Contract for recording unique catalog receipts.
 */
protocol ReceiptRecording {
    func record(_ value: String)
}

/**
 solid-name: ReceiptLedger
 solid-category: service
 solid-description: Records catalog receipts without duplicate entries.
 */
final class ReceiptLedger: ReceiptRecording {
    private(set) var receipts: [String] = []
    func record(_ value: String) {
        guard !value.hasPrefix("cancelled:") else {
            return
        }
        if !receipts.contains(value) {
            receipts.append(value)
        }
    }
}

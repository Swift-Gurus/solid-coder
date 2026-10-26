import Core
import Foundation

let parser = FoundationCommandParser(
    help: CommandHelp(),
    version: BuildVersion(),
    usageFailures: CommandUsageFailureProvider()
)
let output = CommandOutput(
    outcome: parser.parse(Array(CommandLine.arguments.dropFirst()))
)
let stdout = FileHandleTextOutput(handle: .standardOutput)
let stderr = FileHandleTextOutput(handle: .standardError)
let writer = CommandOutputWriter(stdout: stdout, stderr: stderr)

do {
    try writer.write(output)
    exit(output.exitCode)
} catch {
    do {
        try stderr.write(
            "Cannot write command output: \(error.localizedDescription)\n"
        )
    } catch {
        exit(CommandFailureCategory.operational.rawValue)
    }
    exit(CommandFailureCategory.operational.rawValue)
}

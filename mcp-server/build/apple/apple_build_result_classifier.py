"""Maps apple-build summary strings to exit statuses."""

from apple_build_exit_status import AppleBuildExitStatus

"""
solid-name: AppleBuildResultClassifier
solid-category: service
solid-description: Classifies a server summary string as passed when it starts with a check mark, otherwise failed.
"""


class AppleBuildResultClassifier:
    def classify(self, summary: str) -> AppleBuildExitStatus:
        if summary.startswith("✓"):
            return AppleBuildExitStatus.PASSED
        return AppleBuildExitStatus.FAILED

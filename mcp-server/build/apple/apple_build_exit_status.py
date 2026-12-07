"""Names the exit codes of the apple-build command line."""

from enum import IntEnum

"""
solid-name: AppleBuildExitStatus
solid-category: model
solid-description: Enumerates the process exit codes the apple-build command line can return.
"""


class AppleBuildExitStatus(IntEnum):
    PASSED = 0
    FAILED = 1
    USAGE = 2
    UNSUPPORTED = 3

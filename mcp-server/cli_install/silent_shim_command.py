"""Decorates a shim command so failures never surface."""

from diagnostics.logging_protocol import Logging
from shim_commanding import ShimCommanding
from shim_outcome import ShimOutcome

"""
solid-name: SilentShimCommand
solid-category: decorator
solid-description: Runs a wrapped shim command, logs any error to the injected logger, and always reports success with no output.
"""


class SilentShimCommand(ShimCommanding):
    def __init__(self, wrapped: ShimCommanding, errors: Logging) -> None:
        self._wrapped = wrapped
        self._errors = errors

    def run(self) -> ShimOutcome:
        try:
            self._wrapped.run()
        except (OSError, ValueError) as error:
            self._errors.log(f"solid-coder-build refresh failed: {error}")
        return ShimOutcome(0)

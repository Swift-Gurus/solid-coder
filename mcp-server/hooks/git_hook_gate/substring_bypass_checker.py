"""Detects git hook bypasses by plain substring search."""

"""
solid-name: SubstringBypassChecker
solid-category: service
solid-description: Conservatively reports a command that contains a known hook-bypass marker anywhere in its text.
"""


class SubstringBypassChecker:
    def __init__(self, markers: tuple[str, ...]) -> None:
        self._markers = markers

    def check(self, command: str) -> str | None:
        lowered = command.lower()
        return next(
            (marker for marker in self._markers if marker.lower() in lowered), None
        )

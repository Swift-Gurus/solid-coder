"""Identifies a rejected review submission context."""

"""
solid-name: InvalidHookContextError
solid-category: model
solid-description: Identifies a submission whose requested directory has no valid owned review context.
"""


class InvalidHookContextError(ValueError):
    def __init__(self, output_dir: str) -> None:
        self.output_dir = output_dir
        super().__init__(
            f"Missing, invalid or mismatched hook-input.json for output_dir {output_dir}"
        )

"""Formats model step responses for bundled review tests."""

from collections.abc import Callable

"""
solid-name: BundledReviewOutputFormatter
solid-category: test-support
solid-spec: [SPEC-080]
solid-description: Formats bundled review submissions for the work ready in the current turn.
"""


class BundledReviewOutputFormatter:
    def __init__(self, submission: Callable[[str], dict]) -> None:
        self._submission = submission

    def format(self, steps: list[dict]) -> dict:
        first_batch = steps[0]["batch"]
        if first_batch is None or "workflow_alias" not in first_batch:
            return {
                step["instance_id"]: self._submission(step["step_id"]) for step in steps
            }

        boundary = first_batch["group"]["presentation_boundary_id"]
        outputs = {}
        for step in steps:
            batch = step["batch"]
            if batch is None or batch["group"]["presentation_boundary_id"] != boundary:
                continue
            item = outputs.setdefault(batch["label"], {})
            workflow = item.setdefault(batch["workflow_alias"], {})
            workflow[step["step_id"].rsplit(".", 1)[-1]] = self._submission(
                step["step_id"]
            )
        return outputs

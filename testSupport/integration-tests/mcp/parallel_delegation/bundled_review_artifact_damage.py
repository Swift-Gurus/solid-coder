"""Invalidates a terminal bundled rule report for retry verification."""

from pathlib import Path

"""
solid-name: BundledReviewArtifactDamage
solid-category: unit-test
solid-spec: [SPEC-080]
solid-description: Produces damaged terminal report scenarios for delegated retry verification.
"""


class BundledReviewArtifactDamage:
    def __init__(self, runs: Path) -> None:
        self._runs = runs

    def apply(self, damage: str, run_id: str, offer: dict) -> None:
        artifact = (
            self._runs
            / run_id
            / "logs/delegate"
            / offer["arguments"]["delegation_id"]
            / "results/review/result.json"
        )
        if damage == "corrupt":
            artifact.write_text("{")
        else:
            artifact.unlink()
            if damage == "directory":
                artifact.mkdir()

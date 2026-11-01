"""Loads fixture-owned expectations before executing a live review."""

import json
from pathlib import Path

import yaml
from pydantic import TypeAdapter

from testSupport.harness.live_review.assertions.expectation import LiveReviewExpectation

"""
solid-name: LiveReviewExpectationLoader
solid-category: unit-test
solid-spec: [SPEC-039]
solid-description: Loads validated live-review fixture expectations from JSON or YAML.
"""


class LiveReviewExpectationLoader:
    def __init__(self) -> None:
        self._adapter = TypeAdapter(LiveReviewExpectation)

    def load(self, path: Path, workflow: str | None = None) -> LiveReviewExpectation:
        document = (
            yaml.safe_load(path.read_text())
            if path.suffix in {".yaml", ".yml"}
            else json.loads(path.read_text())
        )
        if "live" in document:
            document = (
                document["live"][workflow] if workflow is not None else document["live"]
            )
        return self._adapter.validate_python(document)

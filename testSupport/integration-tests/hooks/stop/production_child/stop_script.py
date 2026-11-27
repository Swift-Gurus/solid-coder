"""Binds run identity into recorded model protocol fixtures."""

from string import Template

from harness.serialization.json_loading import JsonLoading

"""
solid-name: StopScript
solid-category: unit-test
solid-description: Provides run-bound premature stopping scenarios.
"""


class StopScript:
    def __init__(self, source: str, loader: JsonLoading) -> None:
        self._source = source
        self._loader = loader

    def items(self, run_id: str) -> list[dict]:
        return self._loader.safe_load(Template(self._source).substitute(run_id=run_id))

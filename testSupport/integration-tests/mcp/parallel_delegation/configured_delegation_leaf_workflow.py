"""Defines child workflows with a bounded completion rendezvous."""

from collections.abc import Callable
from pathlib import Path

_RENDEZVOUS = Path(__file__).parent / "fixtures/fixture-4/child_rendezvous.py"

"""
solid-name: ConfiguredDelegationLeafWorkflow
solid-category: unit-test
solid-spec: [SPEC-080]
solid-description: Defines independently advancing child workflows that meet at a completion checkpoint.
"""


class ConfiguredDelegationLeafWorkflow:
    def __init__(self, control: Path, task: Callable[[str, str], dict]) -> None:
        self._control = control
        self._task = task

    def make(self, name: str, sibling: str) -> list[dict]:
        return [
            self._task("begin", f"Return ready=true to begin {name}."),
            {
                "id": "rendezvous",
                "type": "script",
                "command": [
                    "python3",
                    str(_RENDEZVOUS),
                    str(self._control),
                    name,
                    sibling,
                ],
                "depends_on": ["begin"],
            },
            {
                **self._task("finish", f"Return ready=true to finish {name}."),
                "depends_on": ["rendezvous"],
            },
        ]

"""Defines a delegating workflow owner around its assigned children."""

from collections.abc import Callable

"""
solid-name: ConfiguredDelegationFanoutWorkflow
solid-category: unit-test
solid-spec: [SPEC-080]
solid-description: Builds delegating workflows with independent owner work and joined child completion.
"""


class ConfiguredDelegationFanoutWorkflow:
    def __init__(self, task: Callable[[str, str], dict]) -> None:
        self._task = task

    def make(self, children: tuple[str, ...], mode: str) -> list[dict]:
        return [
            self._task(
                "prepare", "Return ready=true to authorize this synthetic batch."
            ),
            *[
                {
                    "include": {"workflow": child},
                    "as": child,
                    "delegate": mode,
                    "depends_on": ["prepare"],
                }
                for child in children
            ],
            {
                **self._task(
                    "independent", "Return ready=true for independent parent work."
                ),
                "depends_on": ["prepare"],
            },
            {
                **self._task(
                    "report", "Return ready=true to finish this synthetic batch."
                ),
                "depends_on": [*children, "independent"],
            },
        ]

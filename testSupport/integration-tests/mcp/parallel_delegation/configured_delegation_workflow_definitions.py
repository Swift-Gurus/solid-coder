"""Defines the synthetic configured delegation workflow graph."""

from collections.abc import Callable

"""
solid-name: ConfiguredDelegationWorkflowDefinitions
solid-category: unit-test
solid-spec: [SPEC-080]
solid-description: Defines the parent, coordinator, and leaf workflows used to verify configured delegation.
"""


class ConfiguredDelegationWorkflowDefinitions:
    def __init__(
        self,
        task: Callable[[str, str], dict],
        leaf: Callable[[str, str], list[dict]],
        fanout: Callable[[tuple[str, ...], str], list[dict]],
    ) -> None:
        self._task = task
        self._leaf = leaf
        self._fanout = fanout

    def for_mode(self, mode: str) -> dict[str, list[dict]]:
        if mode == "probe":
            return {
                "delegation-parent": [
                    self._task("prepare", "Return ready=true for this probe.")
                ]
            }
        workflows = {
            name: self._leaf(name, sibling)
            for name, sibling in (("alpha", "beta"), ("beta", "alpha"))
        }
        if mode == "nested":
            workflows["coordinator"] = self._fanout(("alpha", "beta"), "subagent")
            workflows["delegation-parent"] = self._fanout(("coordinator",), "session")
        else:
            workflows["delegation-parent"] = self._fanout(("alpha", "beta"), mode)
        return workflows

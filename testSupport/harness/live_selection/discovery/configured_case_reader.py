"""Loads existing configured live cases without changing their data."""

from collections.abc import Hashable
from pathlib import Path

from harness.serialization.json_loading import JsonLoading

from testSupport.harness.live_selection.case_definition import LiveCaseDefinition
from testSupport.harness.live_selection.discovery.case_entries_reading import (
    LiveCaseEntriesReading,
)
from testSupport.harness.live_selection.discovery.module_loading import (
    LiveModuleLoading,
)

"""
solid-name: ConfiguredLiveCaseReader
solid-category: unit-test
solid-description: Loads selected configured live invocations from development assets.
"""


class ConfiguredLiveCaseReader(LiveCaseEntriesReading):
    def __init__(
        self, root: Path, modules: LiveModuleLoading, loader: JsonLoading
    ) -> None:
        self._root = root
        self._modules = modules
        self._loader = loader

    def read(
        self, category: str, backend: str, workflow: str | None = None
    ) -> dict[Hashable, LiveCaseDefinition]:
        found: dict[Hashable, LiveCaseDefinition] = {}
        for path in sorted((self._root / "testSupport").rglob("live-cases.json")):
            document = self._loader.safe_load(path.read_text())
            defaults = document.get("defaults", {})
            for entry in document["cases"]:
                data = {**defaults, **entry}
                data["configuration"] = {
                    **defaults.get("configuration", {}),
                    **entry.get("configuration", {}),
                }
                if data["category"] != category or (
                    workflow and data.get("workflow") != workflow
                ):
                    continue
                if backend not in data.get("backends", ["codex", "claude"]):
                    continue
                module_name, type_name = data["contract"].split(":")
                module = self._modules.load(module_name)
                case = LiveCaseDefinition(
                    id=data["id"],
                    category=category,
                    workflow=data.get("workflow"),
                    fixture=self._root / data["fixture"]
                    if data.get("fixture")
                    else None,
                    case_type=getattr(module, type_name),
                    method=data["method"],
                    arguments=data.get("arguments", {}),
                    configuration=data.get("configuration", {}),
                    execution=data.get("execution"),
                    setup_fixture=self._root / data["setup_fixture"]
                    if data.get("setup_fixture")
                    else None,
                )
                found[case.id] = case
        return found

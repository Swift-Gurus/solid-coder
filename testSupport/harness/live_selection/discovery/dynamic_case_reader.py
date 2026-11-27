"""Discovers existing live definitions with their original deduplication keys."""

import inspect
import unittest
from collections.abc import Hashable
from pathlib import Path

from testSupport.harness.live_selection.case_definition import LiveCaseDefinition
from testSupport.harness.live_selection.category import category_of
from testSupport.harness.live_selection.discovery.case_entries_reading import (
    LiveCaseEntriesReading,
)
from testSupport.harness.live_selection.discovery.module_loading import (
    LiveModuleLoading,
)
from testSupport.harness.principle.interfaces import ModelProfileLoading

"""
solid-name: DynamicLiveCaseReader
solid-category: unit-test
solid-description: Discovers selected live invocations from test definitions.
"""


class DynamicLiveCaseReader(LiveCaseEntriesReading):
    def __init__(
        self, root: Path, profiles: ModelProfileLoading, modules: LiveModuleLoading
    ) -> None:
        self._root = root
        self._profiles = profiles
        self._modules = modules

    def read(
        self, category: str, backend: str, workflow: str | None = None
    ) -> dict[Hashable, LiveCaseDefinition]:
        found: dict[Hashable, LiveCaseDefinition] = {}
        paths = sorted((self._root / "tests").rglob("test_*.py"))
        paths.sort(key=lambda path: "aggregate" in path.name)
        for path in paths:
            if category_of(path) != category:
                continue
            if workflow and "rules" in path.parts:
                owner = path.parts[path.parts.index("rules") + 1]
                if workflow != owner and not workflow.startswith(owner + "-test-"):
                    continue
            elif workflow:
                continue
            module = self._modules.load(str(path))
            for definition in vars(module).values():
                if getattr(definition, "__module__", None) != module.__name__:
                    continue
                if inspect.isclass(definition) and issubclass(
                    definition, unittest.TestCase
                ):
                    if not getattr(definition, "__test__", True):
                        continue
                    profile = getattr(
                        definition,
                        "MODEL_PROFILE",
                        getattr(module, "_MODEL_PROFILE", None),
                    )
                    if not profile or (
                        category != "live_gate"
                        and self._profiles.load(profile).llm["backend"] != backend
                    ):
                        continue
                    for method in unittest.TestLoader().getTestCaseNames(definition):
                        fields = {
                            key: repr(getattr(definition, key))
                            for base in definition.__mro__
                            for key in vars(base)
                            if key.startswith("EXPECTED_")
                            or key in {"WORKFLOW_ID", "FIXTURE", "SUBMISSION_FORMAT"}
                        }
                        owner = getattr(definition, method).__qualname__
                        assertions = getattr(
                            getattr(definition, "assert_workflow", None),
                            "__qualname__",
                            "",
                        )
                        key = (
                            category,
                            owner,
                            assertions,
                            tuple(sorted(fields.items())),
                        )
                        fixture = getattr(definition, "FIXTURE", None)
                        rule = getattr(definition, "WORKFLOW_ID", None)
                        if workflow and rule != workflow:
                            continue
                        label = rule or path.stem.removeprefix("test_").removesuffix(
                            "_live"
                        )
                        case = LiveCaseDefinition(
                            id=f"{label}:{Path(fixture).stem + ':' if fixture else ''}{method.removeprefix('test_')}",
                            category=category,
                            workflow=rule,
                            fixture=Path(fixture) if fixture else None,
                            case_type=definition,
                            method=method,
                        )
                        found.setdefault(key, case)
        return found

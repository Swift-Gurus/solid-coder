"""Discovers selected existing live contracts without collecting model-specific suites."""

import ast
import importlib
import importlib.util
import inspect
import json
import sys
import unittest
from pathlib import Path

from harness.workflow.workflow_catalog_factory import WorkflowCatalogFactory

from testSupport.harness.live_review.assertions.expectation_loader import (
    LiveReviewExpectationLoader,
)
from testSupport.harness.live_review.gate.live_gate_case_factory import (
    LiveGateCaseFactory,
)
from testSupport.harness.live_selection.case_definition import LiveCaseDefinition
from testSupport.harness.live_selection.review_case_factory import LiveReviewCaseFactory
from testSupport.harness.principle.interfaces import ModelProfileLoading

CATEGORIES = {"live_gate", "live_rule_debug", "live_protocol_debug", "live_benchmark"}


def category_of(path: Path) -> str | None:
    if path.suffix != ".py" or not path.name.startswith("test_"):
        return None
    tree = ast.parse(path.read_text(encoding="utf-8"))
    for node in tree.body:
        if isinstance(node, ast.Assign) and any(
            isinstance(target, ast.Name) and target.id == "pytestmark"
            for target in node.targets
        ):
            names = {
                part.attr
                for part in ast.walk(node.value)
                if isinstance(part, ast.Attribute)
            }
            matches = names & CATEGORIES
            if len(matches) == 1 and "live" in names:
                return next(iter(matches))
    return None


"""
solid-name: LiveCaseCatalog
solid-category: unit-test
solid-spec: [SPEC-039]
solid-description: Discovers live review and protocol test invocations from fixture-owned expectations and explicit selections.
"""


class LiveCaseCatalog:
    def __init__(
        self,
        root: Path,
        profiles: ModelProfileLoading,
        review_factory: LiveReviewCaseFactory | None = None,
    ) -> None:
        self.root = root
        self.profiles = profiles
        self.review_factory = review_factory or LiveReviewCaseFactory(
            root,
            LiveGateCaseFactory(root).create,
            LiveReviewExpectationLoader().load,
            WorkflowCatalogFactory().make().catalog([str(root / "workflows")]).find,
        )

    def cases(
        self, category: str, backend: str, workflow: str | None = None
    ) -> list[LiveCaseDefinition]:
        if category == "live_rule_debug":
            return list(self._review_cases(workflow))
        if category == "live_gate":
            return list(self._gate_cases())
        found = {
            case.id: case
            for case in self._configured_cases(category, backend, workflow)
        }
        if category == "live_protocol_debug" and not workflow:
            flat = self.review_factory.gate(
                "workflow",
                Path("testSupport/shared/review-comparison/fixture-1.swift"),
                Path("testSupport/shared/review-comparison/gate-expectation.json"),
                "flat_array",
            )
            found[flat.id] = flat
        paths = sorted((self.root / "tests").rglob("test_*.py"))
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
            module = self._module(path)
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
                        and self.profiles.load(profile).llm["backend"] != backend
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
        return list(found.values())

    def _review_cases(self, workflow):
        owners = self.root / "testSupport/flow-engine/rules"
        for path in sorted(owners.glob("*/expectations/*")):
            if path.suffix not in {".json", ".yaml", ".yml"}:
                continue
            import yaml

            document = yaml.safe_load(path.read_text())
            for selected in document.get("live", {}):
                if workflow and selected != workflow:
                    continue
                sources = list(path.parent.parent.rglob(path.stem + ".swift"))
                if len(sources) != 1:
                    raise ValueError(
                        f"Expected one primary source for {path}: {sources}"
                    )
                yield self.review_factory.create((selected,), sources[0], (path,))

    def _gate_cases(self):
        fixtures = [
            (
                Path(
                    "testSupport/integration-tests/hooks/write-gate/fixtures/fixture-1/fixture-1.swift"
                ),
                Path(
                    "testSupport/integration-tests/hooks/write-gate/expectations/fixture-1.json"
                ),
            ),
            (
                Path(
                    "testSupport/integration-tests/hooks/write-gate/fixtures/fixture-2/fixture-2.swift"
                ),
                Path(
                    "testSupport/integration-tests/hooks/write-gate/expectations/fixture-2.json"
                ),
            ),
        ]
        for mode in ("legacy", "workflow"):
            for source, expectation in fixtures:
                yield self.review_factory.gate(mode, source, expectation)

    def _configured_cases(self, category, backend, workflow):
        for path in sorted((self.root / "testSupport").rglob("live-cases.json")):
            document = json.loads(path.read_text())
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
                module = (
                    self._module(self.root / module_name)
                    if module_name.endswith(".py")
                    else importlib.import_module(module_name)
                )
                yield LiveCaseDefinition(
                    id=data["id"],
                    category=category,
                    workflow=data.get("workflow"),
                    fixture=self.root / data["fixture"]
                    if data.get("fixture")
                    else None,
                    case_type=getattr(module, type_name),
                    method=data["method"],
                    arguments=data.get("arguments", {}),
                    configuration=data.get("configuration", {}),
                    execution=data.get("execution"),
                    setup_fixture=self.root / data["setup_fixture"]
                    if data.get("setup_fixture")
                    else None,
                )

    def _module(self, path: Path):
        name = "_selected_live_" + "_".join(
            path.relative_to(self.root).with_suffix("").parts
        ).replace("-", "_")
        if name in sys.modules:
            return sys.modules[name]
        spec = importlib.util.spec_from_file_location(name, path)
        module = importlib.util.module_from_spec(spec)
        sys.modules[name] = module
        sys.path.insert(0, str(path.parent))
        try:
            spec.loader.exec_module(module)
        finally:
            sys.path.remove(str(path.parent))
        return module

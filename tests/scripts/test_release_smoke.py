"""Verifies the release package loads and links bundled workflows."""

import sys
from pathlib import Path
from unittest.mock import Mock

import pytest

from testSupport.scripts.release_smoke_module import SMOKE

"""
solid-name: TestReleaseSmoke
solid-category: unit-test
solid-description: Verifies that the copied release package loads and links workflows without development assets.
"""


class TestReleaseSmoke:
    def test_smoke_checks_specs_for_both_hosts(
        self, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
    ) -> None:
        for check in ("check_mcp", "check_hook", "check_linked_workflow_bundle"):
            monkeypatch.setattr(SMOKE, check, Mock())

        failures = SMOKE.smoke(
            Path(__file__).resolve().parents[2], Path(sys.executable)
        )

        assert failures == []
        output = capsys.readouterr().out.splitlines()
        assert "PASS claude/specs" in output
        assert "PASS codex/solid-coder-specs" in output

    def test_public_package_loads_workflows_without_development_assets(
        self,
        tmp_path: Path,
    ) -> None:
        from harness.collection.collection_operation_registrations_factory import (
            CollectionOperationRegistrationsFactory,
        )
        from harness.flow.flow_validation_error_factory import (
            FlowValidationErrorFactory,
        )
        from harness.flow_engine_assembly_factory import FlowEngineAssemblyFactory
        from harness.operation.logical_operation_name_validator import (
            LogicalOperationNameValidator,
        )
        from harness.operation.operation_registry import OperationRegistry
        from harness.project_context import ProjectDirectory
        from review.review_operation_registrations_factory import (
            ReviewOperationRegistrationsFactory,
        )
        from source.source_operation_registrations_factory import (
            SourceOperationRegistrationsFactory,
        )

        package = tmp_path / "installed plugin"
        SMOKE.copy_package(Path(__file__).resolve().parents[2], package)

        for relative in (
            "tests",
            "testSupport",
            ".claude/docs",
            "workflows/review/experiments",
        ):
            assert not (package / relative).exists(), relative
        project = ProjectDirectory(path=tmp_path)
        registry = OperationRegistry(
            registrations=[
                *CollectionOperationRegistrationsFactory().make(),
                *ReviewOperationRegistrationsFactory().make(project),
                *SourceOperationRegistrationsFactory(project).make(),
            ],
            name_validator=LogicalOperationNameValidator(),
            error_factory=FlowValidationErrorFactory(),
        )
        loader = (
            FlowEngineAssemblyFactory().build(operation_registry=registry).flow_loader
        )
        workflows = sorted((package / "workflows").rglob("workflow.yaml"))
        assert workflows
        for workflow in workflows:
            if any(
                parent != workflow.parent and (parent / "workflow.yaml").is_file()
                for parent in workflow.parents
                if parent.is_relative_to(package / "workflows")
            ):
                continue
            loader.load(str(workflow), [str(package / "workflows")])

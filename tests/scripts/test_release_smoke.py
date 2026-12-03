"""Checks release smoke rejects startup errors and RPC failures despite development state."""

import importlib.util
import subprocess
import sys
from pathlib import Path

import pytest

SPEC = importlib.util.spec_from_file_location(
    "release_smoke",
    (Path(__file__).resolve().parents[2] / "scripts") / "release-smoke.py",
)
assert SPEC is not None and SPEC.loader is not None
SMOKE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(SMOKE)


def test_public_package_loads_workflows_without_development_assets(
    tmp_path: Path,
) -> None:
    from harness.collection.collection_operation_registrations_factory import (
        CollectionOperationRegistrationsFactory,
    )
    from harness.flow.flow_validation_error_factory import FlowValidationErrorFactory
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
    loader = FlowEngineAssemblyFactory().build(operation_registry=registry).flow_loader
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


def test_copied_parallel_bundle_supports_a_linked_workflow(tmp_path: Path) -> None:
    package = tmp_path / "installed plugin"
    project = tmp_path / "unrelated project"
    home = tmp_path / "home"
    project.mkdir()
    home.mkdir()
    SMOKE.copy_package(Path(__file__).resolve().parents[2], package)
    executable = Path(sys.executable)
    environment = SMOKE.clean_environment(home, executable.parent, package, project)

    SMOKE.check_linked_workflow_bundle(executable, package, project, environment)


def test_clean_environment_does_not_inherit_development_python(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("VIRTUAL_ENV", "/developer/.venv")
    monkeypatch.setenv("PYTHONPATH", "/developer/site-packages")
    monkeypatch.setenv("PATH", "/developer/.venv/bin")

    environment = SMOKE.clean_environment(
        tmp_path / "home",
        tmp_path / "host-bin",
        tmp_path / "plugin",
        tmp_path / "project",
    )

    assert "VIRTUAL_ENV" not in environment
    assert "PYTHONPATH" not in environment
    assert environment["PATH"] == f"{tmp_path / 'host-bin'}:/usr/bin:/bin"


@pytest.mark.parametrize(
    "source",
    [
        "import sys; print('missing runtime dependency', file=sys.stderr); raise SystemExit(1)",
        "import json; print(json.dumps({'id': 1, 'error': {'message': 'not initialized'}})); print(json.dumps({'id': 2, 'result': {'tools': []}}))",
    ],
)
def test_mcp_startup_or_rpc_failure_is_not_a_pass(tmp_path: Path, source: str) -> None:
    script = tmp_path / "broken-server.py"
    script.write_text(source)

    with pytest.raises((RuntimeError, ValueError)):
        SMOKE.check_mcp(
            {"command": sys.executable, "args": [str(script)]}, tmp_path, tmp_path, {}
        )


def test_unprovisioned_desktop_python_fails_without_development_dependencies(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    package = tmp_path / "installed package"
    SMOKE.copy_package((Path(__file__).resolve().parents[2]), package)
    host = tmp_path / "unprovisioned-host"
    subprocess.run(
        [sys._base_executable, "-I", "-m", "venv", "--without-pip", str(host)],
        check=True,
    )
    monkeypatch.setenv("PYTHONPATH", "/developer/.venv/site-packages")

    failures = SMOKE.smoke(package, host / "bin/python3.12")

    assert failures
    assert "claude/docs" in failures[0]
    assert "No module named 'pydantic'" in failures[0]

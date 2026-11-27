"""Exercises live selection against inert contracts without launching any model."""

import json
from pathlib import Path

import pytest

pytest_plugins = ["pytester"]
ROOT = Path(__file__).resolve().parents[3]
SUPPORT = ROOT / "testSupport/harness/live-selection/fixture-1"


@pytest.fixture
def project(pytester, monkeypatch):
    monkeypatch.setenv(
        "PYTHONPATH",
        ":".join(
            str(ROOT / path)
            for path in [
                ".",
                "mcp-server",
                "tests/mcp-server/hooks",
                "testSupport/harness",
                "tests",
            ]
        ),
    )
    pytester.makeini((ROOT / "pytest.ini").read_text())
    pytester.makeconftest(
        'import _path_bootstrap\npytest_plugins = ["testSupport.harness.live_selection.pytest_plugin"]\nfrom pathlib import Path\nfrom functools import partial\nimport runpy\nfrom testSupport.harness.live_review.gate.live_gate_case_factory import LiveGateCaseFactory\nfrom testSupport.harness.live_selection.case_definition import LiveCaseDefinition\nfrom testSupport.harness.live_selection.defaults.production_stop_case_factory import ProductionStopCaseDefinitionFactory\n\ndef inert_gate_case(self, definition, profile):\n    contract = runpy.run_path(str(Path.cwd() / "tests/test_gate_live.py"))["GateContract"]\n    case = contract("test_selected_profile")\n    case.MODEL_PROFILE = profile.llm["backend"]\n    return case\n\ndef inert_stop_case(self, backend):\n    if backend != "codex":\n        return None\n    return LiveCaseDefinition(id="stop:production-child", category="live_protocol_debug", workflow=None, fixture=None, case_builder=partial(inert_gate_case, None))\n\nLiveGateCaseFactory.create = inert_gate_case\nProductionStopCaseDefinitionFactory.create = inert_stop_case\n'
    )
    tests = pytester.path / "tests"
    tests.mkdir()
    (tests / "test_gate_live.py").write_text((SUPPORT / "module-1.py").read_text())
    (tests / "test_regular.py").write_text((SUPPORT / "module-2.py").read_text())
    (tests / "test_protocol_live.py").write_text((SUPPORT / "module-3.py").read_text())
    entry = tests / "integration-tests/test_live_cases.py"
    entry.parent.mkdir()
    entry.write_text((ROOT / "tests/integration-tests/test_live_cases.py").read_text())
    models = pytester.path / "testSupport/harness/models"
    models.mkdir(parents=True)
    for name, backend, model in [
        ("codex", "codex", "baseline"),
        ("alternate", "codex", "selected-alternate-model"),
        ("claude", "claude", "selected-other-backend"),
    ]:
        (models / f"{name}.toml").write_text(
            f'[llm]\nbackend = "{backend}"\nmodel = "{model}"\ntimeout = 17\n'
        )
    for source, expectation, decision in [
        (
            "testSupport/shared/review-comparison/fixture-1.swift",
            "testSupport/shared/review-comparison/gate-expectation.json",
            "deny",
        ),
        (
            "testSupport/integration-tests/hooks/write-gate/fixtures/fixture-1/fixture-1.swift",
            "testSupport/integration-tests/hooks/write-gate/expectations/fixture-1.json",
            "deny",
        ),
        (
            "testSupport/integration-tests/hooks/write-gate/fixtures/fixture-2/fixture-2.swift",
            "testSupport/integration-tests/hooks/write-gate/expectations/fixture-2.json",
            "allow",
        ),
    ]:
        target = pytester.path / source
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text("struct Example {}")
        expected = pytester.path / expectation
        expected.parent.mkdir(parents=True, exist_ok=True)
        expected.write_text(
            json.dumps({"decision": decision, "unit_names": ["Example"]})
        )
    return pytester


def test_default_never_imports_live_definitions(project):
    result = project.runpytest_subprocess("-q")
    result.assert_outcomes(passed=1)
    assert (project.path / "fast-ran").exists()
    assert not (project.path / "live-imported").exists()


def test_live_requires_profile_even_when_environment_contains_one(project, monkeypatch):
    monkeypatch.setenv(
        "SOLID_CODER_TEST_MODEL_PROFILE",
        str(project.path / "testSupport/harness/models/codex.toml"),
    )
    result = project.runpytest_subprocess("--live", "--collect-only", "-q")
    assert result.ret == pytest.ExitCode.USAGE_ERROR
    result.stderr.fnmatch_lines(["*explicit --model*"])
    assert not (project.path / "live-imported").exists()


def test_unknown_profile_fails_before_live_import(project):
    result = project.runpytest_subprocess(
        "--live", "--model", "missing", "--collect-only", "-q"
    )
    assert result.ret == pytest.ExitCode.USAGE_ERROR
    assert not (project.path / "live-imported").exists()


@pytest.mark.parametrize(
    "name,expected",
    [
        ("alternate", "selected-alternate-model"),
        ("claude", "selected-other-backend"),
    ],
)
def test_one_generic_case_uses_explicit_profile(project, name, expected):
    result = project.runpytest_subprocess(
        "--live", "--model", name, "--mode", "legacy", "--fixture", "fixture-1", "-q"
    )
    result.assert_outcomes(passed=1)
    observed = json.loads((project.path / "selected-profile.json").read_text())
    assert observed["model"] == expected
    assert observed["timeout"] == 17
    assert "TestFirstBackend" not in result.stdout.str()
    assert "TestSecondBackend" not in result.stdout.str()
    result.stdout.fnmatch_lines(
        [
            "*LIVE passed*model=*tokens=unavailable*model_turns=unavailable*time=*metrics=*"
        ]
    )
    reports = list(
        (project.path / ".solid-coder/.artifacts/test/live-cases").rglob(
            "case-metrics.json"
        )
    )
    assert len(reports) == 1
    metrics = json.loads(reports[0].read_text())
    assert metrics["model"] == expected
    assert metrics["elapsed_seconds"] >= 0
    assert metrics["token_usage"] is None


def test_no_matching_case_never_falls_back(project):
    result = project.runpytest_subprocess(
        "--live", "--model", "codex", "--fixture", "fixture-999", "--collect-only", "-q"
    )
    assert result.ret == pytest.ExitCode.USAGE_ERROR
    assert not (project.path / "selected-profile.json").exists()


def test_failed_case_prints_and_preserves_measurements(project):
    project.makeconftest(
        'import _path_bootstrap\npytest_plugins = ["testSupport.harness.live_selection.pytest_plugin"]\n\ndef pytest_runtest_call(item):\n    raise RuntimeError("fixture failure")\n'
    )
    result = project.runpytest_subprocess(
        "--live",
        "--model",
        "alternate",
        "--mode",
        "legacy",
        "--fixture",
        "fixture-1",
        "-q",
    )
    result.assert_outcomes(failed=1)
    result.stdout.fnmatch_lines(
        ["*LIVE failed*tokens=unavailable*model_turns=unavailable*time=*metrics=*"]
    )
    report = next(
        (project.path / ".solid-coder/.artifacts/test/live-cases").rglob(
            "case-metrics.json"
        )
    )
    assert json.loads(report.read_text())["status"] == "failed"


def test_direct_legacy_live_file_requires_explicit_selection(project):
    result = project.runpytest_subprocess(
        "tests/test_gate_live.py", "--collect-only", "-q"
    )
    assert result.ret == pytest.ExitCode.USAGE_ERROR
    assert not (project.path / "live-imported").exists()


def test_default_collection_selects_four_gates_and_one_stop_contract(project):
    result = project.runpytest_subprocess(
        "--live", "--model", "alternate", "--collect-only", "-q"
    )
    assert result.ret == pytest.ExitCode.OK
    result.stdout.fnmatch_lines(["*5 tests collected*"])
    assert not (project.path / "live-imported").exists()


def test_default_claude_collection_retains_four_gate_invocations(project):
    result = project.runpytest_subprocess(
        "--live", "--model", "claude", "--collect-only", "-q"
    )
    assert result.ret == pytest.ExitCode.OK
    result.stdout.fnmatch_lines(["*4 tests collected*"])
    assert not (project.path / "live-imported").exists()


def test_explicit_stop_selection_uses_only_the_protocol_contract(project):
    result = project.runpytest_subprocess(
        "--live", "--model", "alternate", "--case", "stop:production-child", "-q"
    )
    result.assert_outcomes(passed=1)
    reports = list(
        (project.path / ".solid-coder/.artifacts/test/live-cases").rglob(
            "case-metrics.json"
        )
    )
    assert len(reports) == 1
    assert json.loads(reports[0].read_text())["case_id"] == "stop:production-child"


def test_workflow_debugging_requires_explicit_fixture(project):
    result = project.runpytest_subprocess(
        "--live", "--model", "codex", "--workflow", "srp", "--collect-only", "-q"
    )
    assert result.ret == pytest.ExitCode.USAGE_ERROR
    result.stderr.fnmatch_lines(["*--workflow requires --fixture*"])
    assert not (project.path / "live-imported").exists()


def test_granular_live_execution_is_rejected(project):
    result = project.runpytest_subprocess(
        "--live", "--model", "codex", "--execution", "granular", "--collect-only", "-q"
    )
    assert result.ret == pytest.ExitCode.USAGE_ERROR
    assert not (project.path / "live-imported").exists()


def test_explicit_gate_arguments_reuse_same_selected_profile_runner(project):
    source = project.path / "testSupport/shared/review-comparison/fixture-1.swift"
    expected = (
        project.path / "testSupport/shared/review-comparison/gate-expectation.json"
    )
    result = project.runpytest_subprocess(
        "--live",
        "--model",
        "alternate",
        "--mode",
        "legacy",
        "--fixture",
        str(source),
        "--expectation",
        str(expected),
        "-q",
    )
    result.assert_outcomes(passed=1)
    assert (
        json.loads((project.path / "selected-profile.json").read_text())["model"]
        == "selected-alternate-model"
    )


def test_missing_expectation_fails_before_case_execution(project):
    source = project.path / "testSupport/shared/review-comparison/fixture-1.swift"
    result = project.runpytest_subprocess(
        "--live",
        "--model",
        "codex",
        "--mode",
        "legacy",
        "--fixture",
        str(source),
        "--expectation",
        "missing.json",
        "--collect-only",
        "-q",
    )
    assert result.ret == pytest.ExitCode.USAGE_ERROR
    assert not (project.path / "selected-profile.json").exists()

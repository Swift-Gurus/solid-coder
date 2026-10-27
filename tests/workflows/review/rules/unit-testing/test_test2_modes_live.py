"""Runs the TEST-2 fixture contract through both supported execution modes."""

import importlib
import json
import re
import sys
from dataclasses import replace
from pathlib import Path

import pytest
import yaml

ROOT = Path(__file__).resolve().parents[5]
sys.path.insert(0, str(ROOT / "tests/harness"))
from live_session_artifact_scope import LiveSessionArtifactScope

LIVE_MODULE = importlib.import_module(
    "workflows.review.rules.unit-testing.test_unit_testing_validation_live"
)


@pytest.mark.parametrize(
    "mode,presentation", [("granular", "individual"), ("aggregate", "combined")]
)
@pytest.mark.parametrize("number", [1, 2, 3])
def test_test2_fixture_in_both_modes(number, mode, presentation):
    fixtures = ROOT / "tests/workflows/review/rules/unit-testing/fixtures"
    fixture = (
        ROOT / "tests/testing/unit/swift/fixtures/fixture-1.swift"
        if number == 1
        else fixtures / "fixture-3/fixture-3.swift"
        if number == 3
        else fixtures / "fixture-2.swift"
    )
    case = LIVE_MODULE.TestCodexUnitTestingValidationLive(
        "test_static_state_is_classified_without_visible_use"
    )
    case.FIXTURE = fixture
    try:
        case.setUp()
        scenario = case.scenario
        context = scenario.model_context
        if number == 3:
            support = fixtures / "fixture-3/Support/MockPriceFormatter.swift"
            destination = (
                case.execution_project_root / "Tests/Support/MockPriceFormatter.swift"
            )
            destination.parent.mkdir(parents=True, exist_ok=True)
            destination.write_text(support.read_text())
            context += (
                "\nSupporting source: Tests/Support/MockPriceFormatter.swift\n```swift\n"
                + support.read_text()
                + "\n```"
            )
        rule = yaml.safe_load(
            (ROOT / "workflows/review/rules/unit-testing/workflow.yaml").read_text()
        )["rule"]
        scenario = replace(
            scenario,
            workflow_id="unit-testing-test-2",
            execution_mode=mode,
            presentation_mode=presentation,
            workflow_alias="test_2",
            rule=rule,
            model_context=context,
            artifact_scope=LiveSessionArtifactScope(
                domain="review", scenario=f"unit-testing-test2-fixture-{number}-{mode}"
            ),
        )
        run = case._run_scenario(scenario)
        print(f"\nfixture-{number} {mode}: {run.run_directory}", flush=True)
        case._assert_codex_protocol(run)
        _assert_fixture(run, fixture, number, mode, presentation)
    finally:
        case.doCleanups()


def _assert_fixture(run, fixture, number, mode, presentation):
    events = [
        json.loads(line)
        for line in (run.run_directory / "events.jsonl").read_text().splitlines()
    ]
    outputs = {
        "test_2."
        + (event.get("local_step_id") or event["step_id"].split(".")[-1]): event[
            "outputs"
        ]
        for event in events
        if event.get("event") == "step_completed"
    }
    result = json.loads((run.run_directory / "results/review/result.json").read_text())
    metrics = {
        metric["observation_id"]: metric["value"]
        for rule_result in result["rule_results"]
        for metric in rule_result["metrics"]
    }
    expected = {
        "logic": 1,
        "phases": 0,
        "assertions": 3,
        "waiting": 0,
        "suite_organization": int(number != 3),
        "support_folder_placement": 0,
    }
    mismatches = []
    snapshot = yaml.safe_load((run.run_directory / "workflow.yaml").read_text())
    if (snapshot["execution"], snapshot["presentation"]) != (mode, presentation):
        mismatches.append(
            {"execution_policy": [snapshot["execution"], snapshot["presentation"]]}
        )
    if metrics != expected:
        mismatches.append({"metrics": metrics, "expected": expected})
    methods = re.findall(r"func (test\w+)\(", fixture.read_text())
    for step, collection in [
        ("classify_test_phases", "phases"),
        ("classify_test_assertions", "assertions"),
    ]:
        records = outputs[f"test_2.{step}"][collection]
        for method in methods:
            matches = [record for record in records if method in record["location"]]
            if (
                len(matches) != 1
                or (
                    collection == "assertions" and "VACUOUS" not in matches[0]["issues"]
                )
                or (collection == "phases" and matches[0]["issues"])
            ):
                mismatches.append(
                    {"classification": collection, "method": method, "actual": matches}
                )
    organization = outputs["test_2.classify_test_organization"]
    file = organization["files"][0]
    flags = {
        key: file[key]
        for key in (
            "has_multiple_suites",
            "has_suite_mixing_units",
            "has_test_support_logic",
        )
    }
    if flags != {
        "has_multiple_suites": False,
        "has_suite_mixing_units": False,
        "has_test_support_logic": number != 3,
    }:
        mismatches.append({"organization": flags})
    logic = outputs["test_2.classify_test_logic"]["logic"]
    if (
        len(logic) != 1
        or logic[0]["kind"] != "CONDITIONAL"
        or logic[0]["purpose"] != "TEST_LOGIC"
    ):
        mismatches.append({"logic": logic})
    if outputs["test_2.classify_test_waiting"]["waits"]:
        mismatches.append({"waits": outputs["test_2.classify_test_waiting"]["waits"]})
    for step, output in outputs.items():
        if "classify_" not in step:
            continue
        for value in output.values():
            for record in value if isinstance(value, list) else [value]:
                if (
                    not record.get("reasoning", "").strip()
                    or not record.get("evidence", "").strip()
                ):
                    mismatches.append(
                        {"missing_reasoning_or_evidence": step, "record": record}
                    )
    if len(outputs) != 11:
        mismatches.append({"completed_steps": list(outputs), "expected_count": 11})
    report = {
        "fixture": number,
        "mode": mode,
        "presentation": presentation,
        "expected": expected,
        "actual": metrics,
        "outputs": outputs,
        "mismatches": mismatches,
    }
    (run.run_directory.parent / "fixture-comparison.json").write_text(
        json.dumps(report, indent=2)
    )
    assert not mismatches, json.dumps(mismatches, indent=2)

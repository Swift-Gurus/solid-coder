import pytest
import test_lsp_validation_flow as validation
import yaml
from harness.run.event_replayer import EventParser

from testSupport.harness.workflow.event_reader import FlowRunEventReader
from testSupport.workflows.review.rules.lsp.lsp_unit_preparer import LspUnitPreparer
from testSupport.workflows.review.validation.parameters_rule_workflow_starter import (
    ParametersRuleWorkflowStarter,
)

"""
solid-name: test_lsp_fatal_call_policy
solid-category: integration-test
solid-spec: [SPEC-067, SPEC-083]
solid-description: Exercises deterministic fatal-call findings in the real LSP workflow even when model classifications omit crashing helpers or claim a NoOp exception.
"""


@pytest.fixture
def scenario():
    subject = validation.TestLSPValidationFlow(methodName="runTest")
    subject.setUp()
    try:
        yield subject
    finally:
        subject.doCleanups()


@pytest.mark.parametrize(
    "source, expected",
    [
        ('class Loader { func load() { fatalError("unsupported") } }', 1),
        (
            'class Loader { func load(_ invalid: Bool) { if invalid { fatalError("invalid") } } }',
            1,
        ),
        (
            'class Loader { func load() { parse() }; private func parse() { fatalError("unsupported") } }',
            1,
        ),
        (
            'protocol Loading { func load() }\nclass Loader: Loading { func load() { parse() }; private func parse() { fatalError("unsupported") } }',
            1,
        ),
        ('class Loader { init() { Swift.fatalError("unavailable") } }', 1),
        ('class NoOpLoader { func load() { fatalError("unsupported") } }', 1),
        (
            'class Loader { func load() { /* fatalError("comment") */ print("fatalError(text)") } }',
            0,
        ),
    ],
)
@pytest.mark.parametrize("is_exception", [False, True])
@pytest.mark.parametrize("aggregate", [False, True])
def test_actual_fatal_calls_cannot_be_hidden_by_an_empty_model_inventory(
    scenario, source, expected, is_exception, aggregate
):
    orchestrator = scenario.harness.orchestrator
    prepared = LspUnitPreparer(scenario.harness.project_root).prepare(
        source, "Loader.swift", {"Loader", "NoOpLoader"}
    )
    unit_name = prepared.unit.name
    if aggregate:
        workflow = scenario.harness.project_root / "workflow.yaml"
        workflow.write_text(
            yaml.safe_dump(
                {
                    "id": "aggregate-lsp",
                    "name": "Aggregate LSP",
                    "max_turns": 10,
                    "execution": {"mode": "aggregate"},
                    "presentation": {"mode": "combined"},
                    "steps": [
                        {
                            "include": {"workflow": "lsp"},
                            "as": "review",
                            "with": {
                                "review_unit": "{{params.review_unit}}",
                                "source_context": "{{params.source_context}}",
                            },
                        }
                    ],
                }
            )
        )
        started = orchestrator.flow_start(str(workflow), prepared.parameters)
    else:
        started = ParametersRuleWorkflowStarter(orchestrator, "lsp", prepared).start()
    assert started.error is None, started.error
    ready = orchestrator.flow_next(
        _submission(
            started.steps[0],
            {
                "has_inheritance": False,
                "relationship_terms": [unit_name],
                "contract_implementations": [],
            },
        )
    )
    assert ready.error is None, ready.error
    events = FlowRunEventReader(EventParser()).read(
        scenario.harness.project_root / "runs" / started.run_id / "events.jsonl"
    )
    inventory = next(
        event["outputs"]
        for event in events
        if event.get("event") == "step_completed"
        and (event.get("local_step_id") or event["step_id"])
        == "prepare_contract_members"
    )
    if inventory["members"]:
        assert [member["name"] for member in inventory["members"]] == ["load"]
        assert (
            ready.steps[0].batch.authored_step.step_id
            if aggregate
            else ready.steps[0].step_id
        ) == "analyze_substitutability"
        ready = orchestrator.flow_next(
            _submission(
                ready.steps[0],
                {
                    "has_inheritance": False,
                    "relationship_terms": [unit_name],
                    "contract_implementations": [
                        {
                            "member": inventory["members"][0]["identity"],
                            "classification": "MEANINGFUL",
                            "evidence": "Loader.load() calls private parse(), whose body calls fatalError(unsupported).",
                        }
                    ],
                },
            )
        )
        assert ready.error is None, ready.error
    assert len(ready.steps) == 1
    assert (
        ready.steps[0].batch.authored_step.step_id
        if aggregate
        else ready.steps[0].step_id
    ) == "classify_exception"
    done = orchestrator.flow_next(
        _submission(
            ready.steps[0],
            {
                "is_exception": is_exception,
                "additional_info": {"reasoning": "Not exempt.", "evidence": source},
            },
        )
    )
    assert done.status == "done", done.error
    result = next(
        rule
        for rule in scenario.harness.results.aggregate_result(
            started.run_id
        ).rule_results
        if rule.workflow_id == "lsp"
    )
    metric = next(
        metric
        for metric in result.metrics
        if metric.metric_id == "LSP-3" and metric.observation_id == "fatal_calls"
    )
    assert metric.value == expected
    assert metric.severity == ("SEVERE" if expected else "COMPLIANT")


def _submission(step, outputs):
    if step.batch is not None and step.batch.mode.value == "aggregate":
        batch = step.batch
        return {
            batch.label: {batch.workflow_alias: {batch.authored_step.step_id: outputs}}
        }
    return {step.instance_id: outputs}

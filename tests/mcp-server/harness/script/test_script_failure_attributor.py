"""
solid-name: test_script_failure_attributor
solid-category: unit-test
solid-spec: [SPEC-027, SPEC-056]
solid-description: Tests attributing failed deterministic validation steps to themselves or completed agent dependencies.
"""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str((Path(__file__).resolve().parents[4]) / "mcp-server"))

from harness.models import FlowDef, RunState, StepDef, StepOutputs
from harness.script.script_failure_attributor import ScriptFailureAttributor


class TestScriptFailureAttributor(unittest.TestCase):
    def setUp(self):
        self.sut = ScriptFailureAttributor()

    def test_attributes_to_self_when_no_completed_agent_dependency(self):
        failed = StepDef(id="gate", prompt="", type="script", command=["run.sh"])
        flow_def = FlowDef(name="f", max_turns=10, steps=[failed])
        run_state = RunState(
            completed={}, running=[], turn_count=0, status="in_progress"
        )

        self.assertEqual(self.sut.attribute(failed, run_state, flow_def), "gate")

    def test_attributes_to_the_single_completed_agent_dependency(self):
        writer = StepDef(id="writer", prompt="p", type="agent")
        gate = StepDef(
            id="gate",
            prompt="",
            type="script",
            command=["run.sh"],
            depends_on=["writer"],
        )
        flow_def = FlowDef(name="f", max_turns=10, steps=[writer, gate])
        run_state = RunState(
            completed={"writer": StepOutputs()},
            running=[],
            turn_count=1,
            status="in_progress",
        )

        self.assertEqual(self.sut.attribute(gate, run_state, flow_def), "writer")

    def test_ignores_completed_script_dependency(self):
        upstream_script = StepDef(
            id="prep", prompt="", type="script", command=["prep.sh"]
        )
        gate = StepDef(
            id="gate", prompt="", type="script", command=["run.sh"], depends_on=["prep"]
        )
        flow_def = FlowDef(name="f", max_turns=10, steps=[upstream_script, gate])
        run_state = RunState(
            completed={"prep": StepOutputs()},
            running=[],
            turn_count=1,
            status="in_progress",
        )

        self.assertEqual(self.sut.attribute(gate, run_state, flow_def), "gate")

    def test_attributes_operation_validation_failure_to_agent_dependency(self):
        selection = StepDef(id="select", prompt="p", type="agent")
        validation = StepDef(
            id="validate",
            prompt="",
            type="operation",
            depends_on=["select"],
        )
        flow_def = FlowDef(
            name="f",
            max_turns=10,
            steps=[selection, validation],
        )
        run_state = RunState(
            completed={"select": StepOutputs()},
            running=[],
            turn_count=1,
            status="in_progress",
        )

        self.assertEqual(
            self.sut.attribute(validation, run_state, flow_def),
            "select",
        )

    def test_session_delegate_failure_is_attributed_to_its_own_instance(self):
        prepare = StepDef(id="prepare", prompt="p", type="agent")
        delegate = StepDef(
            id="review",
            prompt="p",
            type="delegate",
            mode="session",
            depends_on=["prepare"],
        )
        flow_def = FlowDef(name="f", max_turns=10, steps=[prepare, delegate])
        run_state = RunState(
            completed={"prepare": StepOutputs()},
            running=[],
            turn_count=1,
            status="in_progress",
        )

        self.assertEqual(
            self.sut.attribute(delegate, run_state, flow_def),
            "review",
        )

    def test_attributes_to_most_recently_completed_dependency_on_tie(self):
        first = StepDef(id="first", prompt="p", type="agent")
        second = StepDef(id="second", prompt="p", type="agent")
        gate = StepDef(
            id="gate",
            prompt="",
            type="script",
            command=["run.sh"],
            depends_on=["first", "second"],
        )
        flow_def = FlowDef(name="f", max_turns=10, steps=[first, second, gate])
        run_state = RunState(
            completed={"first": StepOutputs(), "second": StepOutputs()},
            running=[],
            turn_count=2,
            status="in_progress",
        )

        self.assertEqual(self.sut.attribute(gate, run_state, flow_def), "second")


if __name__ == "__main__":
    unittest.main()

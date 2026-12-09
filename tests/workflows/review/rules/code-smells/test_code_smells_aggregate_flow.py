import sys
import unittest
from pathlib import Path

_ROOT = Path(__file__).resolve().parents[5]
sys.path.insert(0, str(_ROOT / "mcp-server"))
sys.path.insert(0, str(_ROOT / "mcp-server/hooks"))

from flow_transition_gate_factory import FlowTransitionGateFactory
from flow_transition_handler import FlowStopEvaluator
from harness.run.runs_base_dir_resolver import RunsBaseDirResolver

from testSupport.workflows.review.rules.code_smells.code_smells_aggregate_session_builder import (
    CodeSmellsAggregateSessionBuilder,
)

"""
solid-name: TestCodeSmellsAggregateFlow
solid-category: integration-test
solid-spec: [SPEC-066, SPEC-083]
solid-description: Verifies real bundled source-backed scoring completes each aggregate assignment after one valid submission and survives aggregate partial submissions, identity rejection, replay and Stop enforcement without rerunning preparation.
"""


class TestCodeSmellsAggregateFlow(unittest.TestCase):
    def setUp(self):
        self.session = CodeSmellsAggregateSessionBuilder(_ROOT).build(self)
        self.assertIsNone(self.session.started.error, self.session.started.error)
        self.assertEqual(len(self.session.started.steps), 2)

    def test_partial_submission_and_replay_preserve_scoring_and_stop_blocks_pending_work(
        self,
    ):
        session = self.session
        first, second = session.started.steps
        self.assertNotIn(session.code, first.prompt)
        pending = session.submitter.submit(first, session.responses.response())
        self.assertEqual(
            [step.instance_id for step in pending.steps], [second.instance_id]
        )
        resumed = session.driver.advance()
        self.assertEqual(
            [step.instance_id for step in resumed.steps], [second.instance_id]
        )
        gate = FlowStopEvaluator(
            FlowTransitionGateFactory(
                base_dir_resolver=RunsBaseDirResolver(
                    project_dir_fn=lambda: session.root
                ),
            ).build()
        )
        self.assertFalse(gate.evaluate_stop({}).allow)
        done = session.submitter.submit(resumed.steps[0], session.responses.response())
        self.assertEqual(done.status, "done", done.error)
        self.assertTrue(gate.evaluate_stop({}).allow)
        session.assertions.assert_two_files_scored()

    def test_each_assignment_completes_after_exactly_one_valid_submission(self):
        session = self.session
        first, second = session.started.steps

        pending = session.submitter.submit(first, session.responses.response())
        done = session.submitter.submit(pending.steps[0], session.responses.response())

        self.assertEqual(
            [step.instance_id for step in pending.steps], [second.instance_id]
        )
        self.assertEqual((done.status, done.steps), ("done", []), done.error)

    def test_missing_declaration_reopens_only_affected_assignment(self):
        session = self.session
        first, second = session.started.steps
        accepted = session.submitter.submit(first, session.responses.response())
        invalid = session.responses.response()
        invalid["classifications"].pop()
        rejected = session.submitter.submit(accepted.steps[0], invalid)
        self.assertEqual(
            [step.instance_id for step in rejected.steps], [second.instance_id]
        )
        self.assertIn("complete replacement", rejected.steps[0].rejection_reason)
        done = session.submitter.submit(rejected.steps[0], session.responses.response())
        self.assertEqual(done.status, "done", done.error)
        session.assertions.assert_two_files_scored()

    def test_invalid_contract_relationship_reopens_only_affected_assignment(self):
        session = self.session
        first, second = session.started.steps
        accepted = session.submitter.submit(first, session.responses.response())
        invalid = session.responses.response()
        source = next(
            entry
            for entry in invalid["classifications"]
            if entry["additional_info"]["evidence"] == "ReportComposer"
        )
        target = next(
            entry
            for entry in invalid["classifications"]
            if entry["additional_info"]["evidence"] == "ReportEnvelope"
        )
        source.pop("has_business_logic")
        source["kind"] = "cohesive_contract"
        source["related_declaration_id"] = target["declaration_id"]

        rejected = session.submitter.submit(accepted.steps[0], invalid)

        self.assertEqual(
            [step.instance_id for step in rejected.steps], [second.instance_id]
        )
        self.assertIn(
            "both declarations must be protocols", rejected.steps[0].rejection_reason
        )
        self.assertIn("complete replacement", rejected.steps[0].rejection_reason)
        resumed = session.driver.advance()
        self.assertEqual(
            [step.instance_id for step in resumed.steps], [second.instance_id]
        )
        done = session.submitter.submit(resumed.steps[0], session.responses.response())
        self.assertEqual(done.status, "done", done.error)
        session.assertions.assert_two_files_scored()

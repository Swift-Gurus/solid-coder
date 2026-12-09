from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path

_PROJECT_ROOT = Path(__file__).resolve().parents[5]
sys.path.insert(0, str(_PROJECT_ROOT / "mcp-server"))

from harness.project_context import ProjectDirectory
from harness.run.event_replayer import EventParser
from harness.run.flow_run_orchestrator_factory import FlowRunOrchestratorFactory
from harness.run.runs_base_dir_resolver import RunsBaseDirResolver
from harness.session.static_session_id_reader import StaticSessionIdReader
from source.source_operation_registrations_factory import (
    SourceOperationRegistrationsFactory,
)

from testSupport.harness.workflow.event_reader import FlowRunEventReader
from testSupport.workflows.review.validation.isolated_rule_catalog_builder import (
    IsolatedRuleCatalogBuilder,
)

"""
solid-name: TestISPApplicabilityFlow
solid-category: unit-test
solid-spec: [SPEC-039, SPEC-083]
solid-description: Verifies a non-protocol fixture skips every ISP step without starting a model session or publishing an ISP result.
"""


class TestISPApplicabilityFlow(unittest.TestCase):
    def setUp(self) -> None:
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        temporary_root = Path(temporary.name)
        self.run_root = temporary_root / "project"
        project_directory = ProjectDirectory(path=self.run_root)
        plugin_root = temporary_root / "plugin"
        self.workflow_path = IsolatedRuleCatalogBuilder(_PROJECT_ROOT, "isp").build(
            plugin_root
        )
        self.fixture_path = (
            _PROJECT_ROOT / "testSupport/flow-engine/rules/isp/fixtures/fixture-3.swift"
        )
        self.events = FlowRunEventReader(EventParser())
        self.sut = FlowRunOrchestratorFactory(
            base_dir_resolver=RunsBaseDirResolver(project_dir_fn=lambda: self.run_root),
            plugin_root=plugin_root,
            project_directory=project_directory,
            session_reader=StaticSessionIdReader("spec-039-isp-skip-test"),
            operation_registrations=SourceOperationRegistrationsFactory(
                project_directory=project_directory,
            ).make(),
        ).build()

    def test_non_protocol_fixture_skips_isp_without_starting_a_session(self) -> None:
        result = self.sut.flow_start(
            str(self.workflow_path),
            params={
                "review_unit": {
                    "file_extension": ".swift",
                    "unit_kind": "class",
                    "tags": [],
                    "content": self.fixture_path.read_text(encoding="utf-8"),
                }
            },
        )

        self.assertEqual(result.status, "done")
        self.assertEqual(result.steps, [])
        events = self.events.read(
            self.run_root / "runs" / result.run_id / "events.jsonl"
        )
        skipped = [event for event in events if event["event"] == "step_skipped"]
        self.assertEqual(
            {event["local_step_id"] for event in skipped},
            {
                "discover",
                "prepare_context",
                "width",
                "responsibilities",
                "stakeholders",
                "classify_exception",
            },
        )
        empty_iterations = [
            event for event in events if event["event"] == "step_completed"
        ]
        self.assertEqual(
            {event["local_step_id"] for event in empty_iterations},
            {"unverified_members", "classify_members"},
        )
        self.assertTrue(all(event["empty_collection"] for event in empty_iterations))
        self.assertTrue(
            all(event["session_id"] == "engine" for event in empty_iterations)
        )
        self.assertTrue(
            all(event["workflow_instance_id"] is not None for event in skipped)
        )
        self.assertTrue(all(not event["evidence"]["matched"] for event in skipped))
        self.assertTrue(
            all(
                "params.review_unit.applicability.unit_kind"
                in json.dumps(event["condition"])
                for event in skipped
            )
        )
        skipped_instances = {event["instance_id"] for event in skipped}
        self.assertFalse(
            any(
                event.get("event") == "session_step_recorded"
                and event.get("instance_id") in skipped_instances
                for event in events
            )
        )
        self.assertFalse(
            (
                self.run_root / "runs" / result.run_id / "results" / "review" / "isp"
            ).exists()
        )

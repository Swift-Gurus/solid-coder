"""Stages persisted workflow evidence without launching a model."""

import json
import unittest
from pathlib import Path

import pytest
from harness.run.event_replayer import EventParser

from testSupport.harness.session.live_session_result import LiveSessionResult
from testSupport.harness.workflow.artifact_tree_assertions import ArtifactTreeAssertions
from testSupport.harness.workflow.event_reader import FlowRunEventReader
from testSupport.harness.workflow.preserved_run_ownership_verification import (
    PreservedRunOwnershipVerification,
)
from testSupport.harness.workflow.run_capture import LiveWorkflowRunCapture
from testSupport.harness.workflow.run_directory_preserver import (
    WorkflowRunDirectoryPreserver,
)
from testSupport.harness.workflow.session_ownership_assertions import (
    FlowSessionOwnershipAssertions,
)


@pytest.fixture
def workflow_capture(tmp_path: Path):
    runs = tmp_path / "runs"
    source = runs / "child"
    source.mkdir(parents=True)
    old = runs / "previous"
    old.mkdir()
    (old / "events.jsonl").write_text('{"event":"run_completed"}\n')
    events = [
        {"event": "run_started", "session_id": "child"},
        {"event": "session_step_recorded", "session_id": "child"},
        {"event": "run_completed"},
    ]
    (source / "events.jsonl").write_text(
        "".join(json.dumps(event) + "\n" for event in events)
    )
    (source / "nested").mkdir()
    (source / "nested" / "state.bin").write_bytes(b"\x00complete-state\xff")
    artifacts = tmp_path / "artifacts"
    artifacts.mkdir()
    session = LiveSessionResult("child", "completed", artifacts)
    assertions = unittest.TestCase()
    capture = LiveWorkflowRunCapture(
        runs,
        assertions,
        WorkflowRunDirectoryPreserver(
            ArtifactTreeAssertions(assertions).verify
        ).preserve,
        PreservedRunOwnershipVerification(
            FlowRunEventReader(EventParser()).read,
            FlowSessionOwnershipAssertions(assertions, "parent").verify_events,
        ).verify,
    )
    return capture, session, runs

"""Drives the public parallel review over one existing prospective-write fixture."""

import json
import shutil
from dataclasses import replace
from pathlib import Path

from gate_review_input_builder import GateReviewInputBuilder
from harness.delegation.subagent.native_subagent_launch_instructions import (
    NATIVE_SUBAGENT_COMPLETION_INSTRUCTIONS,
    NATIVE_SUBAGENT_LAUNCH_INSTRUCTIONS,
)
from harness.run.event_replayer import EventParser
from parallel_delegation.configured_delegation_audit import ConfiguredDelegationAudit
from parallel_delegation.configured_delegation_codex_execution import (
    ConfiguredDelegationCodexExecution,
)
from parallel_delegation.configured_delegation_run_events import (
    ConfiguredDelegationRunEvents,
)
from parallel_delegation.configured_delegation_trace_calls import (
    ConfiguredDelegationTraceCalls,
)
from parallel_delegation.configured_delegation_trace_matcher import (
    ConfiguredDelegationTraceMatcher,
)
from parallel_delegation.configured_delegation_trace_metadata import (
    ConfiguredDelegationTraceMetadata,
)
from parallel_delegation.configured_delegation_trace_output import (
    ConfiguredDelegationTraceOutput,
)
from parallel_delegation.configured_delegation_trace_reader import (
    ConfiguredDelegationTraceReader,
)
from parallel_delegation.configured_delegation_transcript_loader import (
    ConfiguredDelegationTranscriptLoader,
)
from parallel_delegation.linked_flow_process import LinkedFlowProcess
from parallel_delegation.parallel_review_driver_tools import ParallelReviewDriverTools
from parallel_delegation.parallel_review_native_progress import (
    ParallelReviewNativeProgress,
)
from parallel_delegation.parallel_review_parent_trace import ParallelReviewParentTrace
from parallel_delegation.parallel_review_trace_audit import ParallelReviewTraceAudit
from parallel_delegation.parallel_review_worker_trace import ParallelReviewWorkerTrace

from testSupport.harness.live_review.gate.live_gate_event_verification import (
    LiveGateEventVerification,
)
from testSupport.harness.live_review.gate.live_gate_findings_verifying import (
    LiveGateWorkflowFindingsVerifying,
)
from testSupport.harness.session.codex_live_session_runner_factory import (
    CodexLiveSessionRunnerFactory,
)
from testSupport.harness.session.live_session_artifact_scope import (
    LiveSessionArtifactScope,
)
from testSupport.harness.session.live_session_request import LiveSessionRequest
from testSupport.harness.workflow.event_reader import FlowRunEventReader

"""
solid-name: LiveParallelReviewExecution
solid-category: test-support
solid-description: Drives and verifies the public parallel review for an existing health-check fixture.
"""


class LiveParallelReviewExecution:
    def __init__(
        self,
        case,
        events: LiveGateEventVerification,
        findings: LiveGateWorkflowFindingsVerifying,
    ) -> None:
        self._case = case
        self._events = events
        self._findings = findings

    def run(self) -> None:
        case = self._case
        case.assertions.assertFalse(case.project.review_target.exists())
        case.assertions.assertFalse(case.audit.exists())
        request = LiveSessionRequest(
            "Complete the isolated review below with the workflow MCP and the parent run ID. "
            f"{NATIVE_SUBAGENT_LAUNCH_INSTRUCTIONS} {NATIVE_SUBAGENT_COMPLETION_INSTRUCTIONS} "
            "Launch available offers concurrently. For join_with_flow_next call once without "
            "outputs and let it remain pending. Never use a timer or poll for progress. "
            "Stop when the parent is terminal.",
            LiveSessionArtifactScope(
                "review", f"parallel-{case.PARALLEL_DELEGATE}-{case.FIXTURE.stem}"
            ),
            case.project.root,
            case.PROJECT_ROOT,
            case.llm.model,
            case.llm.timeout,
            "",
            "",
        )
        runner = (
            CodexLiveSessionRunnerFactory()
            .make_components(
                execution=self,
                provision=lambda *_arguments: None,
            )
            .runner
        )
        session = runner.run(request)
        (case.artifacts / "session-artifacts.txt").write_text(
            str(session.artifact_directory) + "\n"
        )
        preserved = case.artifacts / "flow-run"
        read_events = FlowRunEventReader(EventParser()).read
        audit = ConfiguredDelegationAudit(
            read_events, ConfiguredDelegationRunEvents(read_events)
        )
        self._events.verify_parallel(preserved, audit.children(preserved))
        self._verify_trace(preserved, session.artifact_directory)
        self._findings.verify(preserved, "")
        case.assertions.assertFalse(case.project.review_target.exists())

    def _verify_trace(self, owner: Path, artifacts: Path) -> None:
        calls = ConfiguredDelegationTraceCalls()
        decode = ConfiguredDelegationTraceOutput().decoded
        matcher = ConfiguredDelegationTraceMatcher(calls.calls, decode)
        traces = ConfiguredDelegationTraceReader(
            matcher, ConfiguredDelegationTraceMetadata().metadata
        )
        initial = self._case.artifacts / "flow-start-response.json"
        ParallelReviewTraceAudit(
            FlowRunEventReader(EventParser()).read,
            ConfiguredDelegationTranscriptLoader().read,
            matcher,
            traces,
            ParallelReviewParentTrace(
                calls,
                decode,
                ParallelReviewDriverTools(),
                ParallelReviewNativeProgress(),
            ),
            ParallelReviewWorkerTrace(traces, calls, decode),
        ).verify(owner, artifacts, json.loads(initial.read_text()))

    def execute(
        self,
        request: LiveSessionRequest,
        environment: dict[str, str],
        result_path: Path,
        artifacts: Path,
    ) -> str:
        case = self._case
        state_environment = {
            "CLAUDE_PROJECT_DIR": str(request.project_root),
            "CODEX_HOME": environment["CODEX_HOME"],
            "SOLID_CODER_TEST_MODEL_PROFILE": str(case.profile.profile_path),
        }
        review = GateReviewInputBuilder().build(
            case.content, str(case.project.review_target), None
        )
        flow = LinkedFlowProcess(
            request.project_root,
            case.assertions.parent_session_id,
            host={"native_subagents": True, "max_subagents": 2},
            environment=state_environment,
        )
        arguments = {
            "flow": case.REVIEW_WORKFLOW_ID,
            "params": review.model_dump(mode="json"),
            "isolated": True,
        }
        (case.artifacts / "flow-start-input.json").write_text(json.dumps(arguments))
        started = flow.call("flow_start", arguments)
        (case.artifacts / "flow-start-response.json").write_text(json.dumps(started))
        run_id = started["run_id"]
        owner = case.audit / "runs" / "subagents" / run_id
        prompt = f"{request.prompt}\nInitial response: {json.dumps(started)}"
        try:
            return ConfiguredDelegationCodexExecution(
                run_id, state_environment
            ).execute(
                replace(request, prompt=prompt), environment, result_path, artifacts
            )
        finally:
            if owner.is_dir():
                shutil.copytree(owner, case.artifacts / "flow-run")

"""Assembles the shared live gate collaborators."""

import subprocess
from pathlib import Path
from unittest import TestCase

from harness.run.event_replayer import EventParser

from testSupport.harness.codex_protocol.reader_factory import (
    CodexTranscriptReaderFactory,
)
from testSupport.harness.live_review.assertions.assertions import LiveReviewAssertions
from testSupport.harness.live_review.gate.live_gate_context import LiveGateContext
from testSupport.harness.live_review.gate.live_gate_coordinator import (
    LiveGateCoordinator,
)
from testSupport.harness.live_review.gate.live_gate_event_verification import (
    LiveGateEventVerification,
)
from testSupport.harness.live_review.gate.live_gate_execution_factory import (
    LiveGateExecutionFactory,
)
from testSupport.harness.live_review.gate.live_gate_findings_verification_factory import (
    LiveGateFindingsVerificationFactory,
)
from testSupport.harness.live_review.gate.live_gate_outcome_verification import (
    LiveGateOutcomeVerification,
)
from testSupport.harness.live_review.gate.live_gate_preparation_factory import (
    LiveGatePreparationFactory,
)
from testSupport.harness.live_review.gate.live_gate_protocol_verification import (
    LiveGateProtocolVerification,
)
from testSupport.harness.live_review.gate.live_gate_rule_coverage_verification import (
    LiveGateRuleCoverageVerification,
)
from testSupport.harness.live_review.gate.live_gate_scenario_provider import (
    LiveGateScenarioProvider,
)
from testSupport.harness.live_review.gate.live_workflow_execution import (
    LiveWorkflowExecution,
)
from testSupport.harness.live_review.gate.live_workflow_preparation import (
    LiveWorkflowPreparation,
)
from testSupport.harness.live_review.gate.live_workflow_protocol_verification import (
    LiveWorkflowProtocolVerification,
)
from testSupport.harness.live_review.gate.live_workflow_result_verification import (
    LiveWorkflowResultVerification,
)
from testSupport.harness.live_review.gate.solid_gate_on_write_e2e_live_base import (
    SolidGateOnWriteE2ELiveBase,
)
from testSupport.harness.workflow.event_reader import FlowRunEventReader

"""
solid-name: LiveGateCaseFactory
solid-category: unit-test
solid-spec: [SPEC-039]
solid-description: Assembles live gate cases from selected invocation arguments.
"""


class LiveGateCaseFactory:
    def __init__(self, plugin_root: Path) -> None:
        self._plugin_root = plugin_root

    def create(self, definition, profile):
        context = LiveGateContext(
            PROJECT_ROOT=self._plugin_root,
            MODEL_PROFILE=profile.llm["backend"],
            FIXTURE=definition.fixture,
            **definition.configuration,
        )
        coverage = LiveGateRuleCoverageVerification(TestCase())
        readers = CodexTranscriptReaderFactory()
        routing = LiveGateProtocolVerification(
            context,
            readers.make_completion_parser().parse,
            readers.make_failure_classifier().failed,
        )
        events = LiveGateEventVerification(
            context, FlowRunEventReader(EventParser()).read
        )
        findings = LiveGateFindingsVerificationFactory().make(
            context, readers.make_health_reader().read, coverage
        )
        outcome = LiveGateOutcomeVerification(context, events, findings, routing)
        if context.WORKFLOWS:
            preparation = LiveWorkflowPreparation(context)
            execution = LiveWorkflowExecution(context)
        else:
            preparation = LiveGatePreparationFactory().make(context)
            if context.PARALLEL_DELEGATE:
                from testSupport.harness.live_review.gate.live_parallel_review_execution import (
                    LiveParallelReviewExecution,
                )

                context.REVIEW_WORKFLOW_ID = definition.workflow
                execution = LiveParallelReviewExecution(context, events, findings)
            else:
                execution = LiveGateExecutionFactory(subprocess).make(context, outcome)
        lifecycle = LiveGateCoordinator(
            preparation,
            execution,
            LiveWorkflowResultVerification(
                context,
                routing,
                LiveReviewAssertions(TestCase()),
                LiveWorkflowProtocolVerification(
                    context, CodexTranscriptReaderFactory().make_protocol_reader().read
                ).verify,
            ),
            LiveGateScenarioProvider(context),
        )
        case = SolidGateOnWriteE2ELiveBase(lifecycle)
        context.assertions = case
        case.PROJECT_ROOT = self._plugin_root
        case.MODEL_PROFILE = profile.llm["backend"]
        case.configure_backend(profile.llm["backend"])
        return case

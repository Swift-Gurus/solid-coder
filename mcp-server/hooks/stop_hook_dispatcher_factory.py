"""Constructs Stop dispatch for normal sessions or bound review children."""

from delegation_stop_dispatcher import DelegationStopDispatcher
from delegation_stop_dispatcher_factory import DelegationStopDispatcherFactory
from flow_stop_applicability_checker import FlowStopApplicabilityChecker
from flow_stop_evaluator import FlowStopEvaluator
from flow_transition_gate_factory import FlowTransitionGateFactory
from flow_transition_handler import FlowTransitionHandler
from hooks.handling.concurrent_handler_executor import ConcurrentHandlerExecutor
from hooks.handling.parallel_hook_dispatcher import ParallelHookDispatcher
from hooks.notifications.slack_notify import SlackStopNotifier
from session_validation_handler import SessionValidationHandler
from slack_stop_handler import SlackStopHandler

"""
solid-name: StopHookDispatcherFactory
solid-category: factory
solid-description: Constructs workflow Stop enforcement.
"""


class StopHookDispatcherFactory:
    def make(
        self, session_id: str, run_id: str | None = None
    ) -> DelegationStopDispatcher:
        flow = FlowTransitionHandler(
            evaluator=FlowStopEvaluator(
                FlowTransitionGateFactory(session_id=session_id).build(), run_id
            ),
            applicability=FlowStopApplicabilityChecker(run_id),
        )
        handlers = (
            [flow]
            if run_id is not None
            else [
                SlackStopHandler(SlackStopNotifier()),
                SessionValidationHandler(),
                flow,
            ]
        )
        return DelegationStopDispatcherFactory().make(
            session_id,
            run_id,
            ParallelHookDispatcher(
                executor=ConcurrentHandlerExecutor(handlers=handlers)
            ),
        )
